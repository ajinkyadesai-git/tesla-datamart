-- Data-quality exceptions: quarters where segments don't add up to the total, with the reason.
-- Typical cause: Tesla published rounded segment deliveries (nearest 10 or 50) and later restated
-- only the exact Total, so the segment split can never reconcile to the unit.
with seg as (
    select quarter_label, sum(units_produced) as sum_produced, sum(units_delivered) as sum_delivered,
           bool_or(has_approximate_figure) as any_segment_approx, count(*) as n
    from {{ ref('fct_quarterly_supply') }}
    where segment <> 'Total'
    group by quarter_label
)
select
    t.quarter_label,
    t.units_produced, seg.sum_produced, t.units_produced - seg.sum_produced   as production_gap,
    t.units_delivered, seg.sum_delivered, t.units_delivered - seg.sum_delivered as delivery_gap,
    case when seg.any_segment_approx then 'Segment figures only published rounded; Total later restated exactly'
         else 'UNEXPLAINED: investigate source' end                            as explanation
from {{ ref('fct_quarterly_supply') }} t
join seg using (quarter_label)
where t.segment = 'Total' and t.fiscal_year >= 2020 and seg.n = 2
  and (t.units_produced <> seg.sum_produced or t.units_delivered <> seg.sum_delivered)
order by t.quarter_label
