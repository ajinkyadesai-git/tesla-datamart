-- One row per published figure. Standardises types and names; no business logic here.
select
    quarter                                   as quarter_label,
    cast(substr(quarter, 1, 4) as integer)    as fiscal_year,
    cast(substr(quarter, 6, 1) as integer)    as fiscal_quarter,
    lower(measure)                            as measure,
    model_group                               as reported_model_group,
    value                                     as units,
    approximate                               as is_approximate,
    source                                    as source_document,
    accession                                 as sec_accession,
    filing_url,
    filed                                     as filed_date
from {{ ref('raw_tesla_reported_figures') }}
where value is not null
