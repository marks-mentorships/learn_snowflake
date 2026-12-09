// size: 2000x1250
// out: images/stage11/streamlit_in_snowflake/two_runtimes.png
// Reader gets: a Streamlit app runs on the warehouse runtime (LEARN_WH, environment.yml) or the container runtime (a compute pool a trial lacks), and since the 2026_06 bundle a CREATE STREAMLIT without RUNTIME_NAME makes the container one, so the course always sets SYSTEM$WAREHOUSE_RUNTIME.
highlight(60,110,900,760);                    // the runtime the course uses
rect(60,110,900,760,{strokeWidth:2.8});
text('warehouse runtime',510,185,48);
text("RUNTIME_NAME = 'SYSTEM$WAREHOUSE_RUNTIME'",510,255,34);
cyl(330,320,360,170);
text('LEARN_WH',510,445,42);
text('the app’s query warehouse',510,550,36,'middle',GREY);
lines(['packages: environment.yml','from the snowflake channel','never a pyproject.toml'],510,630,36,52,'middle');
text('the course uses this',510,830,40,'middle');
rect(1040,110,900,760,{strokeWidth:2.8,strokeDasharray:'14 12'});
text('container runtime',1490,185,48);
text("RUNTIME_NAME =",1490,255,34,'middle',GREY);
text("'SYSTEM$ST_CONTAINER_RUNTIME_PY3_11'",1490,305,34,'middle',GREY);
rect(1190,350,600,150,{strokeWidth:2.6});
text('compute pool',1490,430,42);
text('Snowpark Container Services',1490,475,34,'middle',GREY);
lines(['packages: pyproject.toml','or requirements.txt, from PyPI','a trial has no compute pool'],1490,600,36,52,'middle',GREY);
text('not used in the course',1490,830,40,'middle',GREY);
text('release 2026_06 bundle (BCR-2342): CREATE STREAMLIT without RUNTIME_NAME',1000,980,38,'middle',BLUE);
text('makes a container-runtime app, so the account needs a compute pool',1000,1035,38,'middle',BLUE);
text('every CREATE STREAMLIT in the course sets RUNTIME_NAME itself',1000,1120,40);
signature();
