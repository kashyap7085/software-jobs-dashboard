-- The dataset covers 2021 to 2026. A posting dated outside that range points to a parsing error.
select job_id, year
from {{ ref('stg_jobs') }}
where year is not null and year not between 2021 and 2026