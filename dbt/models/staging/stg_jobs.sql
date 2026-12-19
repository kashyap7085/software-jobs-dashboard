select
    job_id,
    posted_date,
    year,
    quarter,
    job_title,
    company,
    city,
    state,
    work_setup,
    experience_level,
    skills,
    min_salary,
    max_salary,
    case
        when min_salary is not null and max_salary is not null
            then (min_salary + max_salary) / 2
    end as mid_salary,
    salary_period,
    source,
    quality_flags,
    source_batch
from {{ source('raw', 'jobs') }}