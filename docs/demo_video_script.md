\# Final Demo Video Script (about 4 minutes)



Before recording, open these tabs: the live dashboard, Snowsight, PowerShell in the repo (venv active, `.env` loaded), and docs/spatial\_audit.md on GitHub.



\## 0:00 Problem (25 s)

"Retailers choose store sites from static data and risk cannibalizing their own stores. GeoPulse uses anonymized mobile pings to show how people move hour by hour, and how much two stores share the same customers."



\## 0:25 Architecture (25 s)

Show the diagram in README or slide 3. "Python generates 3 million pings. Sedona and PySpark run the 500 m catchment join. Snowflake stores the data with GEOGRAPHY columns. dbt builds the marts. A web dashboard shows the result, and an Airflow DAG defines the daily pipeline."



\## 0:50 Spatial audit (50 s)

Show docs/spatial\_audit.md. "3 million pings with a 2 GB driver limit: 594,855 intersections in about 7 seconds, no out-of-memory errors. The counts are identical at 2 and 4 GB."



\## 1:40 Snowflake and dbt (50 s)

In PowerShell run `dbt test --profiles-dir .` inside dbt\_project and show all tests passing. In Snowsight run the hourly profile query and point at the peaks at 07-09 and 16-18.



\## 2:30 Dashboard (70 s)

Open https://arju109.github.io/geopulse/. Press Play. Pause at 08:00 and at 17:00 and tilt the map. Select Store A to Store B in the panel: "69.8% of Store A's devices also visit Store B, 63.8% in the morning commute. Store C overlaps far less, so it is the safer site."



\## 3:40 Wrap-up (20 s)

"The data is synthetic, so the percentages demonstrate the method. Next steps are real data, a live API and a scheduled Airflow refresh."

