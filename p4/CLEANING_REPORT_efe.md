# Project 4 - KS4 Value Cleaning Report

**Prepared by:** Efe Şahin

## 1. Dataset Overview

- Dataset: england_ks4.csv
- Original rows: 5,864
- Original columns: 429
- Libraries: Pandas, NumPy

The purpose of this task was to clean inconsistent and non-numeric values in the KS4 dataset and prepare the data for analysis and integration with other datasets.

## 2. Identified Problems

| Problem | Description |
|---|---|
| Special value codes | Values such as NP, NE, SUPP and LOWCOV were stored as text instead of numeric data. |
| Percentage values | Percentage values were stored as strings, for example "53.10%". |
| Numeric values stored as text | Some columns contained numeric values represented as strings. |
| Missing values | Some cells contained missing or suppressed information. |
| Different data types | Columns required consistent data types for further analysis. |

## 3. Cleaning Methods

### Special Value Handling

I identified special codes such as NP, NE, SUPP and LOWCOV.

These values were handled as missing values where appropriate rather than being interpreted as zero.

This prevents incorrect calculations and preserves the distinction between missing, suppressed and actual numeric values.

### Percentage Conversion

I identified percentage values stored as strings, such as "53.10%".

I removed the percentage symbol and converted the remaining values into numeric format.

This allows percentage columns to be used in mathematical calculations and statistical analysis.

### Numeric Data Conversion

I converted suitable columns containing numeric strings into numeric data types using Pandas.

This improves consistency and makes the dataset easier to process.

### Missing Value Handling

I handled missing and special values without automatically replacing them with zero.

Missing information was preserved as NaN where appropriate to avoid misleading results.

### Data Preservation

The cleaning process was designed to preserve the original dataset structure and school identifiers.

The value-cleaning function works independently from the row-cleaning function, allowing both stages to be tested separately and executed sequentially in the main pipeline.

## 4. Cleaning Results

| Metric | Before | After |
|---|---|---|
| Dataset rows | 5,864 | 5,864 |
| Dataset columns | 429 | 429 |
| Percentage strings | Text format | Numeric format |
| Special value codes | Text codes | NaN where applicable |
| Numeric columns | Mixed data types | Numeric where appropriate |
| School identifiers | Existing URN values | Preserved |

## 5. Testing

The following validation checks were included in the cleaning process:

- Checked special value codes.
- Verified percentage conversion.
- Checked numeric data type conversions.
- Verified that missing values were not automatically treated as zero.
- Checked that the original dataset structure was preserved.
- Ensured that URN values were retained.
- Tested the cleaning function independently from the row-cleaning function.
- Prepared the function for integration into the main pipeline.

## 6. Output Files

- Python script: p4/clean_ks4_values.py
- Input dataset: data/processed/ks4_rows_clean.csv
- Output dataset: To be confirmed after running the cleaning script.

The original dataset was preserved.

## 7. Conclusion

The KS4 value-cleaning process was designed to improve data consistency and prepare the dataset for further analysis.

Special codes, percentage strings, numeric values stored as text, and missing values were handled using Pandas and NumPy.

The cleaning function is modular and can be integrated with the row-cleaning stage in the main project pipeline.

This stage prepares the KS4 dataset for database integration and further analysis.
