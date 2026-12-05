def generate():
    (ROOT / "spark_sedona" / "sample_data").mkdir(parents=True, exist_ok=True)
    r = subprocess.run([sys.executable, "data_generation/generate_pings.py", "20000", "500"],
                       cwd=ROOT, capture_output=True, text=True)
    assert r.returncode == 0, f"generator failed:\n{r.stderr[-1500:]}"
    return pd.read_parquet(OUT)