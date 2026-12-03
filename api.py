# ============================================================
# api.py  -  KHUNG tầng AI (FastAPI) cho Java web gọi
#
#   GET  /suc-khoe        : kiểm tra API còn sống không
#   POST /kiem-tra-trung  : STS - kiểm tra câu mới có giống câu trong kho không
#   POST /tim-kiem-ngu-nghia : STR - tìm câu hỏi theo NGHĨA (không phải theo từ khóa)
#   POST /them-cau-hoi    : lưu câu hỏi mới kèm vector vào kho
#   GET  /danh-muc        : danh sách môn học, mức Bloom, CLO (cho các ô chọn)
#   POST /sinh-de         : sinh đề thi theo ma trận Bloom, không có hai câu quá giống nhau
#                           (hai hàm tính toán nằm ngay trong file này)
#
# Chạy:  python -m uvicorn api:app --port 8000
# Thử trên trình duyệt:  http://localhost:8000/docs
#
# Bản này CHƯA so sánh đáp án (sẽ nâng cấp sau).
# ============================================================

import random
from typing import Optional, Dict

import numpy as np
import psycopg2
from pgvector.psycopg2 import register_vector
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from FlagEmbedding import BGEM3FlagModel

from preprocess import clean_text

# ---------- Thông số có thể chỉnh ----------
NGUONG_CAU_HOI = 0.70   # từ mức này trở lên thì cảnh báo "giống nhau"

# Các mức Bloom theo thứ tự từ thấp đến cao
DANH_SACH_BLOOM = ["Nhận biết", "Thông hiểu", "Vận dụng", "Vận dụng cao"]

# ---------- Khởi động: nạp mô hình MỘT LẦN duy nhất ----------
print("Đang nạp mô hình BGE-M3...")
model = BGEM3FlagModel("BAAI/bge-m3", use_fp16=False)

app = FastAPI(title="API Ngân hàng câu hỏi thông minh")


# ============================================================
# CÁC HÀM DÙNG CHUNG
# ============================================================
def mo_ket_noi():
    """Mở kết nối tới PostgreSQL trong Docker (cổng 5433)."""
    ket_noi = psycopg2.connect(
        host="localhost", port=5433,
        dbname="ngan_hang_cau_hoi", user="postgres", password="123456",
    )
    register_vector(ket_noi)
    return ket_noi


def tao_vector(van_ban_da_sach):
    """Đổi một đoạn văn bản (đã làm sạch) thành vector 1024 số."""
    ket_qua = model.encode([van_ban_da_sach], max_length=256)
    return ket_qua["dense_vecs"][0]

def doi_vector_ra_numpy(v):
    """Đổi vector đọc từ PostgreSQL (kiểu Vector của pgvector) thành mảng numpy."""
    if hasattr(v, "to_numpy"):
        v = v.to_numpy()
    elif hasattr(v, "to_list"):
        v = v.to_list()
    return np.asarray(v, dtype=np.float32)


# ============================================================
# CÁC HÀM TÍNH TOÁN CHO SINH ĐỀ (không dùng AI hay cơ sở dữ liệu)
# ============================================================
def chia_so_cau(tong_so_cau, ty_le_bloom):
    """Chia tổng số câu theo tỷ lệ các mức Bloom.

    Ví dụ: tong_so_cau = 6, ty_le_bloom = {"Nhận biết": 40, "Thông hiểu": 40, "Vận dụng": 20}
    Kết quả: {"Nhận biết": 2, "Thông hiểu": 3, "Vận dụng": 1}  (cộng lại đúng 6 câu)

    Tỷ lệ không cần cộng lại đúng 100, hàm tự quy về tổng.
    """
    tong_ty_le = sum(ty_le_bloom.values())
    if tong_ty_le <= 0:
        raise ValueError("Tổng tỷ lệ các mức Bloom phải lớn hơn 0")

    so_cau = {}          # số câu của từng mức
    phan_du = []         # phần lẻ của từng mức, để chia nốt các câu còn thiếu
    da_chia = 0

    for ten_bloom, ty_le in ty_le_bloom.items():
        gia_tri = tong_so_cau * ty_le / tong_ty_le     # ví dụ 2.4
        phan_nguyen = int(gia_tri)                     # lấy phần nguyên: 2
        so_cau[ten_bloom] = phan_nguyen
        da_chia = da_chia + phan_nguyen
        phan_du.append((gia_tri - phan_nguyen, ten_bloom))   # phần lẻ: 0.4

    # Còn thiếu bao nhiêu câu thì cộng thêm cho các mức có phần lẻ lớn nhất
    con_thieu = tong_so_cau - da_chia
    phan_du.sort(reverse=True)
    for i in range(con_thieu):
        ten_bloom = phan_du[i][1]
        so_cau[ten_bloom] = so_cau[ten_bloom] + 1

    return so_cau


