import pandas as pd


def clean_census(raw_path):
    df = pd.read_csv(raw_path, dtype=str, keep_default_na=False)

    # SORUN 1: Ülke toplamı satırları (URN = "NAT") -> sil
    df = df[df["URN"] != "NAT"]

    # SORUN 2: Sütun adları + metadata'daki yazım hatası
    df.columns = df.columns.str.lower()
    df = df.rename(columns={"pnumunclf": "pnumuncfl"})

    # SORUN 3: "NA" = bu okula sorulmadı -> NaN (0 değil)
    df = df.mask(df == "NA")

    # SORUN 4: "45.9%" -> 45.9
    pct_cols = ["pnorg", "pnorb", "psenelse", "psenelk",
                "pnumeal", "pnumengfl", "pnumuncfl", "pnumfsmever"]
    df[pct_cols] = df[pct_cols].apply(lambda col: pd.to_numeric(col.str.rstrip("%")))

    count_cols = ["nor", "norg", "norb", "tsenelse", "tsenelk", "numeal", "numengfl",
                  "numuncfl", "numfsm", "numfsmever", "norfsmever"]
    df[count_cols] = df[count_cols].apply(pd.to_numeric).astype("Int64")

    # SORUN 5: 0 öğrencili okulda yüzde 0/0 -> NaN
    df.loc[df["nor"] == 0, pct_cols] = float("nan")

    # KONTROLLER
    df["urn"] = df["urn"].astype(int)
    assert df["urn"].is_unique
    assert (df["norg"] + df["norb"] == df["nor"]).all()
    lang = df[["numeal", "numengfl", "numuncfl"]].sum(axis=1, min_count=3)
    assert (lang.dropna() == df.loc[lang.notna(), "nor"]).all()
    assert df[pct_cols].stack().dropna().between(0, 100).all()

    return df


if __name__ == "__main__":
    import os
    df = clean_census("data/england_census.csv")
    print("Temiz tablo:", df.shape)
    os.makedirs("data/processed", exist_ok=True)
    df.to_csv("data/processed/census_clean.csv", index=False)
