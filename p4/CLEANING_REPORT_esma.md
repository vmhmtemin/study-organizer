# Project 4 - KS4 Row Cleaning Report

**Prepared by:** Cevahir Esma Morina

## 1. Dataset Overview

- Dataset: england_ks4.csv
- Original rows: 5,864
- Original columns: 429
- Library: Pandas

## 2. Identified Problems

| Fields per row | Row count |
|---|---:|
| 429 | 3809 |
| 428 | 1935 |
| 26 | 61 |
| 25 | 2 |
| 24 | 57 |

The dataset contained inconsistent row lengths,
aggregate records, missing identifiers in aggregate
records, and schools without reported KS4 results.

Among the 120 records containing 24–26 fields,
119 were actual school records and one was an
aggregate record.

## 3. Cleaning Methods

### Row Length Correction

I used the Pandas read_csv() function to handle
inconsistent row lengths automatically.

Missing trailing fields were represented as empty
values without inventing data.

The cleaning process uses library functions and
vectorized operations instead of explicit loops.

### Record Type Filtering

I retained record types 1 and 2 because they
represent school-level records.

I removed 155 aggregate records (types 4, 5 and 7).

### Missing KS4 Results

I identified 119 school records without reported
KS4 results.

These records were preserved because they represent
valid schools, including newly established schools.

I introduced a Boolean column called no_results:

- True: No KS4 results are available.
- False: KS4-related data is present.

Missing results were not interpreted as zero scores.

### Column Name Standardization

I converted all column names to lowercase and
removed surrounding whitespace.

This ensures consistency with the other datasets
and supports pipeline integration.

### URN Validation

I checked missing and duplicate school identifiers.

The urn column was converted to integer format
to support database integration and table merging.

### Column Selection

I implemented optional column selection while
retaining urn and no_results as required columns.

All 429 original columns and the new no_results
column are preserved by default.

### Modular Function

I created the clean_ks4_rows() function so that
the cleaning process can be reused in the main
pipeline.

## 4. Cleaning Results

| Metric | Before | After |
|---|---:|---:|
| Total rows | 5864 | 5709 |
| Columns | 429 | 430 |
| Inconsistent row lengths | 2055 | 0 |
| Aggregate records | 155 | 0 |
| Duplicate school URNs | - | 0 |
| Empty URNs | 155 | 0 |
| Schools flagged with no_results | - | 119 |

## 5. Testing

The following validation checks were performed:

- All remaining records have a consistent structure.
- Only school-level records remain.
- All school URNs are unique.
- No empty school URNs remain.
- All column names are lowercase.
- 119 schools without results are correctly identified.
- The cleaning script exports the intermediate CSV.
- Verified optional column selection and automatic retention of no_results.
- Read the exported CSV again and verified its structure and Boolean values.

## 6. Output Files

- Python script: p4/clean_ks4_rows.py
- Intermediate CSV: data/processed/ks4_rows_clean.csv

The original dataset was preserved.

Special value codes and percentage formats are
left unchanged for the next value cleaning stage.

## 7. Conclusion

The structural cleaning process was completed
using Pandas library functions without explicit loops.

Valid school records were preserved without
confusing missing results with zero scores.

The dataset is ready for value cleaning and
subsequent integration with the other education
datasets.