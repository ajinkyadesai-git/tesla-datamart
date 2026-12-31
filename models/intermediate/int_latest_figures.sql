-- Latest figure Tesla published for each quarter, measure and segment, plus the first-reported one.
-- Older years report Model S and Model X separately, so segment rows are summed per filing first.
with per_filing as (
    select
        quarter_label, fiscal_year, fiscal_quarter, measure, segment, sec_accession, filing_url, filed_date,
        source_document,
        sum(units)                as units,
        bool_or(is_approximate)   as is_approximate
    from {{ ref('int_figures_segment_mapped') }}
    group by all
),
ranked as (
    select
        *,
        row_number() over (partition by quarter_label, measure, segment order by filed_date desc, is_approximate asc) as rn_latest,
        row_number() over (partition by quarter_label, measure, segment order by filed_date asc) as rn_first
    from per_filing
)
select
    l.quarter_label, l.fiscal_year, l.fiscal_quarter, l.measure, l.segment,
    l.units                 as units_latest,
    l.is_approximate        as latest_is_approximate,
    l.filed_date            as latest_filed_date,
    l.source_document       as latest_source,
    l.filing_url            as latest_filing_url,
    f.units                 as units_first_reported,
    f.is_approximate        as first_is_approximate,
    f.filed_date            as first_filed_date
from ranked l
join ranked f
  on  f.quarter_label = l.quarter_label and f.measure = l.measure and f.segment = l.segment and f.rn_first = 1
where l.rn_latest = 1
