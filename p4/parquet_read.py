import time
import pandas as pd

COLUMNS = ["urn", "schname", "town", "totpups", "att8scr", "p8mea", "ptfsm6cla1a"]
ROWS = [("totpups", ">=", 100)]


def read_csv():
    return pd.read_csv("data/england_ks4.csv", dtype=str, keep_default_na=False)


def read_parquet():
    return pd.read_parquet("data/processed/ks4.parquet", columns=COLUMNS, filters=ROWS)


def best_time(func, repeat=3):
    """Fonksiyonu 3 kez çalıştırır, en hızlı süreyi döndürür (ilk açılış gecikmesi elenir)."""
    times = []
    for _ in range(repeat):
        t = time.perf_counter()
        result = func()
        times.append(time.perf_counter() - t)
    return min(times), result


csv_s, full = best_time(read_csv)
pq_s, df = best_time(read_parquet)

print(f"CSV:     {full.shape[1]} sütun x {len(full):,} satır - {csv_s:.3f} sn")
print(f"Parquet: {df.shape[1]} sütun x {len(df):,} satır - {pq_s:.3f} sn")
print(f"Parquet {csv_s / pq_s:.0f} kat daha hızlı")
print(df.head())
