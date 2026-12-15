# Cleaning Report — Efe (KS4 values)

**File:** `england_ks4.csv` · **Function:** `clean_ks4_values(df)` in `p4/clean_ks4_values.py`
**Input:** the output of `clean_ks4_rows` (5,709 schools × 430 columns) · **Output:** same shape, one DataFrame

## Problems and fixes

| # | Problem | Cells / columns | What it caused | Decision |
|---|---|---:|---|---|
| 1 | `NP` (not published), e.g. no Progress 8 for independent schools | 434,642 cells | Columns read as text; mean/plot impossible | NaN, **not 0**: the value exists but is not published |
| 2 | `SUPP` (suppressed, small cohort) | 174,992 cells | Same | NaN: hidden on purpose to protect pupils; never imputed |
| 3 | `NE` (no entries) | 169,729 cells | Same | NaN: the school entered no pupils; 0% would claim they all failed |
| 4 | `NA` (not applicable for the school / year) | 9,708 cells | Same | NaN |
| 5 | `LOWCOV` (fewer than 50% of pupils in the value-added measure) | 490 cells | A shown value would be unreliable | NaN: too few pupils behind it to trust |
| 6 | `NEW` (new institution, e.g. in `totpups`) | 62 cells | Pupil-count column read as text | NaN: a new school has no count yet |
| 7 | Percentages stored as text (`"53.10%"`) | 362,958 cells | Sorting and maths treat them as text | `%` removed, converted to float (53.1) |
| 8 | Numbers stored as text (`"33.3"`) | 411 columns | SQL and charts cannot calculate | A column becomes numeric only if **every** non-missing value is a number; 16 real text columns (names, towns, codes) stay text |
| 9 | Columns from `clean_ks4_rows` | `urn`, `rectype`, `no_results` | Converting them would break the merge | Kept with their own types (`urn` int, `no_results` True/False) |

## Nuance: why none of the codes becomes 0

Each code says **why** a value is missing, and none of them means "zero":
`NE` means no pupils were entered, `SUPP` means the number is hidden, `NP` means it is not published.
Writing 0 would turn "we do not know" into "every pupil failed" and would pull school averages down.
The meanings come from the official dictionary (`metadata/abbreviations.xlsx`).

## Checks (assert)

- Shape unchanged (5,709 × 430); `urn` identical before and after.
- No official code is left as text in any measure column.

## Method

Vectorized pandas only (`isin`, `mask`, `str.rstrip`, `pd.to_numeric` via `apply` on columns); no loop over rows or columns.
Tested with pandas 2.2 and 3.0, alone and inside `pipeline.py` (the values reach SQLite as numbers).
