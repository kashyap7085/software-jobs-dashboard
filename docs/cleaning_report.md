# Cleaning Report

- Batches: 1
- Raw rows across all batches: 60,600
- Exact duplicates removed: 600
- Same job_id, newer batch kept: 0
- Clean rows: 60,000

## Batches

| Batch | File | Raw rows | Rows in clean output |
|---|---|---|---|
| B003 | 2026-12-31_synthetic.csv | 60,600 | 60,000 |

A row can carry several flags, so flag counts can add up to more than the row count.

| Flag | Rows |
|---|---|
| city_normalized | 33,305 |
| company_missing | 1,800 |
| date_reformatted | 18,042 |
| decimal_corrected | 290 |
| hourly_converted | 1,174 |
| min_max_swapped | 218 |
| salary_incomplete | 2,892 |
| skills_missing | 1,149 |
| skills_reformatted | 43,886 |
| source_normalized | 23,916 |
| state_unmapped | 152 |
| title_normalized | 2,827 |
| work_setup_conflict | 101 |
| work_setup_normalized | 837 |
| work_setup_unknown | 370 |
