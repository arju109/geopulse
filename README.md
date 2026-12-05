# GeoPulse: Hyper-Local Retail Mobility Analytics

![CI](https://github.com/arju109/geopulse/actions/workflows/ci.yml/badge.svg)

GeoPulse measures how foot traffic moves through a city hour by hour, and how much a new store would cannibalize an existing one. It turns 3 million anonymized mobile pings into a 3D footfall map and store-overlap metrics.

- **Live dashboard:** https://arju109.github.io/geopulse/
- **Demo video:** PASTE YOUR VIDEO LINK HERE
- **Report:** [docs/project_report.md](docs/project_report.md)  |  **Presentation:** [docs/presentation/GeoPulse_Presentation.pptx](docs/presentation/GeoPulse_Presentation.pptx)

## Key results
| Check | Result |
|---|---|
| Scale audit | 3,000,000 pings, 2 GB driver limit, 594,855 catchment intersections in about 7 s, no out-of-memory errors (same result at 4 GB) |
| Engine reconciliation | Sedona and Snowflake `ST_DWITHIN` counts agree within 0.29% per store; a dbt test fails above 1% |
| Data integrity | dbt tests pass, and the morning (07-09) and evening (16-18) peaks are confirmed |
| Business finding | 69.8% of Store A's devices also visit Store B (63.8% in the morning commute). Store C overlaps far less. |
| Automated tests | Geometry and generator tests run on every push (GitHub Actions) |

The data is synthetic and designed to contain a known commuter pattern, so the percentages demonstrate the method and are not real market figures.

## Pipeline
```
Python generator -> Parquet pings
   |-> Apache Sedona / PySpark: 500 m catchments, spatial join, scale audit
   |        '-> Snowflake RAW.PING_STORE_INTERSECTIONS
   '-> Snowflake RAW (RAW_PINGS, STORES with GEOGRAPHY)
            '-> dbt models (MART) -> H3 hexagon dashboard (deck.gl, GitHub Pages)
Airflow DAG: Spark join -> Snowflake load -> dbt run -> dbt test (daily)
```

## Status
| Module | Status |
|---|---|
| Data generation | Done |
| Sedona spatial job, scale audit and reconciliation | Done ([audit](docs/spatial_audit.md)) |
| Snowflake load | Done |
| dbt models and tests | Done ([integrity check](docs/dbt_integrity_check.md)) |
| H3 hexagon dashboard with street basemap | Done (live site above) |
| Airflow DAG | Written ([DAG](airflow/dags/geopulse_daily.py)); the same steps run end to end with `airflow/run_pipeline.py` |
| Tests and CI | Done |

## Folder map
| Folder | Contents |
|---|---|
| `data_generation/` | Mock mobility data generator |
| `spark_sedona/` | Sedona and PySpark jobs, tests, sample data |
| `snowflake/` | Table DDL, loader, reconciliation check |
| `dbt_project/` | dbt models and tests |
| `airflow/` | Daily pipeline DAG and runner script |
| `dashboard/` | Dashboard data exports |
| `docs/` | Setup guide, architecture, audit report, demo scripts, report, presentation |
| `.github/workflows/` | CI configuration |
| `index.html` | Dashboard website (GitHub Pages) |

## How to run
Full instructions, including Windows setup, are in [docs/setup_guide.md](docs/setup_guide.md). In short:
```powershell
python data_generation\generate_pings.py 3000000 20000        # mock pings
python spark_sedona\jobs\catchment_audit.py 2g                # Sedona scale audit
python snowflake\load_data.py 3000000                         # load into Snowflake
python spark_sedona\jobs\export_intersections.py              # Sedona output into Snowflake
cd dbt_project; dbt run --profiles-dir .; dbt test --profiles-dir .
python -m pytest spark_sedona\tests -q                        # tests
```
Credentials go in a local `.env` file (copy `.env.example`). Never commit it.

## Tools
Python, PySpark 3.5, Apache Sedona 1.6, Snowflake, dbt, H3, deck.gl, Airflow, GitHub Actions, GitHub Pages.

## Limitations
- Synthetic data. The dashboard reads an exported snapshot, not a live Snowflake query.
- The Airflow DAG was not run on a server; its four steps were run with a runner script.
- Spark Parquet output was not written on Windows because native Hadoop libraries were unavailable, so the join result is counted instead.

## Team
Built end to end by Arju (data generation, Sedona and Airflow, Snowflake and dbt, dashboard, report and presentation).

## Contributing
Use a branch and a Pull Request, and never commit credentials.