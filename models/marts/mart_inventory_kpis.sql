-- Inventory-style KPIs for the company total.
-- implied_inventory_change = produced - delivered (vehicles built but not delivered this quarter).
-- days_of_supply_proxy = cumulative implied build / average daily deliveries this quarter.
-- These are proxies from public data (Tesla does not publish unit inventory by quarter);
-- they show the method a Material Planning DataMart uses with real system data.
with base as (
    select *
    from {{ ref('fct_quarterly_supply') }}
    where segment = 'Total' and fiscal_year >= 2020
      and units_produced is not null and units_delivered is not null
),
calc as (
    select
        *,
        units_produced - units_delivered                                              as implied_inventory_change,
        sum(units_produced - units_delivered) over (order by fiscal_year, fiscal_quarter
            rows between unbounded preceding and current row)                         as cumulative_implied_build,
        round(units_delivered * 1.0 / 91.25, 1)                                       as avg_daily_deliveries,
        lag(units_delivered, 1) over (order by fiscal_year, fiscal_quarter)           as delivered_prev_q,
        lag(units_delivered, 4) over (order by fiscal_year, fiscal_quarter)           as delivered_prev_y
    from base
)
select
    quarter_label, fiscal_year, fiscal_quarter,
    units_produced, units_delivered,
    implied_inventory_change,
    round(100.0 * implied_inventory_change / units_produced, 1)          as pct_of_production_not_delivered,
    cumulative_implied_build,
    round(cumulative_implied_build / avg_daily_deliveries, 1)            as days_of_supply_proxy,
    round(100.0 * (units_delivered - delivered_prev_q) / delivered_prev_q, 1) as deliveries_qoq_pct,
    round(100.0 * (units_delivered - delivered_prev_y) / delivered_prev_y, 1) as deliveries_yoy_pct,
    has_approximate_figure,
    latest_filed_date
from calc
order by fiscal_year, fiscal_quarter
