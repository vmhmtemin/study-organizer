import pandas as pd


def clean_pupdest(raw_path):
    df = pd.read_csv(raw_path, dtype=str, keep_default_na=False)

    # SORUN 1: İlçe (LA) ve ülke (NAT) toplam satırları -> sil
    # (sözlükte olmayan "SN" kodu sadece bu satırlarda, onlarla birlikte gidiyor)
    df = df[df["RECTYPE"].isin(["1", "2"])].copy()
    df.columns = df.columns.str.lower()

    # SORUN 2: SUPP = gizlenmiş. Kural veriden bulundu: cohort <= 5
    supp = df["overall_dest"] == "SUPP"
    small = df["cohort"].astype(int) <= 5
    assert (supp == small).all()

    # SORUN 3-5: SUPP -> NaN, NA -> NaN (okul o yıl yoktu), SP -> 0.25, "84%" -> 84
    id_cols = ["rectype", "lea", "estab", "urn", "iclose", "schname", "nftype"]
    data_cols = [c for c in df.columns if c not in id_cols]
    df[data_cols] = (df[data_cols]
                     .mask(df[data_cols].isin(["SUPP", "NA"]))
                     .replace("SP", "0.25")
                     .apply(lambda col: col.str.rstrip("%"))
                     .apply(pd.to_numeric))

    # SORUN 6: iclose = 2 belgelenmemiş -> bilinmiyor (NA)
    df["is_closed"] = df["iclose"].map({"0": False, "1": True}).astype("boolean")

    # SORUN 7: Okul adlarında çift boşluk
    df["schname"] = df["schname"].str.split().str.join(" ")

    df[["urn", "lea", "estab"]] = df[["urn", "lea", "estab"]].astype(int)
    df = df.drop(columns=["rectype", "iclose"])

    # KONTROLLER
    assert df["urn"].is_unique
    assert (df["overall_dest"].le(df["cohort"]) | df["overall_dest"].isna()).all()
    both = df[["cohort_dis", "cohort_nondis"]].notna().all(axis=1)
    assert (df["cohort_dis"] + df["cohort_nondis"])[both].eq(df.loc[both, "cohort"]).all()
    recalc = df["overall_dest"] / df["cohort"] * 100
    assert (recalc - df["overall_destper"]).abs().dropna().le(0.5).all()
    pct_cols = [c for c in data_cols if "per" in c]
    assert df[pct_cols].stack().dropna().between(0, 100).all()

    return df


if __name__ == "__main__":
    import os
    df = clean_pupdest("data/england_ks4-pupdest.csv")
    print("Temiz tablo:", df.shape)
    os.makedirs("data/processed", exist_ok=True)
    df.to_csv("data/processed/pupdest_clean.csv", index=False)
