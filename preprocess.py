# thư viện làm sạch
import re  
import sys
# thư viện html
import html
# thư viện unicode
import unicodedata
# thư viện đọc xlsx
import pandas as pd

# ký tự điều khiển 
# ký tự ẩn
# ký tự BOM uft-8
CTRL_RE = re.compile(r"[\u0000-\u0008\u000b\u000c\u000e-\u001f\u200b-\u200f\ufeff]")

# ký tự space
SPACE_RE = re.compile(r"\s+")

# ký tự html
HTML_TAG_RE = re.compile(
    r"</?(p|div|span|br|b|i|u|strong|em|ul|ol|li|table|tr|td|th|h[1-6])\b[^>]*>",
    re.I,
)

# ký hiệu Markdown
MARKDOWN_RE = re.compile(r"(\*\*|__|`{1,3}|^#{1,6}\s*|^\s*[-*+]\s+|^>\s*)", re.M)

# Hàm làm sạch dữ liệu
def clean_text(s):
    # NaN -> ""
    if pd.isna(s):
        return ""
    s = str(s)

    # &amp; -> &
    s = html.unescape(s)

    # Unicode -> NFC (^NFD)
    s = unicodedata.normalize("NFC", s) 

    # xoá ký tự điều khiển - ký tự ẩn - ký tự bom 
    s = CTRL_RE.sub("", s)

    # xoá ký tự html
    s = HTML_TAG_RE.sub(" ", s)

    # xoá ký tự Markdown 
    s = MARKDOWN_RE.sub("", s)

    # xóa ký tự space
    s = SPACE_RE.sub(" ", s).strip()

    return s

# Hàm nối dữ liệu
def build_embed_text(row, with_options):
    text = row["NoiDung_clean"]
    if with_options and row.get("LoaiCauHoi") == "Trắc nghiệm":
        opts = [row.get(f"PhuongAn{c}_clean", "") for c in "ABCD"]
        text += " " + " ".join(o for o in opts if o)
    return text


def main(src, dst, with_options=False):
    df = pd.read_excel(src)
    so_dong_dau = len(df)

    # Gọi hàm clean_text
    for col in ["NoiDung", "PhuongAnA", "PhuongAnB", "PhuongAnC", "PhuongAnD"]:
        if col in df.columns:
            df[col + "_clean"] = df[col].map(clean_text)

    # Gọi hàm build_embed_text
    df["EmbedText"] = df.apply(build_embed_text, axis=1, with_options=with_options)

    # loại câu rỗng
    df = df[df["EmbedText"].str.len() > 0]
    so_cau_rong = so_dong_dau - len(df)

    # loại câu trùng khớp tuyệt đối trong cùng môn
    trung = df.duplicated(subset=["MaMonHoc", "EmbedText"], keep="first")
    so_cau_trung = int(trung.sum())
    df = df[~trung]

    # Thống kê để đưa vào báo cáo
    print(f"Số câu ban đầu: {so_dong_dau}")
    print(f"Câu rỗng bị loại: {so_cau_rong}")
    print(f"Câu trùng bị loại: {so_cau_trung}")
    print(f"Số câu còn lại: {len(df)}")

    # Lưu file kết quả 
    if dst.endswith(".csv"):
        df.to_csv(dst, index=False, encoding="utf-8-sig")
    else:
        df.to_excel(dst, index=False)
    print("Đã lưu:", dst)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    main(args[0], args[1], with_options="--options" in sys.argv)
