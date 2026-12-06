-- Footfall and store overlap per H3 resolution-8 cell, hiding cells with fewer than k devices
with visits as (
    select distinct p.device_hash, s.store_id
    from {{ ref('stg_pings') }} p
    join {{ source('raw', 'stores') }} s on st_dwithin(p.geog, s.geog, 500)
),
flags as (
    select device_hash,
           max(iff(store_id = 'S1', 1, 0)) as s1,
           max(iff(store_id = 'S2', 1, 0)) as s2,
           max(iff(store_id = 'S3', 1, 0)) as s3
    from visits group by 1
),
cell_devices as (
    select cell8, device_hash, max(iff(hr between 7 and 9, 1, 0)) as morning
    from {{ ref('stg_pings') }} group by 1, 2
)
select
    c.cell8,
    count(*)                                          as devices,
    sum(c.morning)                                    as morning_devices,
    sum(coalesce(f.s1, 0))                            as visit_store_a,
    sum(coalesce(f.s2, 0))                            as visit_store_b,
    sum(coalesce(f.s3, 0))                            as visit_store_c,
    sum(iff(f.device_hash is not null, 1, 0))         as served_devices,
    count(*) - sum(iff(f.device_hash is not null, 1, 0)) as new_devices
from cell_devices c
left join flags f on f.device_hash = c.device_hash
group by c.cell8
having count(*) >= {{ var('k_min', 5) }}