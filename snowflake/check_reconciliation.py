import os, warnings
warnings.filterwarnings("ignore")
import snowflake.connector
from dotenv import load_dotenv

load_dotenv()
conn = snowflake.connector.connect(
    account=os.environ["SNOWFLAKE_ACCOUNT"], user=os.environ["SNOWFLAKE_USER"],
    password=os.environ["SNOWFLAKE_PASSWORD"], warehouse=os.environ["SNOWFLAKE_WAREHOUSE"],
    database=os.environ["SNOWFLAKE_DATABASE"],
)
cur = conn.cursor()
for label, q in [
    ("RAW_PINGS rows", "SELECT COUNT(*) FROM RAW.RAW_PINGS"),
    ("PING_STORE_INTERSECTIONS rows", "SELECT COUNT(*) FROM RAW.PING_STORE_INTERSECTIONS"),
]:
    print(label, cur.execute(q).fetchone()[0])
print("store_id, sedona_hits, snowflake_hits, pct_diff")
for row in cur.execute("SELECT * FROM MART.FCT_ENGINE_RECONCILIATION ORDER BY 1"):
    print(row)
conn.close()