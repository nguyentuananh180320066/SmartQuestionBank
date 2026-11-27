import numpy as np
import pandas as pd
import psycopg2
from pgvector.psycopg2 import register_vector

# đọc dữ liệu và vector 
df = pd.read_excel("data/cauhoi_clean.xlsx")
vectors = np.load("data/embeddings.npy")
assert len(df) == len(vectors), "Số câu hỏi và số vector không khớp"

# ô trống -> none
df = df.astype(object).where(df.notna(), None)

# kết nối tới PostgreSQL trong Docker (cổng 5433)
conn = psycopg2.connect(
    host="localhost", port=5433,
    dbname="ngan_hang_cau_hoi", user="postgres", password="123456",
)
register_vector(conn)          # cho phép truyền numpy array vào cột vector
cur = conn.cursor()

# Nạp bảng MonHoc 
for ma, ten in df[["MaMonHoc", "TenMonHoc"]].drop_duplicates().itertuples(index=False):
    cur.execute(
        "INSERT INTO MonHoc (MaMonHoc, TenMonHoc) VALUES (%s, %s) "
        "ON CONFLICT (MaMonHoc) DO NOTHING",
        (ma, ten),
    )

# Nạp bảng CauHoi kèm vector
for i, r in df.iterrows():
    cur.execute(
        """INSERT INTO CauHoi (MaCauHoi, MaMonHoc, TenChuong, Bloom, CLO, LoaiCauHoi,
                               NoiDung, PhuongAnA, PhuongAnB, PhuongAnC, PhuongAnD,
                               DapAn, EmbedText, Embedding)
           VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
           ON CONFLICT (MaCauHoi) DO NOTHING""",
        (r["MaCauHoi"], r["MaMonHoc"], r["TenChuong"], r["Bloom"], r["CLO"],
         r["LoaiCauHoi"], r["NoiDung"], r["PhuongAnA"], r["PhuongAnB"],
         r["PhuongAnC"], r["PhuongAnD"], r["DapAn"], r["EmbedText"], vectors[i]),
    )

conn.commit()
cur.execute("SELECT COUNT(*) FROM CauHoi")
print("Số câu hỏi trong CSDL:", cur.fetchone()[0])
cur.close()
conn.close()