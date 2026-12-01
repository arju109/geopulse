# GeoPulse: Hyper-Local Retail Mobility Analytics

**Project Report (draft)**

Author: Arju |  Institute: IIT Gandhinagar  |  Date: December 2026
Repository: https://github.com/arju109/geopulse  |  Live dashboard: https://arju109.github.io/geopulse/

\---

## 1\. Problem and business use case

Retailers often choose new store sites from static census data. They lack a view of how foot traffic moves through a city hour by hour, so a new store can quietly cannibalize an existing one. GeoPulse uses anonymized mobile GPS pings to show where people are at each hour, and measures how much of one store's audience also visits another.

Example question answered: *"If we open Store B near Store A, how many of Store A's visitors will also be reached by Store B?"*

## 2\. Architecture and tools

```
Python generator -> Parquet pings
   |-> Apache Sedona / PySpark: 500 m catchments, spatial join, scale audit
   |-> Snowflake (GEOGRAPHY) -> dbt models -> H3 hexagon dashboard
Pipeline order (Airflow DAG): Spark join -> Snowflake load -> dbt run -> dbt test
```

|Layer|Tool|Purpose|
|-|-|-|
|Data synthesis|Python (numpy, pandas)|3,000,000 mock pings, 20,000 devices, 3 stores|
|Spatial processing|Apache Sedona 1.6.1 on PySpark 3.5.3|Catchment polygons and distributed spatial join|
|Warehouse|Snowflake (GEOGRAPHY type)|RAW and MART schemas|
|Modeling|dbt-snowflake|Hourly visitors, cannibalization, H3 hexagons|
|Dashboard|deck.gl H3 hexagons, hosted on GitHub Pages|3D map with a 24-hour animation|
|Orchestration|Airflow DAG file and a runner script|Daily pipeline definition|

## 3\. Data generation

Each device has a home and a workplace. Pings follow a morning commute (07:30-09:30), a midday period, an evening commute (16:30-18:30) and night-time at home, with about 30 m of GPS noise. Half of the devices that work near Store A pass Store B on their morning route, so the data contains a known cannibalization effect to detect.
Hourly volume confirms the pattern: about 525,000 pings at 08:00 and at 17:00, roughly 112,000 per hour at midday, and about 45,000 per hour overnight.

## 4\. Spatial processing and scale audit

A 500 m buffer on latitude and longitude would be measured in degrees, which is wrong. Sedona projects the store point to EPSG:32643 (UTM zone 43N), buffers it by 500 m, and projects it back to EPSG:4326. Sedona uses (longitude, latitude) order.

Validation on a 10,000-ping sample: the buffer method found 7,485 intersections and an independent great-circle distance method found 7,500 (0.2% difference), which confirms the projection and coordinate order.

Scale audit (3,000,000 pings, local mode, Windows laptop):

|Driver memory|Intersections|Runtime|Result|
|-|-|-|-|
|2 GB|594,855|about 7 s|OK|
|4 GB|594,855|about 7 s|OK|

The job ran without out-of-memory errors at the smaller limit, and the identical counts show that memory changes speed, not results. The catchment table has only 3 rows, so Spark broadcasts it and avoids a heavy shuffle. Spark UI screenshots are in `docs/images/`.

## 5\. Warehouse and dbt models

Pings and stores are loaded into Snowflake with GEOGRAPHY columns. dbt builds these tables in the MART schema:

* `fct\_hourly\_visitors`: unique visitors per store per hour (`ST\_DWITHIN` within 500 m)
* `fct\_hourly\_profile`: visitors per hour of day, labelled morning peak (7-9), evening peak (16-18) or off-peak
* `fct\_device\_store\_visits` and `fct\_cannibalization`: devices visiting more than one store
* `fct\_h3\_hourly`: devices and pings per H3 hexagon (resolution 9) per hour

Data integrity checks: `not\_null`, `unique` and `accepted\_values` tests, plus a singular test that fails unless average peak-hour pings are at least 1.5 times off-peak. All tests pass (screenshot in `docs/images/dbt\_test\_pass.png`).

## 6\. Key finding: cannibalization

|From|To|Share of From's devices also visiting To|Morning overlap|
|-|-|-|-|
|Store A|Store B|69.8%|63.8%|
|Store B|Store A|66.4%|61.7%|
|Store C|Store A|27.1%|23.3%|
|Store B|Store C|9.3%|8.5%|

Store A and Store B share 6,000 devices, so opening Store B close to Store A would largely reach the same customers. The recommendation in the use case is to choose a different neighbourhood. Store C overlaps much less, so it is the safer expansion site.

## 7\. Dashboard and pipeline

The dashboard shows 1,301 H3 hexagons in 3D. Height and colour show unique devices or pings, and a play button animates 24 hours. A panel reports the cannibalization percentage for any store pair. The busiest hours are 17:00 (about 176,000 device-hour visits) and 08:00 (about 175,000). The Airflow DAG (`airflow/dags/geopulse\_daily.py`) defines the four steps. The same steps were run end to end with `airflow/run\_pipeline.py`, with timings captured in `docs/images/pipeline\_run.png`.

## 8\. Limitations and next steps

* The data is synthetic, so percentages demonstrate the method and are not real market figures. The 6,000 shared devices follow from the designed commuter group.
* The dashboard reads a snapshot exported from Snowflake, not a live query. A small API in front of Snowflake would make it live.
* The map has no street basemap because the hosting only allows approved script sources.
* Parquet output from Spark was not written on Windows because native Hadoop libraries were unavailable. Results were counted, and writing is intended for Linux or WSL.
* An Airflow server was not run, because the cloud environment kept timing out on installation. The DAG and a tested runner cover the same steps.
* Next steps: real or larger pings, more stores and catchment sizes, a live data API, and a daily scheduled refresh.

## 9\. How to reproduce

See `docs/setup\_guide.md` and `docs/architecture.md` in the repository.

