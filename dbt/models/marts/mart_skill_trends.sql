-- Skill mentions per year, and each skill's share of that year's postings.
select
    j.year,
    s.skill,
    count(*) as mentions,
    round(100.0 * count(*) / year_totals.postings, 2) as share_of_postings_pct
from {{ ref('stg_job_skills') }} s
join {{ ref('stg_jobs') }} j on j.job_id = s.job_id
join (
    select year, count(*) as postings
    from {{ ref('stg_jobs') }}
    where year is not null
    group by year
) year_totals on year_totals.year = j.year
where j.year is not null
group by j.year, s.skill, year_totals.postings