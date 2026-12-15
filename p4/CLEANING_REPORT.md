# Cleaning Report — StudyCompass (COE203, Project 4)

**Team:** Pelin Aslantaş · Buse Kurt · Cevahir Esma Morina · Efe Şahin · Mehmet Emin Soyal

**Data:** England Department for Education school performance tables, 2023/24 — 5 CSV files, one row per school,
joined on the school ID `urn`. Code: `p4/`. Raw files: `data/`. Output: `data/processed/`.

**Pipeline:** messy CSV → step-by-step cleaning functions → merge on `urn` → SQLite (`schools.db`) → Flask dashboard.

```bash
python p4/pipeline.py             # clean -> merge -> SQLite -> report
python p4/dashboard/app.py        # web dashboard
python p4/pipeline_page.py        # bonus: pipeline web interface
python p4/parquet_write.py        # bonus: Parquet (then parquet_read.py)
```

## Overview

| File | Cleaned by | Rows in | Rows out | Problems fixed |
|---|---|---:|---:|---:|
| `england_school_information.csv` | Pelin | 25,547 | 25,547 | 10 |
| `england_abs.csv` | Pelin | 21,321 | 21,318 | 7 |
| `england_census.csv` | Buse | 24,447 | 24,444 | 6 |
| `england_ks4.csv` (rows) | Esma | 5,864 | 5,709 | 5 |
| `england_ks4.csv` (values) | Efe | 5,709 | 5,709 | 9 |
| `england_ks4-pupdest.csv` | Buse | 4,134 | 3,983 | 8 |
| Merge + SQLite | Mehmet | 5 tables | 25,547 schools × 131 columns | 6 decisions |

## Rules shared by every cleaning function

| Rule | Why |
|---|---|
| Each file has one function `clean_<name>(raw_path)` that returns a DataFrame (`clean_ks4_values` takes the DataFrame of `clean_ks4_rows`) | `pipeline.py` imports and runs them in order |
| `urn` is an integer; column names are lower-case | The five tables must join on the same key and type |
| Official codes (`NA`, `NP`, `SUPP`, `NE`, …) become **NaN, never 0** | 0 is a real value ("no pupils", "everyone failed"); a code means "unknown" or "hidden" |
| Percentages become floats from 0 to 100 | Text like `"53.10%"` cannot be sorted, averaged or plotted |
| Local-authority and national total rows are removed | Otherwise every sum and average counts some pupils twice |
| Library functions only (`read_csv`, `isin`, `mask`, `to_numeric`, `merge`), no loops over rows | Required by the brief; also much faster |
| Every function ends with `assert` checks | A wrong assumption stops the pipeline instead of passing silently |

## 1. School information — Pelin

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

## 2. Absence — Pelin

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

## 3. Census (pupil numbers) — Buse

| # | Problem | Rows | Decision |
|---|---|---:|---|
| 1 | National total rows (URN = "NAT") mixed with schools | 3 | Removed; otherwise every total would double |
| 2 | Header `PNUMUNCLF` does not match metadata `PNUMUNCFL`; mixed casing | 1 column | Lower-cased names, fixed the typo |
| 3 | "NA" in 2,847 schools; 2,421 are independent schools, which are not asked for EAL/FSM data | 2,847 | Kept as NaN, **not 0**: 0 would mean "no disadvantaged pupils" |
| 4 | Percentages stored as text ("45.9%") | 8 columns | Stripped "%", converted to float |
| 5 | Schools with 0 pupils show 0% girls + 0% boys | 62 | Percentages set to NaN (0/0 is undefined); pupil count 0 kept |
| 6 | Consistency checks | 24,444 | girls + boys = total, language groups = total, 0–100%, URN unique: all pass |

## 4. KS4 results: rows — Esma

**File:** `england_ks4.csv` (5,864 rows × 429 columns) · **Function:** `clean_ks4_rows(raw_path)` in `p4/clean_ks4_rows.py`

