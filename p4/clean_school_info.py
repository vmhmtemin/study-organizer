"""Cleaning function for the England School Information dataset."""

from pathlib import Path

import pandas as pd


def clean_school_info(raw_path: str | Path) -> pd.DataFrame:
    """Load and clean School Information data, returning the cleaned DataFrame.

    The function is safe to import and call from pipeline.py. It does not write
    files; the standalone entry point below saves the result to data/processed/.
    """
    df = pd.read_csv(raw_path, dtype="string")
    df.columns = df.columns.str.strip().str.lower()

    # Keep identifier fields as strings (never numeric IDs).
    df["urn"] = df["urn"].astype("string")
    df["la"] = df["la"].astype("string")
    df["estab"] = df["estab"].astype("string")
    df["laestab"] = df["laestab"].astype("string")

    # Parse dates while preserving missing values as NaT.
    df["opendate"] = pd.to_datetime(
        df["opendate"], format="%d-%m-%Y", errors="coerce"
    )
    df["closedate"] = pd.to_datetime(
        df["closedate"], format="%d-%m-%Y", errors="coerce"
    )

    # Blank values remain missing (NA); do not invent a GENDER or ADMPOL value.
    # RELCHAR uses two source labels for the same meaning; standardize the label.
    df["relchar"] = df["relchar"].replace({"None": "Does not apply"})

    # AGEHIGH=99 is a source code meaning no upper age limit, not age 99.
    # Preserve the source code and document its meaning rather than treating it
    # as a literal age or converting it to a different numeric value.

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
