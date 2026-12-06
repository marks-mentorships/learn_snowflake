// size: 2000x1200
// out: images/stage7/dbt_snowflake_setup/dbt_signin.png
// Reader gets: local dbt reads profiles.yml, signs in as the service user LEARN_DBT with learn_dbt.p8, and works as LEARN_TRANSFORMER, which reads RAW and owns the DBT_DEV, DBT_CI and DBT_PROD schemas it creates.
const ty=frame(50,90,800,760,'terminal','your machine');
text('uv run dbt build',90,ty+80,40,'start');
text('profiles.yml',90,ty+170,42,'start');
lines(['account: SNOWFLAKE_ACCOUNT','user: LEARN_DBT','role: LEARN_TRANSFORMER','schema: DBT_DEV'],120,ty+230,36,52,'start',GREY);
rect(90,ty+480,720,160,{strokeWidth:2.4});
text('~/.snowflake/keys/learn_dbt.p8',450,ty+550,38);
text('private key, or LEARN_DBT_KEY',450,ty+605,34,'middle',GREY);
arrow([[870,420],[960,360],[1050,420]],{stroke:BLUE,strokeWidth:4});
text('JWT',960,320,42,'middle',BLUE);
rect(1070,90,880,250,{strokeWidth:2.6});
text('USER LEARN_DBT',1510,160,44);
lines(['TYPE = SERVICE','RSA_PUBLIC_KEY = <public key>'],1510,220,36,50,'middle',GREY);
line(1510,350,1510,430,{strokeWidth:3});
highlight(1110,420,800,150);                   // the role dbt works as
rect(1130,440,760,110);
text('LEARN_TRANSFORMER',1510,510,46);
line(1300,560,1240,650,{strokeWidth:2.6});
line(1720,560,1780,650,{strokeWidth:2.6});
rect(1070,660,380,190,{strokeWidth:2.4});
text('reads RAW',1260,730,40);
text('SELECT only',1260,790,36,'middle',GREY);
rect(1520,660,430,190,{strokeWidth:2.4});
text('owns',1735,715,38);
lines(['DBT_DEV, DBT_CI','DBT_PROD'],1735,770,36,46,'middle',GREY);
text('CREATE SCHEMA on LEARN_SNOWFLAKE: the role that creates a schema owns it',1000,960,38);
text('warehouses: LEARN_WH by default, LEARN_WH_LOAD for one model',1000,1030,38,'middle',GREY);
signature();