| # | Problem | Rows | Decision |
|---|---|---:|---|
| 1 | Rows have different numbers of fields (429: 3,809 · 428: 1,935 · 26: 61 · 25: 2 · 24: 57) | 2,055 | Read with `pd.read_csv(dtype=str, keep_default_na=False)`; missing trailing fields become empty values, no data is invented |
| 2 | Local-authority and national total rows (RECTYPE 4, 5, 7) mixed with schools; their URN is empty | 155 | Removed; only RECTYPE 1 (mainstream) and 2 (special) school rows are kept |
| 3 | Schools with no KS4 results at all (mostly new schools; the 24–26-field rows) | 119 | Kept and flagged with a new column `no_results = True`; missing results are **not** turned into 0 scores |
| 4 | Upper-case and padded column names | 429 columns | Lower-cased and stripped, same as the other tables |
| 5 | `urn` stored as text | all rows | Converted to `int` so the merge with the other tables works; checked unique and non-empty |

| Metric | Before | After |
|---|---:|---:|
| Rows | 5,864 | 5,709 |
| Columns | 429 | 430 (`no_results` added) |
| Total (non-school) rows | 155 | 0 |
| Empty / duplicate URNs | 155 / – | 0 / 0 |
| Schools flagged `no_results` | – | 119 |

**Checks (assert):** only RECTYPE 1/2 remain, URNs unique and not empty, column names lower-case, 119 schools flagged.
Special codes (`NP`, `SUPP` …) and `%` text are left for the next step, `clean_ks4_values`.

## 5. KS4 results: values — Efe

**File:** `england_ks4.csv` · **Function:** `clean_ks4_values(df)` in `p4/clean_ks4_values.py`
**Input:** the output of `clean_ks4_rows` (5,709 schools × 430 columns) · **Output:** same shape, one DataFrame

### Problems and fixes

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

### Nuance: why none of the codes becomes 0

Each code says **why** a value is missing, and none of them means "zero":
`NE` means no pupils were entered, `SUPP` means the number is hidden, `NP` means it is not published.
Writing 0 would turn "we do not know" into "every pupil failed" and would pull school averages down.
The meanings come from the official dictionary (`metadata/abbreviations.xlsx`).

### Checks (assert)

- Shape unchanged (5,709 × 430); `urn` identical before and after.
- No official code is left as text in any measure column.

### Method

Vectorized pandas only (`isin`, `mask`, `str.rstrip`, `pd.to_numeric` via `apply` on columns); no loop over rows or columns.
Tested with pandas 2.2 and 3.0, alone and inside `pipeline.py` (the values reach SQLite as numbers).

## 6. Pupil destinations — Buse

| # | Problem | Rows | Decision |
|---|---|---:|---|
| 1 | Local-authority (LA) and national (NAT) total rows; they hold an undocumented code "SN" | 151 rows, 27 SN | Removed; SN disappears with them |
| 2 | SUPP (suppressed) | 56,621 cells | NaN, never 0 or a guess. Rule found in the data: all 91 schools with cohort ≤ 5 are suppressed (privacy), proven with assert |
| 3 | SP = "between 0% and 0.5%" | 831 cells | 0.25 (midpoint): NaN would hide a known value, 0 would say "nobody"; max error 0.25 points |
| 4 | NA in previous-year columns (school did not exist yet) | 184 rows | NaN, not 0 |
| 5 | Percentages as text ("84%", no decimals; ks4 uses "53.10%") | 36 columns | Converted to float |
| 6 | ICLOSE = 2, but metadata only defines 0 (open) / 1 (closed) | 13 | is_closed = unknown (NA); meaning not invented |
| 7 | Double spaces in school names | 6 | Collapsed to one space |
| 8 | Consistency checks | 3,983 | destinations ≤ cohort, disadvantaged + other = cohort, % recalculated from counts (±0.5), 0–100%: all pass |

## 7. Merge and SQLite — Mehmet

### Pipeline steps (2023/24 data)

| Step | Rows in | Rows out | Note |
|---|---:|---:|---|
| clean school_info | 25,547 | 25,547 | base table: every school once, open and closed |
| clean census | 24,447 | 24,444 | 3 NAT rows removed |
| clean abs | 21,321 | 21,318 | 3 NAT rows removed |
| clean ks4 | 5,864 | 5,709 | LA/NAT rows removed; 119 schools without results |
| clean pupdest | 4,134 | 3,983 | LA/NAT rows removed |
| clean ks4 values | 5,709 | 5,709 | Efe's `clean_ks4_values()`: 789,623 codes → NaN, 362,958 percentages → numbers |
| merge on urn | 25,547 | 25,547 | 131 columns |
| save to SQLite | 25,547 | 25,547 | 6 tables in `data/processed/schools.db` |


