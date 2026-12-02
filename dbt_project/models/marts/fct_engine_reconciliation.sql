-- Compare Sedona's catchment join with Snowflake's own ST_DWITHIN, per store
with sedona as (
    select store_id, count(*) as sedona_hits
    from {{ source('raw', 'ping_store_intersections') }}
    group by 1
),
snow as (
    select s.store_id, count(*) as snowflake_hits
    from {{ source('raw', 'raw_pings') }} p
    join {{ source('raw', 'stores') }} s
      on st_dwithin(p.geog, s.geog, 500)
    group by 1
)
select
    sedona.store_id,
    sedona.sedona_hits,
    snow.snowflake_hits,
    round(100.0 * abs(sedona.sedona_hits - snow.snowflake_hits) / snow.snowflake_hits, 3) as pct_diff
from sedona
join snow on sedona.store_id = snow.store_id