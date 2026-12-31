-- Business meaning of the segment field.
-- Tesla changed its reporting schema twice: "Model S" / "Model X" -> "Model S/X" (2018),
-- and "Model S/X" -> "Other Models" (Q4 2023, when Cybertruck joined). This mapping keeps
-- one continuous segment so trends don't break when the source schema changes.
select
    *,
    case
        when reported_model_group = 'Total' then 'Total'
        when reported_model_group in ('Model 3', 'Model 3/Y') then 'Model 3/Y'
        when reported_model_group in ('Model S', 'Model X', 'Model S/X', 'Other Models') then 'Other Models'
        else 'UNMAPPED'
    end as segment
from {{ ref('stg_reported_figures') }}
