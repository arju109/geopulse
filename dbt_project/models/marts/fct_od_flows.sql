-- Home cell (from night pings) to the store each device visits in the morning rush
with homes as (
    select device_hash,
           h3_point_to_cell_string(st_makepoint(avg(st_x(geog)), avg(st_y(geog))), 8) as home_cell
    from {{ ref('stg_pings') }}
    where hr < 6 or hr >= 20
    group by 1
),
morning as (
    select distinct p.device_hash, s.store_id
    from {{ ref('stg_pings') }} p
    join {{ source('raw', 'stores') }} s on st_dwithin(p.geog, s.geog, 500)
    where p.hr between 7 and 9
)
select h.home_cell, m.store_id, count(*) as devices
from homes h
join morning m on m.device_hash = h.device_hash
group by 1, 2
having count(*) >= {{ var('k_min', 5) }}