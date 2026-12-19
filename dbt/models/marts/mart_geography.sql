-- Postings by city and work setup. Remote roles are grouped under their own city label.
select
    city,
    state,
    work_setup,
    count(*) as postings,
    round(avg(mid_salary)) as avg_mid_salary
from {{ ref('stg_jobs') }}
group by city, state, work_setup
order by postings desc