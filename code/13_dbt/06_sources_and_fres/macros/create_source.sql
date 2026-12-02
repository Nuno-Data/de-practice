{% macro create_source() %}
  {% do run_query("create schema if not exists raw") %}
  {% do run_query("create or replace table raw.orders as select 1 as id, 50 as total, current_timestamp as loaded_at") %}
{% endmacro %}
