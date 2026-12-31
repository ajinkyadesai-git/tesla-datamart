"""Download the latest published figures into the seed file (keeps a backup of the previous file)."""
import shutil
import urllib.request
from pathlib import Path

URL = "https://datahub.io/core/tesla-deliveries/_r/-/data/tesla-all-reported.csv"
seed = Path(__file__).resolve().parents[1] / "seeds" / "raw_tesla_reported_figures.csv"

if seed.exists():
    shutil.copy(seed, seed.with_suffix(".prev.csv"))
with urllib.request.urlopen(URL, timeout=60) as r:
    data = r.read()
header = data.splitlines()[0].decode()
expected = "quarter,measure,model_group,value,approximate,source,accession,filing_url,filed,evidence"
if header != expected:
    raise SystemExit(f"Source schema changed:\n  got      {header}\n  expected {expected}\nUpdate the staging model before loading.")
seed.write_bytes(data)
print(f"Loaded {len(data.splitlines()) - 1} rows into {seed.name}")
