-- Schema-change guard: a new segment name in the source (like 'Other Models' in Q4 2023) must be mapped, not dropped.
select distinct reported_model_group
from {{ ref('int_figures_segment_mapped') }}
where segment = 'UNMAPPED'
