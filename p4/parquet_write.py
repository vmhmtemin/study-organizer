"""Bonus, part 1: large messy data -> cleaned with pandas -> saved as Parquet.

england_ks4.csv is the largest file (5,864 rows x 429 columns). It is cleaned with
the same two functions the pipeline uses, then written once as Parquet.

    python p4/parquet_write.py        (run from the repository root, like pipeline.py)
"""
import os
import time

from clean_ks4_rows import clean_ks4_rows
from clean_ks4_values import clean_ks4_values

RAW = "data/england_ks4.csv"
OUT = "data/processed/ks4.parquet"

if __name__ == "__main__":
    start = time.perf_counter()
    df = clean_ks4_values(clean_ks4_rows(RAW))     # Esma's rows step, then Efe's values step
    os.makedirs("data/processed", exist_ok=True)
    df.to_parquet(OUT, index=False)                # needs: pip install pyarrow
    seconds = time.perf_counter() - start

    csv_mb = os.path.getsize(RAW) / 1e6
    pq_mb = os.path.getsize(OUT) / 1e6
    print(f"\nCleaned and saved {df.shape[0]:,} rows x {df.shape[1]} columns in {seconds:.2f} s")
    print(f"CSV {csv_mb:.1f} MB -> Parquet {pq_mb:.1f} MB ({pq_mb / csv_mb:.0%} of the size)")
