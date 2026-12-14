
import pandas as pd
import numpy as np
import os


def clean_ks4_values(df):

    df = df.copy()

    # Step 1: Replace special missing-value codes
    special_codes = ["NP", "NE", "SUPP", "LOWCOV"]

    df = df.replace(special_codes, np.nan)

    # Step 2: Detect percentage values in all columns
    percentage_pattern = r"^\s*-?\d+(?:\.\d+)?%\s*$"

    percentage_mask = df.apply(
        lambda col: col.str.fullmatch(
            percentage_pattern,
            na=False
        )
    )

    percentage_columns = percentage_mask.any()

    # Step 3: Remove percentage signs
    columns_to_convert = percentage_columns[
        percentage_columns
    ].index

    df[columns_to_convert] = (
        df[columns_to_convert]
        .replace(r"%", "", regex=True)
        .apply(pd.to_numeric, errors="coerce")
    )

    return df


if __name__ == "__main__":

    raw_path = "data/england_ks4.csv"

    df = pd.read_csv(
        raw_path,
        dtype="string",
        keep_default_na=False,
        encoding="utf-8-sig",
        low_memory=False
    )

    print("Original shape:", df.shape)

    cleaned_df = clean_ks4_values(df)

    print("Cleaned shape:", cleaned_df.shape)

    special_codes = ["NP", "NE", "SUPP", "LOWCOV"]

    remaining_codes = (
        cleaned_df.isin(special_codes).sum().sum()
    )

    print("Remaining special codes:", remaining_codes)

    remaining_percentages = (
        cleaned_df.select_dtypes(include="string")
        .apply(
            lambda col: col.str.contains("%", na=False)
        )
        .sum().sum()
    )

    print("Remaining percentage values:", remaining_percentages)

    os.makedirs("data/processed", exist_ok=True)

    cleaned_df.to_csv(
        "data/processed/ks4_values_clean.csv",
        index=False
    )

    print("Cleaned file saved successfully!")


