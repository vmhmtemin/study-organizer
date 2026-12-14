
import os
import pandas as pd
import numpy as np


def clean_ks4_values(df):

    df = df.copy()

    original_shape = df.shape

    special_codes = ["NP", "NE", "SUPP", "LOWCOV"]

    special_counts = {
        code: int(df.eq(code).sum().sum())
        for code in special_codes
    }

    df = df.replace(special_codes, np.nan)

    numeric_probe = df.replace(
        r"^\s*-?\d+(?:\.\d+)?%\s*$",
        lambda x: x.group().replace("%", "").strip(),
        regex=True
    )

    numeric_values = numeric_probe.apply(
        pd.to_numeric,
        errors="coerce"
    )

    non_empty = df.notna() & df.ne("")

    numeric_columns = (
        numeric_values.notna().sum()
        == non_empty.sum()
    )

    numeric_columns = numeric_columns[
        numeric_columns
    ].index

    na_counts = int(
        df.loc[:, numeric_columns].eq("NA").sum().sum()
    )

    df.loc[:, numeric_columns] = (
        df.loc[:, numeric_columns].replace("NA", np.nan)
    )

    percentage_pattern = r"^\s*-?\d+(?:\.\d+)?%\s*$"

    percentage_mask = df.apply(
        lambda col: col.str.fullmatch(
            percentage_pattern,
            na=False
        )
    )

    percentage_count = int(percentage_mask.sum().sum())

    percentage_columns = percentage_mask.any()

    percentage_columns = percentage_columns[
        percentage_columns
    ].index

    df.loc[:, percentage_columns] = (
        df.loc[:, percentage_columns]
        .replace(r"%", "", regex=True)
        .apply(pd.to_numeric, errors="coerce")
    )

    report = {
        "original_rows": original_shape[0],
        "original_columns": original_shape[1],
        "cleaned_rows": df.shape[0],
        "cleaned_columns": df.shape[1],
        "special_codes": special_counts,
        "na_replacements": na_counts,
        "percentage_values_converted": percentage_count,
        "percentage_columns_converted": len(percentage_columns),
        "new_missing_values": int(df.isna().sum().sum())
    }

    return df, report


if __name__ == "__main__":

    raw_path = "data/england_ks4.csv"

    df = pd.read_csv(
        raw_path,
        dtype="string",
        keep_default_na=False,
        encoding="utf-8-sig",
        low_memory=False
    )

    print("Starting KS4 value cleaning...")

    cleaned_df, report = clean_ks4_values(df)

    os.makedirs("data/processed", exist_ok=True)

    cleaned_df.to_csv(
        "data/processed/ks4_values_clean.csv",
        index=False
    )

    with open(
        "data/processed/ks4_cleaning_report.txt",
        "w",
        encoding="utf-8"
    ) as file:

        file.write("KS4 VALUE CLEANING REPORT\n")
        file.write("========================\n\n")

        for key, value in report.items():
            file.write(f"{key}: {value}\n")

    print("\nCLEANING REPORT")

    for key, value in report.items():
        print(f"{key}: {value}")

    print("\nCleaned CSV saved successfully!")
    print("Cleaning report saved successfully!")


