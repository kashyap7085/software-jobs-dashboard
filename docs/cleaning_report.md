# Cleaning Report

- Batches: 1
- Raw rows across all batches: 60,600
- Exact duplicates removed: 600
- Same job_id, newer batch kept: 0
- Clean rows: 60,000

## Batches

| Batch | File | Raw rows | Rows in clean output |
|---|---|---|---|
| B002 | 2026-12-14_synthetic.csv | 60,600 | 60,000 |

A row can carry several flags, so flag counts can add up to more than the row count.

| Flag | Rows |
|---|---|
| city_normalized | 33,138 |
| company_missing | 1,761 |
| date_reformatted | 17,973 |
| decimal_corrected | 314 |
| hourly_converted | 1,169 |
| min_max_swapped | 222 |
| salary_incomplete | 2,882 |
| skills_missing | 1,168 |
| skills_reformatted | 44,016 |
| source_normalized | 23,984 |
| state_unmapped | 164 |
| title_normalized | 2,780 |
| work_setup_normalized | 922 |
| work_setup_unknown | 276 |
