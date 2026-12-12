# Cleaning Report

- Batches: 1
- Raw rows across all batches: 65,634
- Exact duplicates removed: 634
- Same job_id, newer batch kept: 0
- Clean rows: 65,000

## Batches

| Batch | File | Raw rows | Rows in clean output |
|---|---|---|---|
| B001 | 2026-12-10_original.csv | 65,634 | 65,000 |

A row can carry several flags, so flag counts can add up to more than the row count.

| Flag | Rows |
|---|---|
| city_normalized | 37,390 |
| company_missing | 1,922 |
| date_reformatted | 65,000 |
| decimal_corrected | 380 |
| hourly_converted | 1,002 |
| min_max_swapped | 215 |
| salary_incomplete | 3,795 |
| skills_missing | 1,260 |
| skills_reformatted | 47,778 |
| source_normalized | 25,843 |
| state_normalized | 228 |
| state_unmapped | 81 |
| title_normalized | 3,289 |
| work_setup_normalized | 1,792 |
| work_setup_unknown | 140 |
