-- Lineage / audit: every figure where the first-reported number differs from the latest one
-- (e.g., rounded press-release numbers later replaced by exact figures in the quarterly deck).
select
    quarter_label, measure, segment,
    units_first_reported, first_filed_date, first_is_approximate,
    units_latest, latest_filed_date, latest_source, latest_filing_url,
    units_latest - units_first_reported                                   as restatement_delta,
    round(100.0 * (units_latest - units_first_reported) / units_first_reported, 3) as restatement_pct
from {{ ref('int_latest_figures') }}
where units_latest <> units_first_reported
order by quarter_label, measure, segment
