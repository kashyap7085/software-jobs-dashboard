-- Postings, remote share, and salary per year. One row per year.
select
    year,
    count(*) as postings,
    round(100.0 * count(*) filter (where work_setup = 'Remote') / count(*), 1) as remote_pct,
    round(avg(mid_salary)) as avg_mid_salary,
    round(avg(min_salary)) as avg_min_salary,
    round(avg(max_salary)) as avg_max_salary,
    count(mid_salary) as postings_with_salary
from {{ ref('stg_jobs') }}
where year is not null
group by year
order by year