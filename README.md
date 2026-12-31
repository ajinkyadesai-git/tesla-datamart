# Tesla Supply DataMart (public data)

**Live dashboard:** https://tesla-datamart.streamlit.app/ (free hosting; if it's asleep, click wake up and give it about 30 seconds)

A small, production-style **business DataMart** built on Tesla's public production and delivery figures.
It does three things a Material Planning DataMart has to do well:

1. **Keep numbers matching the source after schema and system changes.**
   Tesla changed how it reports segments twice ("Model S" / "Model X" → "Model S/X" → "Other Models" in Q4 2023,
   when Cybertruck joined). The DataMart maps every version to one continuous segment, and a test fails the build
   if a new, unmapped segment name ever appears.
2. **Reconcile to source every run.** All **94 of 94** quarterly totals in the mart match the latest figure Tesla published.
   A reconciliation gate (`scripts/check_reconciliation.py`) exits non-zero on any mismatch.
3. **Trace any number back to its filing.** 887 published figures (2015 to 2026Q3) are kept with their SEC accession,
   filing date and the exact sentence they came from. **55 figures were restated** (rounded press-release numbers
   later replaced by exact ones); the audit mart lists each one.

It also found a real data-quality issue: in 5 quarters (2020Q4 to 2021Q4) the segment deliveries don't add up to the
total, by 50 to 97 vehicles. Tesla published those segment figures rounded and later restated only the exact total.
Instead of hiding it, the DataMart reports it as an explained exception.

## KPIs (company total, 2020Q1 to 2026Q3)

| Quarter | Produced | Delivered | Built but not delivered | Days of supply (proxy) |
|---|---|---|---|---|
| 2026Q1 | 408,386 | 358,023 | 50,363 | 38.4 |
| 2026Q2 | 451,758 | 480,126 | -28,368 | 23.2 |
| 2026Q3 | 464,391 | 486,532 | -22,141 | 18.8 |

Inventory metrics are **proxies**: Tesla does not publish quarterly unit inventory, so "built but not delivered" is
production minus deliveries, and days of supply is the cumulative build since 2020 divided by average daily deliveries.
The point is the method, which carries over to real planning-system data.

## Architecture

```
seeds/raw_tesla_reported_figures.csv   every published figure + filing lineage (887 rows)
  └─ staging/stg_reported_figures       types and names only
      └─ intermediate/int_figures_segment_mapped   business meaning of segments (schema-change mapping)
          └─ intermediate/int_latest_figures       latest vs first-reported figure per quarter/measure/segment
              ├─ marts/fct_quarterly_supply         quarter x segment, produced and delivered
              ├─ marts/mart_inventory_kpis          inventory-style KPIs
              ├─ marts/mart_restatement_audit       lineage: every restated figure
              ├─ marts/rpt_reconciliation           mart totals vs raw source (must all MATCH)
              └─ marts/rpt_segment_total_gaps       explained data-quality exceptions
dashboard/app.py                        Streamlit KPI and data-quality dashboard
dags/tesla_datamart_dag.py              Airflow: refresh source -> dbt build -> reconciliation gate
```

**23 dbt tests** run on every build: uniqueness of quarter x segment, accepted segment values, no missing quarters,
segments sum to total (where figures are exact), reconciliation status, unmapped-segment guard.
The source loader also refuses to load if the source file's columns change.

## Run it

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python3 run.py build       # dbt seed + models + 23 tests (DuckDB, no cloud needed)
python3 run.py check       # reconciliation gate
python3 run.py dashboard   # opens the Streamlit dashboard
python3 run.py refresh     # pull the latest published figures, then build again
```

## Source

Tesla, Inc. production and delivery releases, quarterly update decks and 10-Q/10-K filings on SEC EDGAR,
compiled by datahub.io (`core/tesla-deliveries`, public-domain factual counts). Independent project, not affiliated with Tesla.
