"""Cleaning function for the England school absence dataset."""

from pathlib import Path

import pandas as pd


def clean_abs(raw_path: str | Path) -> pd.DataFrame:
    """Load and clean absence data, returning the cleaned DataFrame.

    The function is safe to import and call from pipeline.py. It does not write
    files; the standalone entry point below saves the result to data/processed/.
    """
    df = pd.read_csv(raw_path, dtype="string")
    df.columns = df.columns.str.strip().str.lower()

    # National aggregate rows are not individual school records. In this file,
    # all three NAT rows are also the rows with missing URN.
    df = df.loc[~df["la"].str.strip().eq("NAT")].copy()

    # Keep URN as a string identifier and convert only percentage measures.
    df["urn"] = df["urn"].astype("string")
    df["perctot"] = pd.to_numeric(df["perctot"], errors="coerce")
    df["ppersabs10"] = pd.to_numeric(df["ppersabs10"], errors="coerce")

    # IQR outliers are intentionally retained: they can represent real school
    # absence patterns, including specialist settings.
    return df


if __name__ == "__main__":
    source_path = Path("data/england_abs.csv")
    output_dir = source_path.parent / "processed"
    output_dir.mkdir(parents=True, exist_ok=True)

    cleaned_df = clean_abs(source_path)
    output_path = output_dir / "abs_cleaned.csv"
    cleaned_df.to_csv(output_path, index=False)
    print(f"Cleaned absence data saved to: {output_path}")
    print(f"Rows: {len(cleaned_df):,}; columns: {len(cleaned_df.columns):,}")
