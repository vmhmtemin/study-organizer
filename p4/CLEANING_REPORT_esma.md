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

The dataset contained inconsistent row lengths, aggregate
records and missing school identifiers in aggregate records.

## 3. Cleaning Methods

### Row Length Correction

I used the CSV module to inspect the length of each row.
Missing trailing fields in school records were completed
with empty strings without inventing data.

### Record Type Filtering

I kept RECTYPE 1 and 2 because they represent school-level
records. I removed 155 aggregate records (types 4, 5 and 7).

### URN Validation

I checked missing and duplicate school IDs.
URN values were converted to integer format to support
database integration and table merging.

### Column Selection

I implemented optional column selection while keeping URN
as a required column. All 429 columns are preserved by
default for the next value cleaning stage.

### Modular Function

I created the clean_ks4_rows() function so that the
cleaning process can be reused in the main pipeline.

## 4. Cleaning Results

| Metric | Before | After |
|---|---:|---:|
| Total rows | 5864 | 5709 |
| Columns | 429 | 429 |
| Inconsistent row lengths | 2055 | 0 |
| Aggregate records | 155 | 0 |
| Duplicate school URNs | - | 0 |
| Empty URNs | 155 | 0 |

## 5. Testing

I executed the Python script in VS Code and verified:

- All remaining rows have 429 fields.
- Only school-level records remain.
- All school URNs are unique.
- No empty school URNs remain.
- Optional column selection works correctly.
- The exported CSV can be read successfully.

## 6. Output Files

- Python script: p4/clean_ks4_rows.py
- Intermediate CSV: data/processed/ks4_rows_clean.csv

The original dataset was preserved. Value cleaning
will be performed in the next stage of the pipeline.

## 7. Conclusion

The structural cleaning process was completed successfully.
The dataset is ready for value cleaning and subsequent
integration with the other education datasets.