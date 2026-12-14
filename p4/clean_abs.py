import pandas as pd

df = pd.read_csv(
    "data/england_abs.csv",
    dtype=str,
    keep_default_na=False
)

print("Starting dataset:", df.shape)
print("\nColumns:", df.columns.tolist())
print("\nMissing values:")
print((df == "").sum())

print("\nNAT value check:")
for column in df.columns:
    count = df[column].astype(str).str.strip().eq("NAT").sum()
    if count:
        print(column, ":", count)

print("\nNAT rows:")
print(df[df["LA"].str.strip() == "NAT"])
print("\nRows with missing URN:")
print(df[df["URN"].str.strip() == ""])

# The three NAT records are also the three records with missing URN
df = df[df["LA"].str.strip() != "NAT"].copy()

print("\nAfter removing NAT records:")
print("New shape:", df.shape)
print("Remaining NAT:", (df["LA"].str.strip() == "NAT").sum())
print("Remaining missing URN:", df["URN"].str.strip().eq("").sum())

df["PERCTOT"] = pd.to_numeric(df["PERCTOT"], errors="coerce")
df["PPERSABS10"] = pd.to_numeric(df["PPERSABS10"], errors="coerce")

print("\nPERCTOT statistics:")
print(df["PERCTOT"].describe())
print("\nPPERSABS10 statistics:")
print(df["PPERSABS10"].describe())

# Detect potential outliers with IQR; retain them
for column in ["PERCTOT", "PPERSABS10"]:
    q1 = df[column].quantile(0.25)
    q3 = df[column].quantile(0.75)
    iqr = q3 - q1
    lower_bound = q1 - 1.5 * iqr
    upper_bound = q3 + 1.5 * iqr

    outliers = df[
        (df[column] < lower_bound) |
        (df[column] > upper_bound)
    ]

    print(f"\n{column} outlier analysis:")
    print("Q1:", q1)
    print("Q3:", q3)
    print("IQR:", iqr)
    print("Lower bound:", lower_bound)
    print("Upper bound:", upper_bound)
    print("Outlier count:", len(outliers))

print("\nValues outside the 0-100 range:")
for column in ["PERCTOT", "PPERSABS10"]:
    invalid = df[(df[column] < 0) | (df[column] > 100)]
    print(f"{column}: {len(invalid)}")

df.to_csv("data/abs_cleaned.csv", index=False)
print("\nFinal dataset:", df.shape)
print("Cleaned ABS dataset saved successfully!")
