-- Salary spread by experience level and year. Only postings with both bounds are counted.
select
    year,
    experience_level,
    count(*) as postings_with_range,
    round(avg(min_salary)) as avg_min_salary,
    round(avg(max_salary)) as avg_max_salary,
    round(avg(mid_salary)) as avg_mid_salary
from {{ ref('stg_jobs') }}
where year is not null
  and min_salary is not null
  and max_salary is not null
group by year, experience_level
order by year, experience_level