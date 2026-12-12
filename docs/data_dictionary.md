# Data Dictionary: jobs_clean.csv

| Column | Type | Description |
|---|---|---|
| job_id | text | Unique job identifier from the source. Unique in the output. |
| posted_date | date (YYYY-MM-DD) | Posting date. Empty if the raw value could not be parsed. |
| year | integer | Year of posted_date. |
| quarter | text (Q1–Q4) | Calendar quarter of posted_date. |
| job_title | text | Standardized title (whitespace, casing, and known typos fixed). |
| company | text | Employer name. "Unknown" if missing. |
| city | text | Canonical city name. "Remote" for remote roles. |
| state | text | Two-letter state code, "US" for remote roles, or "Unknown". |
| work_setup | Remote, Hybrid, Onsite, or Unknown | Work arrangement. |
| experience_level | Entry, Mid, Senior, Lead/Manager, or Unknown | Seniority as recorded. |
| skills | text | Semicolon-separated, de-duplicated skill list. |
| min_salary | number (USD per year) | Lower bound. Blank when unknown. |
| max_salary | number (USD per year) | Upper bound. Blank when unknown. |
| salary_period | text | Always "Yearly" after cleaning. |
| source | text | Lowercase source name. |
| quality_flags | semicolon-separated text | Every change or issue found for this row. Blank when none. |
| source_batch | text | Batch ID (B001, B002, ...) the row was kept from. |

## Quality flags

| Flag | Meaning |
|---|---|
| company_missing | Company was blank; set to "Unknown". |
| title_missing | Title was blank; set to "Unknown". |
| title_normalized | Title changed by casing, whitespace, or typo fixes. |
| date_reformatted | Date was converted to YYYY-MM-DD from another format. |
| date_unparseable | Date could not be read; posted_date left blank. |
| city_normalized | City alias mapped to its canonical name. |
| city_unmapped | City not recognized; kept as entered. |
| state_normalized | State alias mapped to its two-letter code. |
| state_unmapped | State not recognized; set to "Unknown". |
| work_setup_normalized | Work-setup label mapped to a standard value. |
| work_setup_unknown | Work-setup label not recognized; set to "Unknown". |
| level_unknown | Experience level not recognized; set to "Unknown". |
| skills_missing | No skills recorded. |
| skills_reformatted | Skill delimiters or duplicates changed. |
| source_normalized | Source name lowercased or trimmed. |
| hourly_converted | Hourly rate multiplied by 2,080 to get an annual salary. |
| decimal_corrected | Salary divided by 10 to fix a likely decimal-shift typo. |
| salary_removed | Salary outside the plausible range ($20,000 to $1,000,000) and not correctable. |
| salary_incomplete | One or both salary values are missing. Missing values are not estimated. |
| min_max_swapped | Min and max were reversed and have been swapped back. |
