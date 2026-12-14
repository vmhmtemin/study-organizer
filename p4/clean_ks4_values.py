
import pandas as pd
import numpy as np
import os


def clean_ks4_values(df):

    df = df.copy()

    special_codes = ["NP", "NE", "NA", "SUPP", "LOWCOV"]

    df = df.replace(special_codes, np.nan)

    percentage_pattern = r"^\s*(-?\d+(?:\.\d+)?)%\s*$"

    df = df.replace(
        percentage_pattern,
        r"\1",
        regex=True
    )

    numeric_df = df.apply(
        pd.to_numeric,
        errors="coerce"
    )

    valid_columns = (
        numeric_df.notna().sum()
        == df.notna().sum()
    )

    columns_to_convert = valid_columns[valid_columns].index

    df[columns_to_convert] = numeric_df[columns_to_convert]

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

    special_codes = ["NP", "NE", "NA", "SUPP", "LOWCOV"]

    print("Remaining special codes:")
    print(cleaned_df.isin(special_codes).sum().sum())

    print("Remaining percentage values:")
    print(
        cleaned_df.select_dtypes(include="string")
        .apply(lambda col: col.str.contains("%", na=False))
        .sum().sum()
    )

    os.makedirs("data/processed", exist_ok=True)

    cleaned_df.to_csv(
        "data/processed/ks4_values_clean.csv",
        index=False
    )

    print("Cleaned file saved successfully!")

