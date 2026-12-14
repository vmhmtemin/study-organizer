# Cleaning Report — Pelin

## 1. School Information (`england_school_information.csv`)

| # | Problem | Rows | Decision |
|---|---|---:|---|
| 1 | Missing `GENDER` values | 12 | Kept as missing (`NA`); no category was invented. |
| 2 | Missing `ADMPOL` values | 1,203 | Kept as missing (`NA`). These are not the same as the source category `Not applicable`. |
| 3 | Date fields stored as text | 2 columns | Parsed `OPENDATE` and `CLOSEDATE` using `%d-%m-%Y`; missing dates remain `NaT`. |
| 4 | Duplicate religious-character labels | 4,136 literal `None` values | Preserved literal `None` during CSV import, then standardized them to `Does not apply`; 536 genuinely blank `RELCHAR` values remain missing. |
| 5 | `AGEHIGH = 99` source code | 210 | Preserved `99`; documented as “no upper age limit,” not interpreted as age 99. |
| 6 | Closed records that are academy conversions | 991 | Matched the same `LAESTAB` with a different `URN` opening the following day; these are not counted as genuine closures. |
| 7 | Genuine school closures | 470 | `is_closed` is true only for closed records without the next-day replacement match. |
| 8 | Identifier and column conventions | All rows | Column names converted to lowercase; `urn` converted to `int`; `la`, `estab`, and `laestab` retained as strings. |
| 9 | Numeric age fields and validation | `AGELOW`, `AGEHIGH` | Converted age fields to numeric; preserved `AGEHIGH = 99` as the documented no-upper-age-limit source code. Asserted URN uniqueness. |
| 10 | Final dataset | 25,547 | All source rows retained; `is_closed` added. |

**Output:** `data/processed/school_information_cleaned.csv`

### Closure logic

The source contains 1,461 rows with `SCHSTATUS = Closed`. However, 991 of these share the same `LAESTAB` as a replacement school with a different `URN` whose `OPENDATE` is exactly one day after the previous record's `CLOSEDATE`. These represent academy conversions/re-openings rather than genuine closures. Therefore, the cleaned `is_closed` flag identifies 470 genuine closures, not all 1,461 historical closed records.

## 2. Absence Data (`england_abs.csv`)

| # | Problem | Rows | Decision |
|---|---|---:|---|
| 1 | National aggregate rows (`LA = NAT`) | 3 | Removed; all three also have missing `URN`. |
| 2 | Percentage measures stored as text | 2 columns | Converted `PERCTOT` and `PPERSABS10` to numeric. |
| 3 | Potential IQR outliers in `PERCTOT` | 1,202 | Retained; IQR identifies unusual values, not necessarily errors. |
| 4 | Potential IQR outliers in `PPERSABS10` | 555 | Retained; no values outside the valid 0–100 range. |
| 5 | High total absence (`PERCTOT > 30`) | 76 | 70 match school-information records classified as special schools; this supports retaining the high values as plausible observations. |
| 6 | Two most extreme `PERCTOT` values | 2 | Values are 68.1% and 56.4%; their URNs do not appear in the School Information file, so their school identities/types could not be verified through this join. |
| 7 | Final dataset | 21,318 | Three `NAT` rows removed; remaining school rows retained. |

**Output:** `data/processed/abs_cleaned.csv`

### Outlier interpretation

The IQR method flagged 1,202 `PERCTOT` values and 555 `PPERSABS10` values. These records were not deleted. In particular, among the 76 schools with `PERCTOT` above 30%, 70 are identified as special schools in the School Information dataset. The two highest values (68.1% and 56.4%) have URNs that are absent from the School Information file, so their identities cannot be confirmed using the available school register. These findings are recorded as data-quality context rather than grounds for removing the observations.

## 3. Summary

| Dataset | Original Rows | Final Rows | Main changes |
|---|---:|---:|---|
| School Information | 25,547 | 25,547 | True blanks preserved; literal `None` labels standardized; date parsing; numeric age fields; genuine closure flag; lowercase columns; integer URN. |
| Absence Data | 21,321 | 21,318 | Three national aggregate rows removed; integer URN; percentage columns converted and range-checked; outliers retained with context. |

Both cleaning functions accept `raw_path` and return a cleaned DataFrame, so they can be imported and called by `pipeline.py`. Both read CSV files with `keep_default_na=False`, then replace only empty strings with `pd.NA`, preserving literal `None` labels. `URN` is converted to `int` in both datasets to keep merge dtypes compatible. The ABS function asserts URN uniqueness and checks that both percentage columns stay within 0–100. Running either file directly writes its output under `data/processed/`.

**Prepared by: Pelin**
