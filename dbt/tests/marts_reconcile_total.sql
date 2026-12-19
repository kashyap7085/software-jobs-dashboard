-- Reconciliation: the yearly totals must add up to every dated posting in staging.
-- Returns rows only when they disagree, so the test fails if any posting is dropped or duplicated.
with yearly as (
    select sum(postings) as total from {{ ref('mart_postings_by_year') }}
),
staged as (
    select count(*) as total from {{ ref('stg_jobs') }} where year is not null
)
select yearly.total as mart_total, staged.total as staging_total
from yearly, staged
where yearly.total <> staged.total