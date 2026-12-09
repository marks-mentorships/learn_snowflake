// size: 2000x1500
// out: images/stage14/snow_cli_deploys/snow_deploys.png
// Reader gets: the snow CLI runs a SQL file, deploys the Streamlit app ORDERS_APP and deploys the dbt project LEARN_DBT in one command each, and snowflake.yml must carry runtime_name SYSTEM$WAREHOUSE_RUNTIME, which needs CLI 3.27.0 or later.
const ty=frame(60,70,1060,560,'terminal','the snow CLI');
lines(['snow sql -f','  setup/catch_up/stage12.sql'],100,ty+80,36,50,'start');
lines(['snow streamlit deploy orders_app','  --replace'],100,ty+240,36,50,'start');
lines(['snow dbt deploy LEARN_DBT','  --source exercises/stage7/learn_dbt'],100,ty+400,36,50,'start');
const rows=[[ty+95,'one SQL file runs','ORDERS_ICEBERG, 99 rows'],[ty+255,'streamlit app','WORK.ORDERS_APP'],[ty+415,'dbt project object','WORK.LEARN_DBT']];
rows.forEach(([y,a,b])=>{arrow([[1130,y],[1190,y],[1250,y]],{strokeWidth:3});rect(1260,y-70,680,140,{strokeWidth:2.6});text(a,1600,y-12,36,'middle',GREY);text(b,1600,y+40,40);});
text('read along: this course never calls snow',590,720,38,'middle',GREY);
line(60,800,1940,796,{strokeWidth:2,strokeDasharray:'12 14'});
const ey=frame(60,860,1060,420,'editor','snowflake.yml');
lines(['type: streamlit','identifier: ORDERS_APP','query_warehouse: LEARN_WH'],100,ey+70,36,48,'start');
highlight(95,ey+198,980,60);                  // the line the course insists on
text('runtime_name: SYSTEM$WAREHOUSE_RUNTIME',100,ey+240,36,'start');
lines(['main_file: streamlit_app.py'],100,ey+288,36,48,'start');
lines(['CLI 3.27.0 or later copies runtime_name','into the CREATE STREAMLIT it generates'],1160,960,38,56,'start');
lines(['without it the app can land on','the container runtime'],1160,1100,36,48,'start',BLUE);
text('check with DESCRIBE STREAMLIT',1160,1210,36,'start',GREY);
text('--force on dbt deploy recreates the project and may lose run history',1000,1370,36,'middle',GREY);
signature();
