-- Reconciliation: total skill mentions in the mart must equal the dated skill pairs in staging.
with mart as (
    select sum(mentions) as total from {{ ref('mart_skill_trends') }}
),
staged as (
    select count(*) as total
    from {{ ref('stg_job_skills') }} s
    join {{ ref('stg_jobs') }} j on j.job_id = s.job_id
    where j.year is not null
)
select mart.total as mart_total, staged.total as staged_total
from mart, staged
where mart.total <> staged.total