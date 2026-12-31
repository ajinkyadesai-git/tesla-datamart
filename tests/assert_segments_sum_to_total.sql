-- Model 3/Y + Other Models must equal Total for every quarter (2020+) where all figures are exact.
-- Quarters where Tesla only ever published rounded segment figures are explained in
-- rpt_segment_total_gaps instead of failing the build.
select t.quarter_label, t.units_produced, s.sum_produced, t.units_delivered, s.sum_delivered
from {{ ref('fct_quarterly_supply') }} t
join (
    select quarter_label, sum(units_produced) as sum_produced, sum(units_delivered) as sum_delivered,
           count(*) as n, bool_or(has_approximate_figure) as any_approx
    from {{ ref('fct_quarterly_supply') }}
    where segment <> 'Total'
    group by quarter_label
) s using (quarter_label)
where t.segment = 'Total' and t.fiscal_year >= 2020 and s.n = 2 and not s.any_approx
  and (t.units_produced <> s.sum_produced or t.units_delivered <> s.sum_delivered)
