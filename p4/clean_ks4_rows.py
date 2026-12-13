import csv
import pandas as pd
from collections import Counter


def clean_ks4_rows(raw_path, selected_columns=None):

    # 1. Read the raw CSV file
    with open(raw_path, encoding="utf-8-sig", newline="") as file:
        reader = csv.reader(file)
        header = next(reader)
        rows = list(reader)

    print("Raw rows:", len(rows))
    print("Raw row lengths:", Counter(len(row) for row in rows))

    # 2. Filter and repair rows
    cleaned_rows = []

    for row in rows:
        if not row or row[0] not in ("1", "2"):
            continue

        if len(row) > len(header):
            raise ValueError("Unexpected extra fields")

        row = row + [""] * (len(header) - len(row))
        cleaned_rows.append(row)

    # 3. Create DataFrame
    df = pd.DataFrame(cleaned_rows, columns=header)

    # 4. Check and convert URN
    df["URN"] = df["URN"].str.strip()
    print("Empty URN:", (df["URN"] == "").sum())

    df = df[df["URN"] != ""].copy()
    df["URN"] = df["URN"].astype(int)

    print("Duplicate URN:", df["URN"].duplicated().sum())

    # 5. Validation
    assert df["URN"].is_unique
    assert df["RECTYPE"].isin(["1", "2"]).all()
    assert len(df.columns) == len(header)

    # 6. Optional column selection
    if selected_columns is not None:
        if "URN" not in selected_columns:
            raise ValueError("URN must be retained")

        df = df[selected_columns].copy()

    return df.reset_index(drop=True)


if __name__ == "__main__":
    import os

    df = clean_ks4_rows("data/england_ks4.csv")

    os.makedirs("data/processed", exist_ok=True)

    df.to_csv("data/processed/ks4_rows_clean.csv", index=False)

    print("Final shape:", df.shape)
    print("Cleaned CSV saved successfully.")