def chon_cau_cho_de(ung_vien_theo_bloom, so_cau_theo_bloom, nguong_trung):
    """Chọn câu hỏi cho đề thi sao cho KHÔNG có hai câu nào quá giống nhau.

    ung_vien_theo_bloom : {"Nhận biết": [câu1, câu2, ...], ...}
                          mỗi câu là dict có khoá "vec" (vector đã chuẩn hoá độ dài)
    so_cau_theo_bloom   : {"Nhận biết": 2, ...} số câu cần cho từng mức
    nguong_trung        : hai câu có cosine >= số này thì không cho cùng vào một đề

    Trả về: (danh_sach_da_chon, danh_sach_thieu, diem_giong_nhat_trong_de)
    """
    da_chon = []
    thieu = []

    for ten_bloom, so_can in so_cau_theo_bloom.items():
        if so_can == 0:
            continue

        ung_vien = list(ung_vien_theo_bloom.get(ten_bloom, []))
        random.shuffle(ung_vien)             # xáo trộn để mỗi lần sinh đề ra một đề khác

        so_chon_duoc = 0
        so_bi_loai = 0

        for cau in ung_vien:
            if so_chon_duoc >= so_can:
                break

            # Kiểm tra câu này có quá giống câu nào đã chọn không
            qua_giong = False
            for cau_da_chon in da_chon:
                diem = float(np.dot(cau["vec"], cau_da_chon["vec"]))
                if diem >= nguong_trung:
                    qua_giong = True
                    break

            if qua_giong:
                so_bi_loai = so_bi_loai + 1
            else:
                da_chon.append(cau)
                so_chon_duoc = so_chon_duoc + 1

        # Không đủ số câu cần thiết thì ghi lại để báo cho người dùng
        if so_chon_duoc < so_can:
            if len(ung_vien) == 0:
                ly_do = "kho không có câu nào ở mức này"
            else:
                ly_do = ("kho có " + str(len(ung_vien)) + " câu, "
                         + str(so_bi_loai) + " câu bị loại vì quá giống câu đã chọn")
            thieu.append({
                "bloom": ten_bloom,
                "can": so_can,
                "chon_duoc": so_chon_duoc,
                "ly_do": ly_do,
            })

    # Điểm giống nhau cao nhất giữa hai câu bất kỳ trong đề (để báo cáo)
    diem_giong_nhat = 0.0
    for i in range(len(da_chon)):
        for j in range(i + 1, len(da_chon)):
            diem = float(np.dot(da_chon[i]["vec"], da_chon[j]["vec"]))
            if diem > diem_giong_nhat:
                diem_giong_nhat = diem

    return da_chon, thieu, diem_giong_nhat


# ============================================================
# KHUÔN DỮ LIỆU GỬI LÊN (Java gửi JSON theo đúng các tên này)
# ============================================================
class YeuCauKiemTraTrung(BaseModel):
    noi_dung: str                      # câu hỏi mới
    ma_mon_hoc: Optional[str] = None   # nếu có thì chỉ so với câu cùng môn
    so_ket_qua: int = 5


class YeuCauTimKiemNguNghia(BaseModel):
    cau_truy_van: str                  # điều người dùng muốn tìm
    ma_mon_hoc: Optional[str] = None
    bloom: Optional[str] = None
    clo: Optional[str] = None
    so_ket_qua: int = 5


