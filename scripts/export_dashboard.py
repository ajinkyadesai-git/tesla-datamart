"""Write a static HTML version of the dashboard to dashboard/snapshot.html (opens in any browser)."""
from pathlib import Path

import duckdb
import plotly.graph_objects as go

root = Path(__file__).resolve().parents[1]
con = duckdb.connect(str(root / "tesla_datamart.duckdb"), read_only=True)
kpi = con.execute("select * from mart_inventory_kpis order by fiscal_year, fiscal_quarter").df()
recon = con.execute("select count(*) filter (where status='MATCH') m, count(*) n from rpt_reconciliation").fetchall()[0]
gaps = con.execute("select quarter_label, delivery_gap, explanation from rpt_segment_total_gaps").df()
rest = con.execute("select quarter_label, measure, segment, units_first_reported, units_latest, restatement_delta from mart_restatement_audit order by quarter_label desc limit 12").df()
last = kpi.iloc[-1]

f1 = go.Figure()
f1.add_bar(x=kpi.quarter_label, y=kpi.units_produced, name="Produced")
f1.add_bar(x=kpi.quarter_label, y=kpi.units_delivered, name="Delivered")
f1.update_layout(barmode="group", title="Production vs deliveries", height=380, template="plotly_white", legend=dict(orientation="h"))
f2 = go.Figure()
f2.add_bar(x=kpi.quarter_label, y=kpi.implied_inventory_change, name="Produced minus delivered")
f2.add_scatter(x=kpi.quarter_label, y=kpi.days_of_supply_proxy, name="Days of supply (proxy)", yaxis="y2", mode="lines+markers")
f2.update_layout(title="Implied inventory build and days of supply (proxy)", height=380, template="plotly_white",
                 legend=dict(orientation="h"), yaxis2=dict(overlaying="y", side="right", showgrid=False))

tile = lambda label, value: f'<div class="t"><div class="l">{label}</div><div class="v">{value}</div></div>'
html = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><title>Tesla Supply DataMart</title>
<style>body{{font-family:-apple-system,Segoe UI,Arial,sans-serif;margin:24px;color:#1b1f23}} .tiles{{display:flex;gap:12px;flex-wrap:wrap}}
.t{{border:1px solid #e2e5e9;border-radius:10px;padding:12px 16px;min-width:170px}} .l{{font-size:12px;color:#5b6470}} .v{{font-size:24px;font-weight:600}}
.grid{{display:grid;grid-template-columns:1fr 1fr;gap:16px}} table{{border-collapse:collapse;font-size:13px}} td,th{{border-bottom:1px solid #eee;padding:4px 8px;text-align:left}}
.cap{{color:#5b6470;font-size:12px}}</style></head><body>
<h1>Tesla Supply DataMart</h1>
<p class="cap">Public production and delivery figures from Tesla's SEC filings, modeled with dbt + DuckDB. Inventory metrics are proxies.</p>
<div class="tiles">{tile(f"Produced {last.quarter_label}", f"{int(last.units_produced):,}")}{tile(f"Delivered {last.quarter_label}", f"{int(last.units_delivered):,}")}
{tile("Built but not delivered", f"{int(last.implied_inventory_change):,}")}{tile("Days of supply (proxy)", f"{last.days_of_supply_proxy:.1f}")}
{tile("Reconciled to source", f"{recon[0]}/{recon[1]}")}</div>
<div class="grid">{f1.to_html(full_html=False, include_plotlyjs="cdn")}{f2.to_html(full_html=False, include_plotlyjs=False)}</div>
<div class="grid"><div><h3>Restated figures (latest 12 of tracked)</h3>{rest.to_html(index=False)}</div>
<div><h3>Explained exceptions</h3>{gaps.to_html(index=False)}</div></div>
<p class="cap">Source: Tesla, Inc. filings on SEC EDGAR via datahub.io core/tesla-deliveries. Independent project; not affiliated with Tesla.</p>
</body></html>"""
(root / "dashboard" / "snapshot.html").write_text(html)
print("wrote dashboard/snapshot.html")
