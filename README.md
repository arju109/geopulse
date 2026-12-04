\# GeoPulse: Hyper-Local Retail Mobility Analytics
![CI](https://github.com/arju109/geopulse/actions/workflows/ci.yml/badge.svg)



GeoPulse measures how foot traffic flows through a city by the hour, and how much a new store would cannibalize an existing one. It turns 3 million anonymized mobile pings into hourly footfall maps and store-overlap metrics.



\*\*Live dashboard:\*\* https://arju109.github.io/geopulse/



\## Pipeline

```

Python generator -> Parquet pings

&#x20;  |-> Apache Sedona / PySpark: 500 m catchments, spatial join, scale audit

&#x20;  |-> Snowflake (GEOGRAPHY) -> dbt models -> H3 hexagon dashboard

Airflow DAG: Spark -> load -> dbt run -> dbt test (daily)

```



\## Key results

\- Scale audit: 3,000,000 pings processed with a 2 GB driver limit, 594,855 catchment intersections, about 7 s, no out-of-memory errors.

\- Morning (7-9) and evening (16-18) peaks confirmed by dbt tests.

\- Cannibalization: 69.8% of Store A's devices also visit Store B (63.8% during the morning commute).



\## Status

| Module | Status |

|---|---|

| Data generation | Done |

| Sedona spatial job and audit | Done (docs/spatial\_audit.md) |

| Snowflake load | Done |

| dbt models and tests | Done (docs/dbt\_integrity\_check.md) |

| H3 hexagon dashboard | Done (live site above) |

| Airflow DAG | Written (airflow/dags/geopulse_daily.py); same steps run end to end with airflow/run_pipeline.py |

\## Folder map

| Folder | Contents |

|---|---|

| `data\_generation/` | Mock mobility data generator |

| `spark\_sedona/` | Sedona and PySpark jobs, tests, sample data |

| `snowflake/` | Table DDL and loader |

| `dbt\_project/` | dbt models and tests |

| `airflow/dags/` | Daily pipeline DAG |

| `dashboard/` | Dashboard data exports |

| `docs/` | Setup guide, architecture, audit report, demo script |

| `index.html` | Dashboard website (GitHub Pages) |



\## Tools

Python, PySpark 3.5, Apache Sedona 1.6, Snowflake, dbt, H3, deck.gl, Airflow, GitHub Pages.



\## Getting started

See \[docs/setup\_guide.md](docs/setup\_guide.md) and \[docs/architecture.md](docs/architecture.md).



\## Deliverables

Source code, documentation, project report, presentation and final demonstration.



\## Rules for contributors

1\. Never commit directly to `main`; use a branch and a Pull Request.

2\. Never commit credentials. Copy `.env.example` to `.env` locally.

3\. Commit small and often.

