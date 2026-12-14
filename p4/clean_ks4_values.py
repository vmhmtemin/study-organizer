"""Clean numeric values in the 2023/24 KS4 dataset."""

from __future__ import annotations

from pathlib import Path
import pandas as pd


SPECIAL_CODE_MEANINGS = {
    "NP": "Not published: the measure or breakdown is not published.",
    "NE": "No entries: the school or college entered no pupils or students for the measure.",
    "SUPP": "Suppressed: data is withheld, usually because the cohort is very small.",
    "LOWCOV": "Low coverage: fewer than 50% of pupils are included in the value-added calculation.",
    "NA": "Not applicable: data is unavailable for the year or not applicable to the school or college.",
    "NEW": "New institution.",
}

SPECIAL_CODES = frozenset(SPECIAL_CODE_MEANINGS)

NON_MEASURE_COLUMNS = frozenset({
    "rectype",
    "no_results"
})


def clean_ks4_values(df: pd.DataFrame) -> pd.DataFrame:

    if not isinstance(df, pd.DataFrame):
        raise TypeError("clean_ks4_values expects a pandas DataFrame")

    cleaned = df.copy(deep=True)

    cleaned.columns = [
        str(column).strip().lower()
        for column in cleaned.columns
    ]

    if cleaned.columns.duplicated().any():
        duplicates = cleaned.columns[
            cleaned.columns.duplicated()
        ].tolist()

        raise ValueError(
            f"Duplicate column names: {duplicates}"
        )

    for column in cleaned.columns:

        values = cleaned[column].astype("string")

        normalized = values.str.strip().str.upper()

        cleaned[column] = values.mask(
            normalized.isin(SPECIAL_CODES),
            pd.NA
        )

    for column in cleaned.columns:

        if column in NON_MEASURE_COLUMNS:
            continue

        values = cleaned[column].astype("string").str.strip()

        non_empty = values.notna() & values.ne("")

        if not bool(non_empty.any()):
            continue

        normalized = values.str.upper()

        special_mask = normalized.isin(SPECIAL_CODES)

        numeric_text = values.mask(
            special_mask,
            pd.NA
        )

        numeric_text = numeric_text.str.replace(
            "%",
            "",
            regex=False
        ).str.strip()

        numeric_values = pd.to_numeric(
            numeric_text,
            errors="coerce"
        )

        valid_values = (
            numeric_values.notna()
            | special_mask
            | ~non_empty
        )

        is_numeric_column = (
            bool(valid_values.loc[non_empty].all())
            and bool(numeric_values.notna().any())
        )

        if is_numeric_column:
            cleaned[column] = numeric_values.astype("Float64")

    return cleaned


def build_ks4_cleaning_report(
    original_df: pd.DataFrame,
    cleaned_df: pd.DataFrame
) -> dict:

    original = original_df.copy()
    cleaned = cleaned_df.copy()

    original.columns = [
        str(column).strip().lower()
        for column in original.columns
    ]

    cleaned.columns = [
        str(column).strip().lower()
        for column in cleaned.columns
    ]

    special_counts = {}

    for code in SPECIAL_CODES:

        count = 0

        for column in original.columns:

            values = original[column].astype("string")

            count += int(
                values.str.strip().str.upper().eq(code).sum()
            )

        special_counts[code] = count

    numeric_columns = [
        column
        for column in cleaned.columns
        if column not in NON_MEASURE_COLUMNS
        and pd.api.types.is_numeric_dtype(cleaned[column].dtype)
    ]

    return {
        "original_rows": int(original.shape[0]),
        "original_columns": int(original.shape[1]),
        "cleaned_rows": int(cleaned.shape[0]),
        "cleaned_columns": int(cleaned.shape[1]),
        "numeric_columns_converted": len(numeric_columns),
        "numeric_column_names": numeric_columns,
        "special_code_counts": special_counts,
        "special_code_meanings": SPECIAL_CODE_MEANINGS.copy(),
        "missing_values_after_cleaning": int(
            cleaned.isna().sum().sum()
        ),
        "shape_preserved": original.shape == cleaned.shape
    }


