import psycopg2
from pgvector.psycopg2 import register_vector
from FlagEmbedding import BGEM3FlagModel
from preprocess import clean_text     

NGUONG = 0.70     
TOP_K = 5

# nạp mô hình 
model = BGEM3FlagModel("BAAI/bge-m3", use_fp16=False)

# Kết nối PostgreSQL trong Docker
conn = psycopg2.connect(
    host="localhost", port=5433,
    dbname="ngan_hang_cau_hoi", user="postgres", password="123456",
)
register_vector(conn)
cur = conn.cursor()

while True:
    cau_moi = input("\nNhập câu hỏi mới (Enter để thoát): ").strip()
    if not cau_moi:
        break

    # làm sạch câu hỏi
    cau_sach = clean_text(cau_moi)

    # chuyển câu hỏi -> vector
    vec = model.encode([cau_sach], max_length=256)["dense_vecs"][0]

    # truy vấn Top-k: độ tương đồng = 1 - khoảng cách 
    # khoang_cach(A, B) = (A . B) / (|A| * |B|)
    cur.execute(
        """SELECT MaCauHoi, MaMonHoc, Bloom, CLO, EmbedText,
                  1 - (Embedding <=> %s) AS do_tuong_dong
           FROM CauHoi
           ORDER BY Embedding <=> %s
           LIMIT %s""",
        (vec, vec, TOP_K),
    )

    for ma, mon, bloom, clo, noi_dung, diem in cur.fetchall():
        co = "  << TRÙNG" if diem >= NGUONG else ""
        print(f"{diem:.3f} | {ma} | {mon} | {bloom} | {clo} | {noi_dung}{co}")

cur.close()
conn.close()