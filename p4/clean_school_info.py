"""Cleaning function for the England School Information dataset."""

from pathlib import Path

import pandas as pd


def clean_school_info(raw_path: str | Path) -> pd.DataFrame:
    """Load and clean School Information data, returning the cleaned DataFrame."""
    # Preserve literal strings such as "None"; only truly empty cells become NA.
    df = pd.read_csv(raw_path, dtype="string", keep_default_na=False)
    df = df.replace("", pd.NA)
    df.columns = df.columns.str.strip().str.lower()

    # URN must use the same integer dtype as the other project datasets.
    df["urn"] = df["urn"].astype(int)

    # Keep other identifier fields as text.
    for column in ("la", "estab", "laestab"):
        if column in df.columns:
            df[column] = df[column].astype("string")

    # Parse dates while preserving genuinely missing values as NaT.
    df["opendate"] = pd.to_datetime(
        df["opendate"], format="%d-%m-%Y", errors="coerce"
    )
    df["closedate"] = pd.to_datetime(
        df["closedate"], format="%d-%m-%Y", errors="coerce"
    )

    # Standardize the two literal source labels without changing real blanks.
    df["relchar"] = df["relchar"].replace({"None": "Does not apply"})

    # Age fields are numeric for dashboard use. AGEHIGH=99 remains the source
    # code for "no upper age limit"; it is not interpreted as a literal age.
    for column in ("agelow", "agehigh"):
        if column in df.columns:
            df[column] = pd.to_numeric(df[column], errors="coerce")

    # A closed record is a genuine closure only if no replacement school with
    # the same LAESTAB opened the following day under a different URN.
    closed = df.loc[
        df["schstatus"].eq("Closed"), ["urn", "laestab", "closedate"]
    ].rename(columns={"urn": "closed_urn", "closedate": "closed_date"})
    opened = df.loc[
        df["schstatus"].eq("Open"), ["urn", "laestab", "opendate"]
    ].rename(columns={"urn": "open_urn", "opendate": "open_date"})

    transitions = closed.merge(opened, on="laestab", how="inner")
    reopened_urns = transitions.loc[
        transitions["closed_urn"].ne(transitions["open_urn"])
        & transitions["open_date"].eq(
            transitions["closed_date"] + pd.Timedelta(days=1)
        ),
        "closed_urn",
    ].dropna().unique()

    df["is_closed"] = (
        df["schstatus"].eq("Closed") & ~df["urn"].isin(reopened_urns)
    )

    assert df["urn"].is_unique, "School Information URN values must be unique."
    return df


if __name__ == "__main__":
    source_path = Path("data/england_school_information.csv")
    output_dir = source_path.parent / "processed"
    output_dir.mkdir(parents=True, exist_ok=True)

    cleaned_df = clean_school_info(source_path)
    output_path = output_dir / "school_information_cleaned.csv"
    cleaned_df.to_csv(output_path, index=False)
    print(f"Cleaned School Information data saved to: {output_path}")
    print(f"Rows: {len(cleaned_df):,}; columns: {len(cleaned_df.columns):,}")
    print(f"Genuine closures: {int(cleaned_df['is_closed'].sum()):,}")
    print(f"Missing RELCHAR: {int(cleaned_df['relchar'].isna().sum()):,}")