class YeuCauThemCauHoi(BaseModel):
    ma_mon_hoc: str
    ten_chuong: Optional[str] = None
    bloom: Optional[str] = None
    clo: Optional[str] = None
    loai_cau_hoi: str                  # "Trắc nghiệm" hoặc "Tự luận"
    noi_dung: str
    phuong_an_a: Optional[str] = None
    phuong_an_b: Optional[str] = None
    phuong_an_c: Optional[str] = None
    phuong_an_d: Optional[str] = None
    dap_an: Optional[str] = None


class YeuCauSinhDe(BaseModel):
    ma_mon_hoc: str
    tong_so_cau: int
    ty_le_bloom: Dict[str, float]      # ví dụ {"Nhận biết": 40, "Thông hiểu": 30, ...}
    nguong_trung: float = 0.70         # hai câu có cosine từ mức này không cùng vào một đề


# ============================================================
# ENDPOINT 1: kiểm tra API còn sống
# ============================================================
@app.get("/suc-khoe")
def suc_khoe():
    return {"trang_thai": "ok"}


# ============================================================
# ENDPOINT 2: STS - kiểm tra giống nhau khi thêm câu hỏi mới
# ============================================================
@app.post("/kiem-tra-trung")
def kiem_tra_trung(yeu_cau: YeuCauKiemTraTrung):
    vector_cau_moi = tao_vector(clean_text(yeu_cau.noi_dung))

    # Nếu có chọn môn thì thêm điều kiện WHERE
    cau_where = ""
    tham_so_where = []
    if yeu_cau.ma_mon_hoc:
        cau_where = "WHERE MaMonHoc = %s"
        tham_so_where = [yeu_cau.ma_mon_hoc]

    cau_sql = f"""
        SELECT MaCauHoi, MaMonHoc, Bloom, CLO, NoiDung,
               1 - (Embedding <=> %s) AS diem
        FROM CauHoi
        {cau_where}
        ORDER BY Embedding <=> %s
        LIMIT %s
    """
    # Thứ tự các giá trị phải khớp thứ tự các %s trong câu SQL
    tham_so = [vector_cau_moi] + tham_so_where + [vector_cau_moi, yeu_cau.so_ket_qua]

    ket_noi = mo_ket_noi()
    con_tro = ket_noi.cursor()
    con_tro.execute(cau_sql, tham_so)
    cac_dong = con_tro.fetchall()
    con_tro.close()
    ket_noi.close()

    danh_sach = []
    co_giong = False
    for dong in cac_dong:
        diem = float(dong[5])
        canh_bao = diem >= NGUONG_CAU_HOI
        if canh_bao:
            co_giong = True
        danh_sach.append({
            "ma_cau_hoi": dong[0],
            "ma_mon_hoc": dong[1],
            "bloom": dong[2],
            "clo": dong[3],
            "noi_dung": dong[4],
            "diem": round(diem, 3),
            "canh_bao": canh_bao,
        })

    return {"co_giong": co_giong, "ket_qua": danh_sach}


