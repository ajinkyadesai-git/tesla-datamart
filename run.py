"""Task runner: python3 run.py build | check | dashboard | refresh | all"""
import subprocess
import sys

TASKS = {
    "build": ["dbt", "build", "--profiles-dir", "."],
    "check": [sys.executable, "scripts/check_reconciliation.py"],
    "dashboard": ["streamlit", "run", "dashboard/app.py"],
    "refresh": [sys.executable, "scripts/refresh_source.py"],
}
steps = ["build", "check", "dashboard"] if sys.argv[1:] == ["all"] else sys.argv[1:]
if not steps or any(s not in TASKS for s in steps):
    raise SystemExit("usage: python3 run.py build | check | dashboard | refresh | all")
for s in steps:
    print(f"== {s}")
    subprocess.run(TASKS[s], check=True)