def write_ks4_cleaning_report(
    report: dict,
    output_path: str | Path
) -> None:

    lines = [
        "KS4 VALUE CLEANING REPORT",
        "=========================",
        "",
        "DATASET SUMMARY",
        f"Input: {report['original_rows']:,} rows x {report['original_columns']:,} columns",
        f"Output: {report['cleaned_rows']:,} rows x {report['cleaned_columns']:,} columns",
        f"Numeric columns converted: {report['numeric_columns_converted']}",
        f"Missing values after cleaning: {report['missing_values_after_cleaning']:,}",
        f"Row and column shape preserved: {report['shape_preserved']}",
        "",
        "PROBLEMS, CONSEQUENCES AND CORRECTIONS",
        "",
        "1. Numeric values stored as text",
        "Problem: Numeric measures such as att8scr, p8mea and ptl2basics_94 were stored as strings.",
        "Consequence: Calculations, sorting and visualisations could treat values as text or fail.",
        "Correction: Numeric columns were converted to pandas nullable numeric values.",
        "",
        "2. Percentage values stored with a percent sign",
        "Problem: Values such as 33.3% could not be used directly as numeric values.",
        "Consequence: Numeric analysis and plotting could fail.",
        "Correction: The percent sign was removed. For example, 33.3% became 33.3.",
        "",
        "3. Special KS4 codes stored as text",
        "Problem: Special codes were mixed with numeric values.",
        "Consequence: Numeric conversion could fail or leave text in numeric columns.",
        "Correction: Documented special codes were replaced with pandas missing values.",
        "",
        "SPECIAL CODE COUNTS AND MEANINGS",
        ""
    ]

    for code in (
        "NP",
        "SUPP",
        "NE",
        "NA",
        "LOWCOV",
        "NEW"
    ):

        lines.append(
            f"{code}: {report['special_code_counts'][code]:,} cells - "
            f"{report['special_code_meanings'][code]}"
        )

    lines.extend([
        "",
        "4. Data structure",
        "Problem: Value cleaning must not change the structure prepared by the row-cleaning stage.",
        "Consequence: Changing rows or columns could break joins and later pipeline steps.",
        "Correction: The function preserves the input shape and returns one DataFrame.",
        "",
        "OUTPUT",
        "The cleaned DataFrame is saved to the configured output CSV path."
    ])

    destination = Path(output_path)

    destination.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    destination.write_text(
        "\n".join(lines) + "\n",
        encoding="utf-8"
    )


if __name__ == "__main__":

    processed_input = Path(
        "data/processed/ks4_rows_clean.csv"
    )

    raw_input = Path(
        "data/england_ks4.csv"
    )

    if processed_input.exists():
        input_path = processed_input
    else:
        input_path = raw_input

    if not input_path.exists():
        raise FileNotFoundError(
            "KS4 input not found. Expected "
            "data/processed/ks4_rows_clean.csv "
            "or data/england_ks4.csv."
        )

    output_dir = Path("data/processed")

    output_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    source_df = pd.read_csv(
        input_path,
        dtype="string",
        keep_default_na=False,
        encoding="utf-8-sig",
        low_memory=False
    )

    print("Starting KS4 value cleaning...")

    cleaned_df = clean_ks4_values(source_df)

    report = build_ks4_cleaning_report(
        source_df,
        cleaned_df
    )

    cleaned_df.to_csv(
        output_dir / "ks4_values_clean.csv",
        index=False
    )

    write_ks4_cleaning_report(
        report,
        output_dir / "ks4_cleaning_report.txt"
    )

    print("\nCLEANING REPORT")

    for key, value in report.items():
        print(f"{key}: {value}")

    print("\nCleaned CSV saved successfully!")
    print("Cleaning report saved successfully!")

