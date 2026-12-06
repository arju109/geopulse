select
    sha2(device_id || '{{ env_var("PING_SALT", "geopulse-demo") }}', 256) as device_hash,
    ping_ts,
    hour(ping_ts)                       as hr,
    geog,
    h3_point_to_cell_string(geog, 8)    as cell8
from {{ source('raw', 'raw_pings') }}