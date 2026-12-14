# CLEANING_REPORT_pelin.md

## england_school_information.csv (Pelin)

| # | Problem | Rows | Decision |
|---|---|---:|---|
| 1 | Missing values in GENDER | 12 | Replaced empty values with `Unknown`; categories were not guessed |
| 2 | Dates stored as text (DD-MM-YYYY) | 2 columns | Converted OPENDATE and CLOSEDATE to datetime using `%d-%m-%Y`; missing dates preserved as NaT |
| 3 | Closed schools mixed with open schools | 1,461 | Kept all records; created Boolean column `IS_CLOSED` instead of deleting historical records |
| 4 | Open, but proposed to close status | 21 | Preserved original status; classified as not closed in `IS_CLOSED` |
| 5 | NAT records | 0 | Checked all columns; no NAT records found |
| 6 | Missing URN | 0 | No action required |
| 7 | Duplicate URN | 0 | No action required |
| 8 | Final dataset validation | 25,547 | All original rows retained; 25 columns after adding `IS_CLOSED` |

**Output:** `data/school_information_cleaned.csv`

---

## england_abs.csv (Pelin)

| # | Problem | Rows | Decision |
|---|---|---:|---|
| 1 | National total rows (`LA = NAT`) mixed with school records | 3 | Removed; all 3 records also had missing URN |
| 2 | Missing URN | 3 | Removed together with the corresponding NAT records; no missing URN remained |
| 3 | PERCTOT and PPERSABS10 stored as text | 2 columns | Converted to numeric using `pd.to_numeric()` |
| 4 | Potential outliers in PERCTOT | 1,202 | Detected using IQR (upper bound: 11.2); retained because extreme values may be valid |
| 5 | Potential outliers in PPERSABS10 | 555 | Detected using IQR (upper bound: 41.2); retained because extreme values may be valid |
| 6 | Values outside the valid 0–100 range | 0 | Checked both percentage columns; no invalid values found |
| 7 | Final dataset validation | 21,318 | 3 NAT records removed; 5 columns retained |

**Output:** `data/abs_cleaned.csv`

---

## Summary (Pelin)

| Dataset | Original Rows | Final Rows | Changes |
|---|---:|---:|---|
| School Information | 25,547 | 25,547 | 12 missing GENDER values handled; 2 date columns converted; IS_CLOSED added |
| ABS | 21,321 | 21,318 | 3 NAT records removed; 2 numeric columns converted |

**Total:** 46,868 original records across both datasets. No original source files were overwritten.

**Note:** IQR outliers were identified and inspected but not removed. All percentage values were within the 0–100 range.

**Prepared by: Pelin**
