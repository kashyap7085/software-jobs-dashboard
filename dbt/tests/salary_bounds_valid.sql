-- Salaries must sit inside the plausible range, min must not exceed max,
-- and the midpoint must fall between the two bounds.
select job_id, min_salary, max_salary, mid_salary
from {{ ref('stg_jobs') }}
where (min_salary is not null and (min_salary < 20000 or min_salary > 1000000))
   or (max_salary is not null and (max_salary < 20000 or max_salary > 1000000))
   or (min_salary is not null and max_salary is not null and min_salary > max_salary)
   or (mid_salary is not null and (mid_salary < min_salary or mid_salary > max_salary))