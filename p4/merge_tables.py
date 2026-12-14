"""Joins the five cleaned school tables into one table, one row per school (URN)."""

import pandas as pd

# school_information is the base: it lists every school once (open and closed).
# The other tables add their own measures to it.
BASE = "school_info"

# Identity columns that also appear in the other tables. They describe the same
# school, so the base keeps them and the other tables drop their copies. Without
# this, pandas would add schname_x / schname_y pairs.
ID_COLUMNS = ["la", "lea", "estab", "laestab", "schname", "schname_ac", "address1",
              "address2", "address3", "town", "pcode", "telnum", "rectype",
              "schooltype", "admpol", "nftype", "is_closed"]


def merge_schools(tables):
    """tables: {"school_info": df, "census": df, ...}, each with a unique int "urn".

    Returns (merged, coverage):
      merged    one row per school of the base table, plus in_<table> True/False
      coverage  one dictionary per table: rows, matched, not in the base
    """
    base = tables[BASE]
    assert base["urn"].is_unique, "Base table URNs must be unique."
    merged = base.copy()
    coverage = [{"table": BASE, "rows": len(base), "matched": len(base), "not_in_base": 0}]

    for name, table in tables.items():
        if name == BASE:
            continue
        assert table["urn"].dtype == merged["urn"].dtype, f"{name}: urn must be int like the base"
        right = table.drop(columns=[c for c in ID_COLUMNS if c in table.columns])

        # Two tables must not bring the same measure name; pandas would rename them silently.
        clash = (set(merged.columns) & set(right.columns)) - {"urn"}
        assert not clash, f"{name}: column names already in the merged table: {sorted(clash)}"

        rows_before = len(merged)
        merged = merged.merge(
            right,
            on="urn",
            how="left",                   # keep every school; a missing table gives NaN
            validate="one_to_one",        # raises MergeError if a URN repeats on either side
            indicator=f"_{name}",         # "both" or "left_only" for every row
        )
        assert len(merged) == rows_before, f"{name}: the merge added or removed rows"

        merged[f"in_{name}"] = merged.pop(f"_{name}").eq("both")
        matched = int(merged[f"in_{name}"].sum())
        not_in_base = int((~table["urn"].isin(base["urn"])).sum())
        assert matched + not_in_base == len(table), f"{name}: rows were lost in the merge"

        coverage.append({"table": name, "rows": len(table), "matched": matched,
                         "not_in_base": not_in_base})

    # Final checks on the joined table
    assert merged["urn"].is_unique
    assert len(merged) == len(base)
    if "no_results" in merged.columns:
        # no_results comes from ks4: True/False for ks4 schools, empty for all others
        assert merged.loc[merged["in_ks4"], "no_results"].notna().all()
        assert merged.loc[~merged["in_ks4"], "no_results"].isna().all()
    if "in_pupdest" in merged.columns and "in_ks4" in merged.columns:
        # destinations are reported for KS4 schools, so they must be a subset
        assert not (merged["in_pupdest"] & ~merged["in_ks4"]).any(), "pupdest school missing from ks4"

    return merged, coverage


if __name__ == "__main__":
    # Quick test with three tiny tables (no data files needed)
    base = pd.DataFrame({"urn": [1, 2, 3], "schname": ["A", "B", "C"]})
    census = pd.DataFrame({"urn": [1, 2, 9], "schname": ["A", "B", "X"], "nor": [100, 200, 50]})
    abs_ = pd.DataFrame({"urn": [3], "perctot": [6.5]})
    merged, coverage = merge_schools({"school_info": base, "census": census, "abs": abs_})
    print(merged)
    print(coverage)          # census: 3 rows, 2 matched, 1 not in the base (urn 9)
    try:
        merge_schools({"school_info": base, "census": pd.concat([census, census])})
    except pd.errors.MergeError:
        print("Repeated URN refused by validate='one_to_one'")
