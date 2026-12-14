import os
import pandas as pd


def clean_ks4_rows(raw_path, selected_columns=None):

    # 1. Read CSV and automatically handle short rows
    df = pd.read_csv(
        raw_path,
        dtype=str,
        keep_default_na=False,
        encoding="utf-8-sig"
    )

    print("Raw shape:", df.shape)
    original_columns = len(df.columns)

    # 2. Standardize column names
    df.columns = df.columns.str.strip().str.lower()

    # 3. Keep school-level records only
    df = df[df["rectype"].isin(["1", "2"])].copy()

    print("School records:", len(df))

    # 4. Check and convert URN
    df["urn"] = df["urn"].str.strip()

    print("Empty URN:", (df["urn"] == "").sum())

    df = df[df["urn"] != ""].copy()
    df["urn"] = df["urn"].astype(int)

    print("Duplicate URN:", df["urn"].duplicated().sum())

    # 5. Identify schools without KS4 results
    df["no_results"] = df.loc[:, "tpup":].eq("").all(axis=1)

    print("Schools without results:", df["no_results"].sum())

    # 6. Validation
    assert df["urn"].is_unique
    assert df["rectype"].isin(["1", "2"]).all()
    assert len(df.columns) == original_columns + 1

    # 7. Optional column selection
    if selected_columns is not None:
        columns = pd.Index(selected_columns).str.lower()

        if "urn" not in columns:
            raise ValueError("URN must be retained")

        if "no_results" not in columns:
            columns = columns.append(pd.Index(["no_results"]))

        df = df[columns].copy()

    return df.reset_index(drop=True)


if __name__ == "__main__":

    df = clean_ks4_rows("data/england_ks4.csv")

    os.makedirs("data/processed", exist_ok=True)

    df.to_csv("data/processed/ks4_rows_clean.csv", index=False)

    print("Final shape:", df.shape)
    print("Cleaned CSV saved successfully.")