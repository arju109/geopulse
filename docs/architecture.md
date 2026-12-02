# GeoPulse Architecture

## Pipeline
```
Python generator -> Parquet pings
        |
        +--> Sedona/PySpark: 500 m catchments, spatial join, scale audit
        |        |
        |        +--> Snowflake RAW.PING_STORE_INTERSECTIONS
        |
        +--> Snowflake RAW (RAW_PINGS, STORES with GEOGRAPHY)
                   |
             dbt models (MART schema)
               - fct_hourly_visitors      unique visitors per store per hour
               - fct_hourly_profile       morning vs evening vs off-peak
               - fct_device_store_visits, fct_cannibalization
               - fct_h3_hourly            footfall per H3 hexagon per hour
               - fct_engine_reconciliation  Sedona vs Snowflake check
                   |
             H3 hexagon dashboard (deck.gl, GitHub Pages)
        Airflow DAG: Spark -> load -> dbt, daily
```

## Components
| Layer | Tool | Output |
|---|---|---|
| Data synthesis | Python (numpy, pandas) | Parquet of 3M pings, 20,000 devices, 3 stores |
| Spatial processing | Apache Sedona 1.6.1 on PySpark 3.5.3 | Ping-store intersections |
| Warehouse | Snowflake (GEOGRAPHY) | RAW and MART schemas |
| Modeling | dbt-snowflake | Hourly visitors, cannibalization, H3 cells |
| Dashboard | deck.gl H3 layer on GitHub Pages | 3D map with a 24-hour animation |
| Orchestration | Airflow DAG and runner script | Daily pipeline |

## Catchment logic
Latitude and longitude are in degrees, so a 500 m buffer needs a metric CRS. Sedona projects points to EPSG:32643 (UTM 43N), buffers 500 m, and projects back to EPSG:4326. Sedona uses (longitude, latitude) order. Snowflake uses `ST_DWITHIN(geog_a, geog_b, 500)`, which measures in metres on GEOGRAPHY.

## Validation
- Buffer method vs great-circle distance on 10k pings: 7,485 vs 7,500 (0.2% difference).
- Scale audit: 3,000,000 pings, 594,855 intersections at both 2g and 4g driver memory, about 7 s, no out-of-memory errors.
- dbt tests: not-null, accepted values, and a singular test that peak hours exceed off-peak by 1.5x.
- Engine reconciliation (3M pings): Sedona and Snowflake `ST_DWITHIN` catchment counts differ by 0.28-0.29% per store (S1 253,668 vs 254,397; S2 228,884 vs 229,560; S3 112,303 vs 112,617). A dbt test fails above 1%.
- Engine reconciliation (3M pings): Sedona and Snowflake `ST_DWITHIN` catchment counts differ by 0.28-0.29% per store (S1 253,668 vs 254,397; S2 228,884 vs 229,560; S3 112,303 vs 112,617). A dbt test fails above 1%.