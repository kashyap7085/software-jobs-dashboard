# Software Job Market Trends, 2021-2026



An end-to-end pipeline for software job postings: batch ingestion, validation, flagged cleaning, and documented data quality. The SQL and Power BI layers come in later phases.



Data notice: the dataset is synthetic. Every row is generated. The salary anchors come from BLS May 2025 software developer wage percentiles (10th: $82,460; median: $135,980; 90th: $214,670). Trends in the data are assumptions, not findings about the real job market.



## Status



- Phase A (complete): ingestion, validation, cleaning, 56 tests, documentation.

- Phase B (complete, tag phase-b-complete): PostgreSQL in Docker with separate loader and read-only roles, a dbt project with 2 staging views and 4 mart tables, and 20 data tests plus source freshness. Verified by a full rebuild from zero.

- Phase C (planned): CI, security scanning, pre-commit hooks.

- Phase D (planned): Power BI dashboard with row-level security.



## Pipeline



data/raw/*.csv -> batch registry -> exact-duplicate removal -> row cleaning -> schema checks -> data/clean/jobs_clean.csv and docs/cleaning_report.md



- Each CSV in data/raw/ is one immutable batch, registered once with a SHA-256 hash in docs/batch_manifest.csv.

- Changing or deleting an active batch stops the pipeline. Retired batches stay in the manifest as records.

- Every cleaning change is recorded in quality_flags. Nothing is changed silently.

- Dates are parsed by explicit format. A batch whose numeric dates contradict the day-first or month-first convention stops the run.



See docs/design_decisions.md for the reasoning and docs/data_dictionary.md for the output columns.



## Run it



python -m pip install -e ".[dev]"

python -m software_jobs.pipeline

python -m pytest -v

python -m ruff check src tests

python -m bandit -r src



Settings can be set with environment variables (prefix SJ_) or a local .env file. Copy .env.example to .env to start. Never commit .env.



## Adding new data



Option A: generate a deterministic synthetic batch:



python scripts/generate_synthetic_batch.py



Option B: add your own file. Create a CSV with the 13 raw columns, in the same order, and save it in data/raw/ with a date prefix, such as 2027-01-15_linkedin.csv.



Then run python -m software_jobs.pipeline and check the batch table in docs/cleaning_report.md. Do not edit an existing batch file. The pipeline will reject the change.



To retire a batch whose provenance you cannot establish:



python -m software_jobs.batches retire FILENAME.csv --reason "why"



## Project structure



- src/software_jobs/: pipeline code

- tests/: pytest suite

- scripts/: synthetic data generator

- data/raw/: immutable input batches (git-ignored)

- data/clean/: generated output (git-ignored)

- docs/: batch manifest, cleaning report, data dictionary, design decisions



## Checks



- 56 pytest tests covering parsing, cleaning rules, schema validation, batch integrity and retirement, and the end-to-end pipeline.

- ruff for lint, bandit for security issues in src/.


## Power BI dashboard

The report has four pages, built on the analytics marts in PostgreSQL. The report file itself (powerbi/software_jobs_dashboard.pbix) is kept out of Git, so the screenshots below show what it contains.

### Overview

![Overview](docs/dashboard/overview.png)

- Total postings, 2021 to 2026: 60,000
- Postings in 2026: 9,472, up 8.9% on 8,696 in 2025
- Remote share: 26.9% in 2021, falling to 12.6% in 2026

### Salary

![Salary](docs/dashboard/salary.png)

- Average salary midpoint by level: Entry 109,330; Mid 148,152; Senior 194,527; Lead/Manager 242,217
- Average salary midpoint rises each year, from 146,804 in 2021 to 179,614 in 2026

### Skills

![Skills](docs/dashboard/skills.png)

- In 2021, AWS appears in 41.0% of postings, SQL in 40.0%, and Python in 39.9%
- A year slicer shows how each skill's share changes

### Geography

![Geography](docs/dashboard/geography.png)

- Postings are spread almost evenly across the 12 real cities: 4,290 to 4,439 each
- Remote jobs are counted under their work setting, not as a city

### Data notes

- The dataset is synthetic. The salary anchors come from BLS May 2025 software developer wage data, but the trends are the generator's assumptions, not market findings.
- Skill shares near 40% reflect the generator's small skill lists.
