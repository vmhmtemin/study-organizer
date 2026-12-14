"""Clean numeric values in the 2023/24 KS4 dataset (step 2, after clean_ks4_rows)."""

from pathlib import Path

import pandas as pd

# Official meanings: metadata/abbreviations.xlsx. None of these codes means 0.
SPECIAL_CODE_MEANINGS = {
    "NP": "Not published: the measure or breakdown is not published.",
    "NE": "No entries: the school entered no pupils for the measure.",
    "SUPP": "Suppressed: withheld, usually because the cohort is very small.",
    "LOWCOV": "Low coverage: fewer than 50% of pupils are in the value-added calculation.",
    "NA": "Not applicable: not available for the year or not applicable to the school.",
    "NEW": "New institution.",
}
SPECIAL_CODES = list(SPECIAL_CODE_MEANINGS)

# Columns made by clean_ks4_rows: they are not KS4 measures and keep their type.
KEEP_COLUMNS = ["urn", "rectype", "no_results"]


def clean_ks4_values(df):
    """Codes -> NaN, "53.10%" -> 53.1, number-only columns -> numbers.

    Takes the DataFrame from clean_ks4_rows and returns ONE DataFrame.
    Vectorized: no loop over rows or columns.
    """
    df = df.copy()
    df.columns = df.columns.str.strip().str.lower()
    cols = [c for c in df.columns if c not in KEEP_COLUMNS]
    text = df[cols].astype("object")

    # Counts for the cleaning report, before anything changes
    codes = text.apply(lambda c: c.str.strip().str.upper())
    counts = {code: int(codes.eq(code).sum().sum()) for code in SPECIAL_CODES}
    percents = int(text.apply(lambda c: c.str.fullmatch(r"\s*-?\d+(?:\.\d+)?%\s*", na=False)).sum().sum())

    # 1. Official codes and empty cells -> missing (NaN), never 0
    text = text.mask(codes.isin(SPECIAL_CODES) | codes.eq(""))

    # 2. "53.10%" -> "53.10"
    text = text.apply(lambda c: c.str.strip().str.rstrip("%"))

    # 3. A column is numeric only if EVERY non-missing value is a number
    numbers = text.apply(pd.to_numeric, errors="coerce")
    is_numeric = numbers.notna().sum().eq(text.notna().sum()) & numbers.notna().any()
    num_cols = text.columns[is_numeric]
    text[num_cols] = numbers[num_cols]

    cleaned = pd.concat([df[[c for c in df.columns if c in KEEP_COLUMNS]], text], axis=1)[df.columns]
    cleaned[num_cols] = cleaned[num_cols].astype("float64")

    # Checks
    assert cleaned.shape == df.shape
    assert cleaned["urn"].equals(df["urn"])
    assert not cleaned[cols].isin(SPECIAL_CODES).any().any()

    cleaned.attrs["report"] = {
        "special_code_counts": counts,
        "percent_values_converted": percents,
        "numeric_columns": int(is_numeric.sum()),
        "text_columns": int((~is_numeric).sum()),
    }
    return cleaned


if __name__ == "__main__":
    from clean_ks4_rows import clean_ks4_rows

    rows = clean_ks4_rows("data/england_ks4.csv")
    cleaned = clean_ks4_values(rows)
    report = cleaned.attrs["report"]

    Path("data/processed").mkdir(parents=True, exist_ok=True)
    cleaned.to_csv("data/processed/ks4_values_clean.csv", index=False)

    print("\nKS4 VALUE CLEANING")
    print(f"Shape: {cleaned.shape} (unchanged)")
    print(f"Numeric columns: {report['numeric_columns']}, text columns: {report['text_columns']}")
    print(f"Percent values converted: {report['percent_values_converted']:,}")
    for code, count in report["special_code_counts"].items():
        print(f"  {code:<7}{count:>9,}  {SPECIAL_CODE_MEANINGS[code]}")
    print("Saved: data/processed/ks4_values_clean.csv")
