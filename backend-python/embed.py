import numpy as np
import pandas as pd
from FlagEmbedding import BGEM3FlagModel

# EmbedText -> "EmbedText"
df = pd.read_excel("data/cauhoi_clean.xlsx")
texts = df["EmbedText"].tolist()

# mô hình bge-m3
model = BGEM3FlagModel("BAAI/bge-m3", use_fp16=False)

# texts -> vector texts (encode)
vectors = model.encode(texts, batch_size=12, max_length=256)["dense_vecs"]

# kích thước ma trận 50x1024
print("Kích thước:", vectors.shape)   

# lưu vector và mã câu hỏi
np.save("data/embeddings.npy", vectors)
df[["MaCauHoi"]].to_excel("data/ids.xlsx", index=False)