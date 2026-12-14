"""Cleaning function for the England school absence dataset."""

from pathlib import Path

import pandas as pd


def clean_abs(raw_path: str | Path) -> pd.DataFrame:
    """Load and clean absence data, returning the cleaned DataFrame."""
    # Preserve literal strings; only truly empty cells become NA.
    df = pd.read_csv(raw_path, dtype="string", keep_default_na=False)
    df = df.replace("", pd.NA)
    df.columns = df.columns.str.strip().str.lower()

    # National aggregate rows are not individual school records. In this file,
    # all three NAT rows are also the rows with missing URN.
    df = df.loc[~df["la"].str.strip().eq("NAT")].copy()

    # URN must match the integer dtype used by the other project datasets.
    df["urn"] = df["urn"].astype(int)
    df["perctot"] = pd.to_numeric(df["perctot"], errors="coerce")
    df["ppersabs10"] = pd.to_numeric(df["ppersabs10"], errors="coerce")

    # IQR outliers are intentionally retained: they can represent real school
    # absence patterns, including specialist settings.
    assert df["urn"].is_unique, "Absence dataset URN values must be unique."
    for column in ("perctot", "ppersabs10"):
        assert df[column].between(0, 100).all(), (
            f"{column} contains values outside the valid 0-100 range."
        )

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
