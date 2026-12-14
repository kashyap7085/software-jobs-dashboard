\# Software Job Market Trends, 2021â€“2026



An end-to-end pipeline for software job postings: batch ingestion, validation, flagged cleaning, and documented data quality. The SQL and Power BI layers come in later phases.



Data notice: the dataset is synthetic. Every row is generated. The salary anchors come from BLS May 2025 software developer wage percentiles (10th: $82,460; median: $135,980; 90th: $214,670). Trends in the data are assumptions, not findings about the real job market.



\## Status



\- Phase A (complete): ingestion, validation, cleaning, tests, documentation.

\- Phase B (planned): PostgreSQL in Docker, dbt models and tests.

\- Phase C (planned): CI, security scanning, pre-commit hooks.

\- Phase D (planned): Power BI dashboard with row-level security.



\## Pipeline



data/raw/\*.csv â†’ batch registry â†’ exact-duplicate removal â†’ row cleaning â†’ schema checks â†’ data/clean/jobs\_clean.csv and docs/cleaning\_report.md



\- Each CSV in data/raw/ is one immutable batch, registered once with a SHA-256 hash in docs/batch\_manifest.csv.

\- Changing or deleting a registered batch stops the pipeline. New rows go in a new file.

\- Every cleaning change is recorded in quality\_flags. Nothing is changed silently.



See docs/design\_decisions.md for the reasoning and docs/data\_dictionary.md for the output columns.



\## Run it



\- python -m pip install -e ".\[dev]"

\- python -m software\_jobs.pipeline

\- python -m pytest -v

\- python -m ruff check src tests

\- python -m bandit -r src



Settings can be set with environment variables (prefix SJ\_) or a local .env file. Copy .env.example to .env to start. Never commit .env.



\## Adding new data



1\. Create a CSV with the 13 raw columns, in the same order, and save it in data/raw/ with a date prefix, such as 2027-01-15\_linkedin.csv.

2\. Run python -m software\_jobs.pipeline.

3\. Check the batch table in docs/cleaning\_report.md.



Do not edit an existing batch file. The pipeline will reject the change.



\## Project structure



\- src/software\_jobs/: pipeline code

\- tests/: pytest suite

\- data/raw/: immutable input batches (git-ignored)

\- data/clean/: generated output (git-ignored)

\- docs/: batch manifest, cleaning report, data dictionary, design decisions

