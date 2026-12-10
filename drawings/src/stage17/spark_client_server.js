// size: 2000x1300
// out: images/stage17/snowpark_connect_for_spark/spark_client_server.png
// Reader gets: PySpark code on your laptop is the client, Snowpark Connect turns each DataFrame step into SQL, your warehouse runs it, and the result is the table ORDERS_BY_STATUS with 5 rows that add up to 99 orders, with no Spark cluster.
const ty=frame(60,100,640,420,'terminal','your laptop');
lines(['spark.table(RAW_ORDERS)','  .groupBy("STATUS")','  .count()','  .saveAsTable(...)'],95,ty+70,34,54,'start');
arrow([[710,300],[770,295],[830,300]],{strokeWidth:3.2});
highlight(830,150,440,300);
rect(850,170,400,260,{strokeWidth:2.8});
text('Snowpark Connect',1050,245,38);lines(['Spark Connect','each step becomes','Snowflake SQL'],1050,305,34,48,'middle',GREY);
arrow([[1260,300],[1320,295],[1380,300]],{strokeWidth:3.2});
rect(1400,170,540,260,{strokeWidth:2.6});
text('your warehouse',1670,255,42);lines(['runs the SQL','you pay its credits','no Spark cluster'],1670,315,34,48,'middle',GREY);
rect(1000,700,420,180,{strokeWidth:2.6});text('RAW_ORDERS',1210,775,42);text('99 rows, only read',1210,830,34,'middle',GREY);
rect(1480,700,460,180,{strokeWidth:2.6});text('ORDERS_BY_STATUS',1710,775,38);text('5 rows, 99 orders',1710,830,34,'middle',GREY);
arrow([[1210,690],[1280,570],[1470,440]],{strokeWidth:3});
arrow([[1700,440],[1740,570],[1710,690]],{strokeWidth:3});
text('read',1150,580,34,'middle',GREY);text('write',1850,580,34,'middle',GREY);
lines(['uv run --script, Python 3.11 or 3.12','your [learn] connection','three-part table names'],60,640,36,56,'start');
text('run it by hand once first: the first run downloads ~80 packages and a JDK',60,980,36,'start',BLUE);
text('Monitoring > Spark, Spark Sessions: each step shows up as a query with a Query Profile',60,1070,36,'start',GREY);
signature();
