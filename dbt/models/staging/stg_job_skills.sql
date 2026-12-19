select
    job_id,
    skill
from {{ source('raw', 'job_skills') }}