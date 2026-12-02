select * from {{ ref('fct_engine_reconciliation') }}
where pct_diff > 1