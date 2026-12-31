-- Fact table: one row per quarter and segment with production and deliveries side by side.
select
    quarter_label,
    fiscal_year,
    fiscal_quarter,
    segment,
    max(case when measure = 'production' then units_latest end)  as units_produced,
    max(case when measure = 'deliveries' then units_latest end)  as units_delivered,
    bool_or(latest_is_approximate)                               as has_approximate_figure,
    max(latest_filed_date)                                       as latest_filed_date
from {{ ref('int_latest_figures') }}
group by all