### How the tables are joined

| # | Decision | Why |
|---|---|---|
| 1 | `school_information` is the base, every other table is joined with `how="left"` | It is the only table that lists every school once; a left join keeps all 25,547 schools and never drops a school because one table has no row for it |
| 2 | `validate="one_to_one"` | A repeated URN on either side would copy rows; pandas raises `MergeError` instead |
| 3 | `indicator` → `in_census`, `in_abs`, `in_ks4`, `in_pupdest` (True/False) | Shows for every school which tables had data, so "no data" is never confused with "value is 0" |
| 4 | Identity columns (`la`, `estab`, `schname`, `town`, …) kept only from the base | They describe the same school; without this pandas adds `schname_x` / `schname_y` |
| 5 | KS4: only `tpup`, `att8scr`, `p8mea`, `ptl2basics_94`, `ptfsm6cla1a` and `no_results` join the merged table | KS4 has 430 columns; the full cleaned table is still saved in SQLite as `ks4` |
| 6 | `no_results` keeps three states | True = KS4 school without results (119), False = KS4 school with results (5,590), empty = not a KS4 school |


### Coverage: rows of each table found in school_information

| Table | Matched | Rows | Not in school_information | Reason |
|---|---:|---:|---:|---|
| census | 23,728 | 24,444 | 716 | 381 state-funded nurseries + 333 alternative provision (AP) schools: `school_information` does not list these school types at all; 2 special schools |
| abs | 21,316 | 21,318 | 2 | two special schools (ESTAB 7xxx) not in `school_information` |
| ks4 | 5,709 | 5,709 | 0 | |
| pupdest | 3,983 | 3,983 | 0 | every pupdest school is also a ks4 school (checked) |

The 718 unmatched rows are a difference in scope between the files, not an error. They stay in their own SQLite tables (`census`, `abs`) and are only left out of the merged `schools` table.


### Checks (`assert`)
* Every table: `urn` is a unique integer of the same type as the base.
* Merge: no rows added or lost after each join; `matched + not_in_base == rows` for every table.
* Merge: no column name appears in two tables.
* `no_results` is set for every KS4 school and empty for all others.
* Every pupdest school is a KS4 school.
* SQLite: row count of every table equals pandas; a `UNIQUE INDEX` on `urn` makes the database refuse a repeated school.
* SQLite: `INNER JOIN` counts in SQL equal the `in_<table>` counts of the pandas merge.


### Output
* `data/processed/schools.db`: `school_info`, `census`, `abs`, `ks4`, `pupdest` (cleaned) and `schools` (merged).
* `data/processed/schools.csv`: the merged table.
* `data/processed/pipeline_report.json`: the numbers above, shown by the pipeline page.

## 8. Bonuses

### Pipeline web interface — Mehmet

`python p4/pipeline_page.py` → `http://127.0.0.1:5001/pipeline`

| Page | What it does |
|---|---|
| **Overview** | The pipeline as a flow (raw CSV → cleaned → merge → SQLite; every box opens its table) and the merge coverage of every table |
| **Run** | Runs `pipeline.run()` in the background; every step turns green as it finishes |
| **Tables** | The six SQLite tables: 25 rows per page, click a header to sort, search by name, town or URN |
| **Schools** | Search the merged table; a school profile groups its columns by source table and shows which tables have no row for it |
| **Checks** | Every `assert` check and the note of every step |

The database is opened read-only. Values go into SQL as `?` parameters; table and column names are only accepted from the known list (anything else: 404).

### Parquet — Buse

`england_ks4.csv` is the largest file (5,864 rows × 429 columns). `parquet_write.py` cleans it with the
same two functions the pipeline uses (`clean_ks4_rows` → `clean_ks4_values`) and saves it once as Parquet.
`parquet_read.py` is a separate script that reads only the columns and rows the dashboard needs.

| | CSV (raw) | Parquet (clean) |
|---|---|---|
| File size | 11.5 MB | 3.3 MB (29%) |
| Data read | all 429 columns × 5,864 rows | 7 columns × 4,656 rows (filter: `totpups >= 100`) |
| Read time (best of 3) | ~0.3 s | ~0.01 s (≈ 35–50× faster; varies by machine) |

Why it is faster: Parquet stores each column separately, so `columns=` skips the other 422 columns on disk,
and `filters=` drops rows while reading instead of after.
