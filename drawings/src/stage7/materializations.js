// size: 2000x1200
// out: images/stage7/dbt_materializations/materializations.png
// Reader gets: each dbt config turns into a different Snowflake object: staging views, a permanent customer_orders table on LEARN_WH_LOAD, a suspended dynamic table, and an incremental orders table that dbt merges into.
const cx=[60,800,1400], hdr=['config','Snowflake builds','in DBT_DEV'];
const rows=[
  [["materialized='view'"],['a view, no storage'],['stg_customers','stg_orders, stg_payments']],
  [["'table', transient=false","snowflake_warehouse='LEARN_WH_LOAD'"],['a permanent TABLE,','built on LEARN_WH_LOAD'],['customer_orders','100 rows']],
  [["'dynamic_table'","target_lag='1 hour'","post_hook: suspend"],['a DYNAMIC TABLE,','left SUSPENDED'],['customer_order_counts_dt','62 rows']],
  [["'incremental'","incremental_strategy='merge'","unique_key='order_id'"],['merge into orders','on later runs'],['orders','99 rows']]];
const ry=[230,420,620,860], rh=[150,170,210,210];
highlight(60,ry[1]-55,1880,rh[1]);             // not the transient default
hdr.forEach((h,i)=>text(h,cx[i],130,40,'start',GREY));
line(60,160,1940,156,{strokeWidth:2});
rows.forEach((r,i)=>{r.forEach((cell,j)=>lines(cell,cx[j],ry[i],j==0?34:36,46,'start'));
  if(i<rows.length-1)line(60,ry[i]+rh[i]-20,1940,ry[i]+rh[i]-24,{strokeWidth:1.4,strokeDasharray:'8 12'});});
text('a plain table model is TRANSIENT by default: no Fail-safe',1000,1130,38,'middle',GREY);
signature();