# ============================================================
# ENDPOINT 3: STR - TÌM KIẾM NGỮ NGHĨA (tìm theo nghĩa, khác tìm theo từ khóa)
# ============================================================
@app.post("/tim-kiem-ngu-nghia")
def tim_kiem_ngu_nghia(yeu_cau: YeuCauTimKiemNguNghia):
    vector_truy_van = tao_vector(clean_text(yeu_cau.cau_truy_van))

    # Ghép các điều kiện lọc mà người dùng có chọn
    cac_dieu_kien = []
    tham_so_where = []
    if yeu_cau.ma_mon_hoc:
        cac_dieu_kien.append("MaMonHoc = %s")
        tham_so_where.append(yeu_cau.ma_mon_hoc)
    if yeu_cau.bloom:
        cac_dieu_kien.append("Bloom = %s")
        tham_so_where.append(yeu_cau.bloom)
    if yeu_cau.clo:
        cac_dieu_kien.append("CLO = %s")
        tham_so_where.append(yeu_cau.clo)

    cau_where = ""
    if len(cac_dieu_kien) > 0:
        cau_where = "WHERE " + " AND ".join(cac_dieu_kien)

    cau_sql = f"""
        SELECT MaCauHoi, MaMonHoc, TenChuong, Bloom, CLO, NoiDung,
               1 - (Embedding <=> %s) AS diem
        FROM CauHoi
        {cau_where}
        ORDER BY Embedding <=> %s
        LIMIT %s
    """
    tham_so = [vector_truy_van] + tham_so_where + [vector_truy_van, yeu_cau.so_ket_qua]

    ket_noi = mo_ket_noi()
    con_tro = ket_noi.cursor()
    con_tro.execute(cau_sql, tham_so)
    cac_dong = con_tro.fetchall()
    con_tro.close()
    ket_noi.close()

    danh_sach = []
    for dong in cac_dong:
        danh_sach.append({
            "ma_cau_hoi": dong[0],
            "ma_mon_hoc": dong[1],
            "ten_chuong": dong[2],
            "bloom": dong[3],
            "clo": dong[4],
            "noi_dung": dong[5],
            "diem": round(float(dong[6]), 3),
        })

    return {"ket_qua": danh_sach}


