"""Runs the same steps as airflow/dags/geopulse_daily.py, in order, with timings.
Usage: python airflow/run_pipeline.py [n_pings]
"""
import os, subprocess, sys, time
from dotenv import load_dotenv

load_dotenv()
N = sys.argv[1] if len(sys.argv) > 1 else "500000"
PY = sys.executable

STEPS = [
    ("sedona_spatial_join", [PY, "spark_sedona/jobs/catchment_audit.py", "4g"], "."),
    ("load_snowflake",      [PY, "snowflake/load_data.py", N], "."),
    ("dbt_run",             ["dbt", "run", "--profiles-dir", "."], "dbt_project"),
    ("dbt_test",            ["dbt", "test", "--profiles-dir", "."], "dbt_project"),
]

results = []
for name, cmd, cwd in STEPS:
    print(f"\n=== {name} ===", flush=True)
    t = time.time()
    code = subprocess.run(cmd, cwd=cwd, env=os.environ).returncode
    results.append((name, "success" if code == 0 else "FAILED", time.time() - t))
    if code != 0:
        break

print("\n=== Pipeline summary ===")
for name, status, secs in results:
    print(f"{name:22s} {status:8s} {secs:6.1f} s")
sys.exit(0 if all(r[1] == "success" for r in results) else 1)