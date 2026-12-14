import pandas as pd

df = pd.read_csv(
    "data/england_school_information.csv",
    dtype=str,
    keep_default_na=False
)

print("Starting dataset:", df.shape)

print("\nSchool status distribution:")
print(df["SCHSTATUS"].value_counts())

print("\nMissing OPENDATE:", (df["OPENDATE"] == "").sum())
print("Missing CLOSEDATE:", (df["CLOSEDATE"] == "").sum())

print("\nOriginal GENDER distribution:")
print(df["GENDER"].value_counts())
print("Missing GENDER:", (df["GENDER"] == "").sum())

df["GENDER"] = df["GENDER"].replace("", "Unknown")

print("\nCleaned GENDER distribution:")
print(df["GENDER"].value_counts())

df["OPENDATE"] = pd.to_datetime(
    df["OPENDATE"], format="%d-%m-%Y", errors="coerce"
)
df["CLOSEDATE"] = pd.to_datetime(
    df["CLOSEDATE"], format="%d-%m-%Y", errors="coerce"
)

print("\nDate data types:")
print(df[["OPENDATE", "CLOSEDATE"]].dtypes)
print("OPENDATE NaT:", df["OPENDATE"].isna().sum())
print("CLOSEDATE NaT:", df["CLOSEDATE"].isna().sum())

# Keep closed schools and mark them for analysis
df["IS_CLOSED"] = df["SCHSTATUS"].eq("Closed")
print("\nClosed school marking:")
print(df["IS_CLOSED"].value_counts())

print("\nNAT value check:")
for column in df.columns:
    count = df[column].astype(str).str.strip().eq("NAT").sum()
    if count:
        print(column, ":", count)

print("\nURN check:")
print("Missing URN:", df["URN"].astype(str).str.strip().eq("").sum())
print("Duplicate URN:", df["URN"].duplicated().sum())

df.to_csv("data/school_information_cleaned.csv", index=False)
print("\nFinal dataset:", df.shape)
print("Cleaned School Information dataset saved successfully!")
