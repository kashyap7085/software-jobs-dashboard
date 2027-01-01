-- A job labeled city Remote must have work setup Remote, or Unknown when the source label conflicts.
-- Hybrid or Onsite with a Remote city is a real conflict that the cleaning rule should have removed.
select job_id, city, work_setup
from {{ ref('stg_jobs') }}
where city = 'Remote' and work_setup not in ('Remote', 'Unknown')
