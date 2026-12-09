// size: 2000x1420
// out: images/stage12/iceberg_tables/iceberg_orders.png
// Reader gets: ORDERS_ICEBERG uses Snowflake as its catalog, which points to a metadata file, which lists the Parquet data files holding the 99 copied orders in Snowflake storage, and another engine such as Spark, Trino or DuckDB reads the same files by signing in through Horizon Catalog.
rect(40,100,1280,1260,{strokeWidth:2.8,strokeDasharray:'14 12'});
text('your Snowflake account',680,165,44);
rect(80,220,600,150,{strokeWidth:2.6});
text('WORK.ORDERS_ICEBERG',380,285,40);
text("CATALOG = 'SNOWFLAKE'",380,340,34,'middle',GREY);
arrow([[380,380],[380,410],[380,440]],{strokeWidth:3});
rect(80,450,600,150,{strokeWidth:2.6});
text('Snowflake catalog',380,515,40);
text('points to the current metadata file',380,570,34,'middle',GREY);
arrow([[380,610],[380,640],[380,670]],{strokeWidth:3});
rect(80,680,600,170,{strokeWidth:2.6});
text('metadata files',380,745,40);
text('schema, snapshots, data file list',380,800,34,'middle',GREY);
arrow([[380,860],[380,890],[380,920]],{strokeWidth:3});
cyl(100,930,560,290);
text('Parquet data files',380,1125,40);
text('99 rows',380,1170,36,'middle',GREY);
lines(['copy of RAW_ORDERS','in SNOWFLAKE_MANAGED storage'],380,1265,36,48,'middle',GREY);
highlight(790,380,500,200);                   // the door for other engines
rect(800,390,480,180,{strokeWidth:2.6});
text('Horizon Catalog',1040,460,42);
text('Iceberg REST catalog API',1040,515,34,'middle',GREY);
arrow([[790,480],[740,500],[690,520]],{strokeWidth:3});
rect(1440,390,500,180,{strokeWidth:2.6});
text('another engine',1690,460,42);
text('Spark, Trino, DuckDB',1690,515,36,'middle',GREY);
arrow([[1430,480],[1380,500],[1290,490]],{strokeWidth:3});
lines(['signs in as a role with','SELECT on the table,','USAGE on the schema'],1690,640,34,46,'middle',GREY);
arrow([[1040,590],[1000,780],[700,1000]],{strokeWidth:3});
lines(['short-lived','storage','credentials'],1090,720,34,45,'start',GREY);
arrow([[1840,780],[1700,1130],[680,1140]],{stroke:BLUE,strokeWidth:4});
text('reads the Parquet files itself',1030,1085,36,'middle',BLUE);
signature();
