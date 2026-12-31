"""Fail (exit 1) if any mart total no longer matches the source, or an exception is unexplained."""
from pathlib import Path

import duckdb

con = duckdb.connect(str(Path(__file__).resolve().parents[1] / "tesla_datamart.duckdb"), read_only=True)
bad = con.sql("select * from rpt_reconciliation where status <> 'MATCH'").df()
unexplained = con.sql("select * from rpt_segment_total_gaps where explanation like 'UNEXPLAINED%'").df()
n = con.execute("select count(*) from rpt_reconciliation").fetchall()[0][0]
if len(bad) or len(unexplained):
    print(bad.to_string(), unexplained.to_string(), sep="\n")
    raise SystemExit(1)
print(f"Reconciliation gate passed: {n} of {n} quarter totals match source; all exceptions explained.")
