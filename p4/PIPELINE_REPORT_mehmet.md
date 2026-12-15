## Merge, SQLite and pipeline (Mehmet)

```bash
python p4/pipeline.py          # clean -> merge -> SQLite -> report
python p4/pipeline_page.py     # bonus: http://127.0.0.1:5001/pipeline
```

### Bonus: web interface (`pipeline_page.py`, `pipeline_ui.py`)
| Page | What it does |
|---|---|
| **Overview** `/pipeline` | Numbers, the pipeline as a flow (raw CSV → cleaned → merge → SQLite; every box opens its table), merge coverage with the reason for unmatched rows |
| **Run** `/pipeline/run` | **Run pipeline** starts `pipeline.run()` in the background; every step turns green as it finishes (`/pipeline/status`) |
| **Tables** `/pipeline/tables` | The six SQLite tables; one table: 25 rows per page, click a header to sort, search by name, town or URN |
| **Schools** `/pipeline/schools` | Search the merged table; a school profile groups its columns by source table and shows which tables have no row for it |
| **Checks** `/pipeline/checks` | Every `assert` check and the note of every step |

The pages open the database read-only (`mode=ro`). Values go into SQL as `?` parameters; table and column names cannot, so they are only accepted from the known list.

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