# ============================================================
# ENDPOINT 4: lưu câu hỏi mới (kèm vector) vào kho
# ============================================================
@app.post("/them-cau-hoi")
def them_cau_hoi(yeu_cau: YeuCauThemCauHoi):
    # Văn bản đưa vào embedding: chỉ đề bài đã làm sạch (giống preprocess.py)
    noi_dung_sach = clean_text(yeu_cau.noi_dung)
    if noi_dung_sach == "":
        raise HTTPException(status_code=400, detail="Nội dung câu hỏi đang trống")
    vector_moi = tao_vector(noi_dung_sach)

    ket_noi = mo_ket_noi()
    con_tro = ket_noi.cursor()

    # Môn học phải tồn tại trong bảng MonHoc (khoá ngoại)
    con_tro.execute("SELECT 1 FROM MonHoc WHERE MaMonHoc = %s", (yeu_cau.ma_mon_hoc,))
    if con_tro.fetchone() is None:
        con_tro.close()
        ket_noi.close()
        raise HTTPException(status_code=400, detail="Mã môn học không tồn tại")

    # Tạo mã mới: lấy số lớn nhất hiện có (CH0050 -> 50), cộng 1, ghép lại CH0051
    con_tro.execute(
        "SELECT COALESCE(MAX(CAST(SUBSTRING(MaCauHoi FROM 3) AS INTEGER)), 0) FROM CauHoi"
    )
    so_lon_nhat = con_tro.fetchone()[0]
    ma_moi = "CH" + str(so_lon_nhat + 1).zfill(4)

    con_tro.execute(
        """INSERT INTO CauHoi (MaCauHoi, MaMonHoc, TenChuong, Bloom, CLO, LoaiCauHoi,
                               NoiDung, PhuongAnA, PhuongAnB, PhuongAnC, PhuongAnD,
                               DapAn, EmbedText, Embedding)
           VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
        (ma_moi, yeu_cau.ma_mon_hoc, yeu_cau.ten_chuong, yeu_cau.bloom, yeu_cau.clo,
         yeu_cau.loai_cau_hoi, yeu_cau.noi_dung,
         yeu_cau.phuong_an_a, yeu_cau.phuong_an_b, yeu_cau.phuong_an_c,
         yeu_cau.phuong_an_d, yeu_cau.dap_an, noi_dung_sach, vector_moi),
    )
    ket_noi.commit()
    con_tro.close()
    ket_noi.close()

    return {"ma_cau_hoi": ma_moi, "thong_bao": "Đã lưu câu hỏi"}


# ============================================================
# ENDPOINT 5: danh mục cho các ô chọn trên giao diện
# ============================================================
@app.get("/danh-muc")
def danh_muc():
    ket_noi = mo_ket_noi()
    con_tro = ket_noi.cursor()

    con_tro.execute("SELECT MaMonHoc, TenMonHoc FROM MonHoc ORDER BY MaMonHoc")
    mon_hoc = []
    for dong in con_tro.fetchall():
        mon_hoc.append({"ma_mon_hoc": dong[0], "ten_mon_hoc": dong[1]})

    con_tro.execute("SELECT DISTINCT CLO FROM CauHoi WHERE CLO IS NOT NULL ORDER BY CLO")
    clo = []
    for dong in con_tro.fetchall():
        clo.append(dong[0])

    con_tro.close()
    ket_noi.close()
    return {"mon_hoc": mon_hoc, "bloom": DANH_SACH_BLOOM, "clo": clo}


# ============================================================
# ENDPOINT 6: sinh đề thi theo ma trận Bloom
# ============================================================
@app.post("/sinh-de")
def sinh_de(yeu_cau: YeuCauSinhDe):
    if yeu_cau.tong_so_cau <= 0:
        raise HTTPException(status_code=400, detail="Tổng số câu phải lớn hơn 0")

    # Bước 1: đổi tỷ lệ phần trăm thành số câu của từng mức Bloom
    try:
        so_cau_theo_bloom = chia_so_cau(yeu_cau.tong_so_cau, yeu_cau.ty_le_bloom)
    except ValueError as loi:
        raise HTTPException(status_code=400, detail=str(loi))

    # Bước 2: lấy toàn bộ câu hỏi của môn học kèm vector
    ket_noi = mo_ket_noi()
    con_tro = ket_noi.cursor()
    con_tro.execute(
        """SELECT MaCauHoi, TenChuong, Bloom, CLO, LoaiCauHoi, NoiDung,
                  PhuongAnA, PhuongAnB, PhuongAnC, PhuongAnD, DapAn, Embedding
           FROM CauHoi
           WHERE MaMonHoc = %s""",
        (yeu_cau.ma_mon_hoc,),
    )
    cac_dong = con_tro.fetchall()
    con_tro.close()
    ket_noi.close()

    # Bước 3: gom câu hỏi theo từng mức Bloom
    ung_vien_theo_bloom = {}
    for dong in cac_dong:
        vector_cau = doi_vector_ra_numpy(dong[11])
        do_dai = float(np.linalg.norm(vector_cau))
        if do_dai > 0:
            vector_cau = vector_cau / do_dai         

        cau = {
            "ma_cau_hoi": dong[0],
            "ten_chuong": dong[1],
            "bloom": dong[2],
            "clo": dong[3],
            "loai_cau_hoi": dong[4],
            "noi_dung": dong[5],
            "phuong_an": {"A": dong[6], "B": dong[7], "C": dong[8], "D": dong[9]},
            "dap_an": dong[10],
            "vec": vector_cau,
        }
        ten_bloom = dong[2]
        if ten_bloom not in ung_vien_theo_bloom:
            ung_vien_theo_bloom[ten_bloom] = []
        ung_vien_theo_bloom[ten_bloom].append(cau)

    # Bước 4: chọn câu, bỏ qua câu quá giống câu đã chọn
    da_chon, thieu, diem_giong_nhat = chon_cau_cho_de(
        ung_vien_theo_bloom, so_cau_theo_bloom, yeu_cau.nguong_trung
    )

    # Bước 5: sắp xếp theo thứ tự Bloom từ thấp đến cao, bỏ vector trước khi trả về
    de_thi = []
    for ten_bloom in DANH_SACH_BLOOM:
        for cau in da_chon:
            if cau["bloom"] == ten_bloom:
                cau_tra_ve = dict(cau)
                del cau_tra_ve["vec"]
                de_thi.append(cau_tra_ve)

    return {
        "so_cau_theo_bloom": so_cau_theo_bloom,
        "so_cau_thuc_te": len(de_thi),
        "de_thi": de_thi,
        "thieu": thieu,
        "diem_giong_nhat_trong_de": round(diem_giong_nhat, 3),
    }
