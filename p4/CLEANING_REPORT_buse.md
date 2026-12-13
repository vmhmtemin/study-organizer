## england_census.csv (Buse)

| # | Problem | Rows | Decision |
|---|---|---:|---|
| 1 | National total rows (URN = "NAT") mixed with schools | 3 | Removed; otherwise every total would double |
| 2 | Header `PNUMUNCLF` does not match metadata `PNUMUNCFL`; mixed casing | 1 column | Lower-cased names, fixed the typo |
| 3 | "NA" in 2,847 schools; 2,421 are independent schools, which are not asked for EAL/FSM data | 2,847 | Kept as NaN, **not 0**: 0 would mean "no disadvantaged pupils" |
| 4 | Percentages stored as text ("45.9%") | 8 columns | Stripped "%", converted to float |
| 5 | Schools with 0 pupils show 0% girls + 0% boys | 62 | Percentages set to NaN (0/0 is undefined); pupil count 0 kept |
| 6 | Consistency checks | 24,444 | girls + boys = total, language groups = total, 0–100%, URN unique: all pass |

## england_ks4-pupdest.csv (Buse)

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

## Bonus: Parquet (Buse)

| | CSV | Parquet |
|---|---|---|
| File size | 11.5 MB | 3.3 MB (29%) |
| Data read | 429 columns × 5,864 rows | 7 columns × 4,656 rows (filter: ≥100 pupils) |
| Read time (best of 3) | 0.508 s | 0.012 s (42× faster) |
