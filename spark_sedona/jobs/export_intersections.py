"""Run the Sedona catchment join and load the result into Snowflake.
Usage: python spark_sedona/jobs/export_intersections.py
"""
import os
import snowflake.connector
from dotenv import load_dotenv
from snowflake.connector.pandas_tools import write_pandas
from sedona.spark import SedonaContext

load_dotenv()
UTM, RADIUS_M = "EPSG:32643", 500

config = (
    SedonaContext.builder().appName("geopulse-export")
    .config("spark.jars.packages",
            "org.apache.sedona:sedona-spark-shaded-3.5_2.12:1.6.1,"
            "org.datasyslab:geotools-wrapper:1.6.1-28.2")
    .config("spark.driver.memory", "4g")
    .config("spark.sql.shuffle.partitions", "8")
    .getOrCreate()
)
sedona = SedonaContext.create(config)

sedona.read.csv("spark_sedona/sample_data/stores_sample.csv", header=True, inferSchema=True).createOrReplaceTempView("stores")
sedona.read.parquet("spark_sedona/sample_data/pings_real_3000000.parquet").createOrReplaceTempView("pings")

sedona.sql(f"""
  SELECT store_id,
         ST_Transform(ST_Buffer(ST_Transform(ST_Point(longitude, latitude), 'EPSG:4326', '{UTM}'), {RADIUS_M}),
                      '{UTM}', 'EPSG:4326') AS catchment
  FROM stores
""").createOrReplaceTempView("catchments")

df = sedona.sql("""
  SELECT p.device_id, c.store_id, p.ping_ts, p.latitude, p.longitude
  FROM pings p JOIN catchments c
    ON ST_Contains(c.catchment, ST_Point(p.longitude, p.latitude))
""").toPandas()

df["ping_ts"] = df["ping_ts"].dt.strftime("%Y-%m-%d %H:%M:%S")
df.columns = [c.upper() for c in df.columns]
print(f"Sedona intersections: {len(df):,}")
print(df.groupby("STORE_ID").size())

conn = snowflake.connector.connect(
    account=os.environ["SNOWFLAKE_ACCOUNT"], user=os.environ["SNOWFLAKE_USER"],
    password=os.environ["SNOWFLAKE_PASSWORD"], warehouse=os.environ["SNOWFLAKE_WAREHOUSE"],
    database=os.environ["SNOWFLAKE_DATABASE"], schema=os.environ["SNOWFLAKE_SCHEMA"],
)
conn.cursor().execute("TRUNCATE TABLE PING_STORE_INTERSECTIONS")
write_pandas(conn, df, "PING_STORE_INTERSECTIONS", chunk_size=200_000)
cur = conn.cursor().execute("SELECT COUNT(*) FROM PING_STORE_INTERSECTIONS")
print("Loaded into Snowflake:", cur.fetchone()[0])
conn.close()