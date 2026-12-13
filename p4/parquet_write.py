import os
import time
import pandas as pd

RAW = "data/england_ks4.csv"

t = time.perf_counter()
df = pd.read_csv(RAW, dtype=str, keep_default_na=False)
print(f"CSV okundu: {df.shape} - {time.perf_counter() - t:.2f} sn")
print(f"CSV boyutu: {os.path.getsize(RAW) / 1e6:.1f} MB")
print(df["RECTYPE"].value_counts())

# 1. Sadece okullar (RECTYPE 1 ve 2); toplam satırları dışarıda
df = df[df["RECTYPE"].isin(["1", "2"])].copy()
df.columns = df.columns.str.lower()

# 2. Resmi kodlar -> NaN, SP -> 0.25, "53.10%" -> "53.10"
codes = ["SUPP", "NP", "NE", "NA", "NEW", "LOWCOV", "RE", ""]
df = df.mask(df.isin(codes)).replace("SP", "0.25")
df = df.apply(lambda col: col.str.rstrip("%"))

# 3. Tamamen sayı olan sütunları sayıya çevir (okul adı, kasaba gibi metinler kalır)
num = df.apply(pd.to_numeric, errors="coerce")
is_num = num.notna().sum() == df.notna().sum()
num_cols = df.columns[is_num]
df[num_cols] = num[num_cols]
print(f"Temizlendi: {df.shape} | sayısal sütun: {is_num.sum()}, metin sütun: {(~is_num).sum()}")

# 4. Parquet olarak kaydet
os.makedirs("data/processed", exist_ok=True)
OUT = "data/processed/ks4.parquet"
df.to_parquet(OUT, index=False)

csv_mb = os.path.getsize(RAW) / 1e6
pq_mb = os.path.getsize(OUT) / 1e6
print(f"CSV {csv_mb:.1f} MB -> Parquet {pq_mb:.1f} MB (boyutun %{pq_mb / csv_mb * 100:.0f}'i)")
