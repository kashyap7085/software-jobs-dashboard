-- A skill's share of postings is a percentage, so it must stay between 0 and 100.
select year, skill, share_of_postings_pct
from {{ ref('mart_skill_trends') }}
where share_of_postings_pct < 0 or share_of_postings_pct > 100