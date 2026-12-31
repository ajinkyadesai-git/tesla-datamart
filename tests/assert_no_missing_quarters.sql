-- No gaps: every quarter between the first and last loaded quarter (2020+) must be present.
with q as (select distinct fiscal_year * 4 + fiscal_quarter as idx from {{ ref('mart_inventory_kpis') }}),
bounds as (select min(idx) lo, max(idx) hi from q)
select g.idx
from bounds, range(bounds.lo, bounds.hi + 1) as g(idx)
where g.idx not in (select idx from q)
