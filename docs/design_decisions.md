# Design Decisions

## 1. Raw batches are immutable
Each raw file is registered once with its SHA-256 hash. Editing or deleting a registered file stops the pipeline. This makes every row traceable to a fixed source file and means a rerun always produces the same output from the same inputs.

## 2. New data goes in new files
Adding rows means adding a new CSV, not editing an old one. The pipeline reads all batches on each run, so the output is always rebuilt from the full set of sources.

## 3. Newest batch wins for the same job_id
When the same job appears in several batches with different content, the most recent batch is kept. Exact copies are removed, keeping the earliest batch. Both counts appear in the cleaning report.

## 4. Changes are flagged, not silent
Each cleaning rule that changes a value adds a flag to `quality_flags`. This includes normalizations such as casing and date formats, so a reviewer can see every change.

## 5. Missing salaries are not estimated
A missing salary stays blank and is flagged. Filling it with a guessed or average value would invent data and bias salary analysis.

## 6. Salaries are checked against a plausible range
Values below $20,000 or above $1,000,000 are treated as errors. Hourly rates are converted, and 10x typos are corrected only when the corrected value is in range. Anything else is removed and flagged.

## 7. Configuration comes from the environment
Paths and log level come from environment variables or a local `.env` file. No paths or credentials are hardcoded, and `.env` is git-ignored.

## 8. Validation happens at two points
The raw schema is checked before cleaning, and the clean schema is checked after. The clean schema also enforces unique `job_id` values, so a broken rule fails the run rather than writing bad data.

## 9. Data is synthetic and labeled as such
The dataset is generated for practice. Its salary anchors come from BLS statistics, but its trends are assumptions. Any published analysis must say so.

## 10. Database and dbt come after the Python layer is trustworthy
The SQL and dbt layers are built on the cleaned, validated output. Starting with a database would mean building on data whose rules are still changing.

## 11. Date formats are parsed per pattern, never guessed
Each date pattern maps to one explicit format: dd-mm-yyyy is day-first and mm/dd/yyyy is month-first. Before a batch is cleaned, its numeric dates are checked for contradictions, and the run stops if the convention fails. Unreadable or invalid dates are left blank and flagged.

## 12. Batches can be retired, not deleted
A batch whose provenance cannot be established is marked retired in the manifest, with a reason. Its row and hash stay as a record, its file may be removed, and the pipeline skips it. Batch IDs are never reused.

## 13. Loading uses a non-superuser role, and tables are rebuilt each run
The loader connects as jobs_loader, which owns the tables and is not a superuser. The bootstrap account jobs_admin is a superuser by design of the official PostgreSQL image and is used only for maintenance, never by the application. Power BI connects as jobs_reader, which can only SELECT. Each load runs in one transaction: it truncates and reloads the tables from the validated clean file, and records the file hash in load_runs. Tables are created if missing, so a structural change needs a migration.

## 13. Loading uses a non-superuser role, and tables are rebuilt each run
The loader connects as jobs_loader, which owns the tables and is not a superuser. The bootstrap account jobs_admin is a superuser by design of the official PostgreSQL image and is used only for maintenance, never by the application. Power BI connects as jobs_reader, which can only SELECT. Each load runs in one transaction: it truncates and reloads the tables from the validated clean file, and records the file hash in load_runs. Tables are created if missing, so a structural change needs a migration.
