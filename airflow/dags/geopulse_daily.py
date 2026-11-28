"""GeoPulse daily pipeline: Sedona spatial job -> Snowflake load -> dbt run -> dbt test."""
import os
from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.bash import BashOperator

HOME = os.environ.get("GEOPULSE_HOME", "/opt/airflow/geopulse")   # repo location
N = os.environ.get("GEOPULSE_PINGS", "3000000")

default_args = {"owner": "arju", "retries": 1, "retry_delay": timedelta(minutes=5)}

with DAG(
    dag_id="geopulse_daily",
    start_date=datetime(2026, 1, 1),
    schedule="@daily",
    catchup=False,
    default_args=default_args,
    tags=["geopulse"],
) as dag:

    spatial_join = BashOperator(
        task_id="sedona_spatial_join",
        bash_command=f"cd {HOME} && python spark_sedona/jobs/catchment_audit.py 4g",
    )
    load_snowflake = BashOperator(
        task_id="load_snowflake",
        bash_command=f"cd {HOME} && python snowflake/load_data.py {N}",
    )
    dbt_run = BashOperator(
        task_id="dbt_run",
        bash_command=f"cd {HOME}/dbt_project && dbt run --profiles-dir .",
    )
    dbt_test = BashOperator(
        task_id="dbt_test",
        bash_command=f"cd {HOME}/dbt_project && dbt test --profiles-dir .",
    )

    spatial_join >> load_snowflake >> dbt_run >> dbt_test