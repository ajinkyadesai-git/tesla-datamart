"""Tesla Supply DataMart dashboard (public data). Run: streamlit run dashboard/app.py"""
from pathlib import Path

import subprocess
import sys

import duckdb
import plotly.graph_objects as go
import streamlit as st

DB = Path(__file__).resolve().parents[1] / "tesla_datamart.duckdb"
ROOT = DB.parent
st.set_page_config(page_title="Tesla Supply DataMart", layout="wide")

RED, INK, GRAY, LIGHT = "#E31937", "#171A20", "#8E8E8E", "#D0D1D2"

# On a fresh deploy (Streamlit Community Cloud) the database is not in git: build it once with dbt.
if not DB.exists():
    with st.spinner("Building the DataMart with dbt (first load only)..."):
        dbt = Path(sys.executable).with_name("dbt")
        subprocess.run([str(dbt) if dbt.exists() else "dbt", "build", "--profiles-dir", "."], cwd=ROOT, check=True)

st.markdown(f"""<style>
.block-container {{padding-top: 2rem;}}
h1 {{font-weight: 700; letter-spacing: -0.5px;}}
h1::after {{content: ""; display: block; width: 72px; height: 4px; background: {RED}; margin-top: 10px; border-radius: 2px;}}
[data-testid="stMetric"] {{background: #F4F4F4; border-radius: 12px; padding: 14px 18px; border-top: 3px solid {RED};}}
[data-testid="stMetricValue"] {{color: {INK}; font-weight: 600;}}
</style>""", unsafe_allow_html=True)


def style(fig, y2=False):
    fig.update_layout(template="plotly_white", height=380, margin=dict(l=10, r=10, t=10, b=10),
                      legend=dict(orientation="h", y=-0.22), font=dict(color=INK), bargap=0.25,
                      plot_bgcolor="white", paper_bgcolor="white")
    fig.update_xaxes(tickangle=-45, nticks=12, showgrid=False, linecolor=LIGHT)
    fig.update_yaxes(gridcolor="#EEEEEE", zerolinecolor=LIGHT)
    return fig


@st.cache_data
def q(sql: str):
    with duckdb.connect(str(DB), read_only=True) as con:
        return con.sql(sql).df()


kpi = q("select * from mart_inventory_kpis order by fiscal_year, fiscal_quarter")
recon = q("select status, count(*) n from rpt_reconciliation group by status")
gaps = q("select * from rpt_segment_total_gaps")
restated = q("select * from mart_restatement_audit order by quarter_label desc")
latest = kpi.iloc[-1]

st.title("Tesla Supply DataMart")
st.caption(
    "Public production and delivery figures from Tesla's SEC filings, modeled with dbt + DuckDB. "
    "Inventory metrics are proxies (Tesla does not publish quarterly unit inventory); "
    "they show the method a Material Planning DataMart uses on real system data."
)

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric(f"Produced {latest.quarter_label}", f"{int(latest.units_produced):,}")
c2.metric(f"Delivered {latest.quarter_label}", f"{int(latest.units_delivered):,}", f"{latest.deliveries_yoy_pct:+.1f}% YoY")
c3.metric("Built but not delivered", f"{int(latest.implied_inventory_change):,}")
c4.metric("Days of supply (proxy)", f"{latest.days_of_supply_proxy:.1f}")
matched = int(recon.loc[recon.status == "MATCH", "n"].sum())
c5.metric("Reconciled to source", f"{matched}/{int(recon.n.sum())}", "all match" if matched == int(recon.n.sum()) else "check")

left, right = st.columns(2)
with left:
    st.subheader("Production vs deliveries")
    fig = go.Figure()
    fig.add_bar(x=kpi.quarter_label, y=kpi.units_produced, name="Produced", marker_color=LIGHT)
    fig.add_bar(x=kpi.quarter_label, y=kpi.units_delivered, name="Delivered", marker_color=RED)
    style(fig).update_layout(barmode="group")
    st.plotly_chart(fig, width='stretch')
with right:
    st.subheader("Implied inventory build and days of supply (proxy)")
    fig2 = go.Figure()
    fig2.add_bar(x=kpi.quarter_label, y=kpi.implied_inventory_change, name="Produced minus delivered",
                 marker_color=[RED if v > 0 else GRAY for v in kpi.implied_inventory_change])
    fig2.add_scatter(x=kpi.quarter_label, y=kpi.days_of_supply_proxy, name="Days of supply (proxy)", yaxis="y2",
                     mode="lines+markers", line=dict(color=INK, width=2), marker=dict(size=6))
    style(fig2).update_layout(yaxis2=dict(overlaying="y", side="right", showgrid=False, title="days"))
    st.plotly_chart(fig2, width='stretch')

st.subheader("Data quality")
d1, d2 = st.columns(2)
with d1:
    st.markdown(f"**Restated figures tracked:** {len(restated)} (first-reported rounded numbers later replaced by exact ones)")
    st.dataframe(restated[["quarter_label", "measure", "segment", "units_first_reported", "units_latest", "restatement_delta", "latest_source"]].head(12),
                 hide_index=True, width='stretch')
with d2:
    st.markdown(f"**Explained exceptions:** {len(gaps)} quarters where segments don't add up to the total")
    st.dataframe(gaps[["quarter_label", "delivery_gap", "explanation"]], hide_index=True, width='stretch')

st.caption("Source: Tesla, Inc. filings on SEC EDGAR via datahub.io core/tesla-deliveries (public-domain facts). "
           "Independent project; not affiliated with Tesla.")
