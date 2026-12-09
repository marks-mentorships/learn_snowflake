// size: 2000x1300
// out: images/stage13/semantic_views_analyst/semantic_view.png
// Reader gets: ORDERS_SV holds only definitions over the DBT_PROD marts, Cortex Analyst turns a plain-English question into a SQL statement using them and returns that SQL, and you run it on a warehouse, so the rows never come from the API.
rect(60,110,520,230,{strokeWidth:2.6});
text('question',320,175,40,'middle',GREY);
lines(['How many orders were','completed in 2018?'],320,235,36,48,'middle');
arrow([[590,225],[640,210],[705,225]],{strokeWidth:3.2});
highlight(710,90,600,280);
rect(730,110,560,240,{strokeWidth:2.8});
text('Cortex Analyst',1010,185,44);
text('POST /api/v2/cortex/analyst/',1010,245,34,'middle',GREY);
text('message',1010,290,34,'middle',GREY);
arrow([[1300,225],[1360,210],[1425,225]],{strokeWidth:3.2});
rect(1440,110,500,240,{strokeWidth:2.6});
text('a sql block',1690,185,44);
text('the generated statement',1690,245,34,'middle',GREY);
text('no rows',1690,295,34,'middle',GREY);
text('the API returns SQL, not rows',1640,410,38,'middle',BLUE);
rect(500,500,1000,420,{strokeWidth:2.6});
text('semantic view ORDERS_SV',1000,565,42);
text('LEARN_SNOWFLAKE.WORK: metadata, no rows',1000,615,34,'middle',GREY);
lines(['tables: DBT_PROD.ORDERS, CUSTOMER_ORDERS','relationship: orders (customer_id) to customers','dimensions: order_date, order_status','metric: order_count'],560,690,36,56,'start');
arrow([[1010,490],[1010,440],[1010,360]],{strokeWidth:3});
text('read by',1130,430,34,'start',GREY);
arrow([[1690,430],[1700,500],[1700,570]],{strokeWidth:3});
cyl(1550,580,300,200);
text('LEARN_WH',1700,730,40);
text('you run the SQL',1700,830,36,'middle');
text('reads the Stage 7 marts',1740,880,34,'middle',GREY);
text('billed per message, and the warehouse that runs the SQL costs extra',1000,1010,38,'middle');
text('Snowflake CoWork, built on Cortex Analyst, Cortex Search and an agent',1000,1090,36,'middle',GREY);
text('read along: needs a card on a trial',1000,1160,36,'middle',GREY);
signature();
