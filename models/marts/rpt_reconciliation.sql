-- Reconciliation to source: the mart's company totals must equal the latest Total figure in the raw feed.
with mart as (
    select quarter_label, 'production' as measure, units_produced as mart_units from {{ ref('fct_quarterly_supply') }} where segment = 'Total'
    union all
    select quarter_label, 'deliveries', units_delivered from {{ ref('fct_quarterly_supply') }} where segment = 'Total'
),
src as (
    select quarter, lower(measure) as measure, value as source_units,
           row_number() over (partition by quarter, lower(measure) order by filed desc, approximate asc) as rn
    from {{ ref('raw_tesla_reported_figures') }}
    where model_group = 'Total'
)
select
    m.quarter_label, m.measure, m.mart_units, s.source_units,
    coalesce(m.mart_units, 0) - coalesce(s.source_units, 0) as diff,
    case when coalesce(m.mart_units, -1) = coalesce(s.source_units, -1) then 'MATCH' else 'MISMATCH' end as status
from mart m
left join src s on s.quarter = m.quarter_label and s.measure = m.measure and s.rn = 1
where m.mart_units is not null
