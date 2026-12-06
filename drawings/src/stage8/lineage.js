// size: 2000x1200
// out: images/stage8/data_quality_lineage/lineage.png
// Reader gets: a view on RAW_ORDERS shows up in OBJECT_DEPENDENCIES, but ORDERS_GOV, a CREATE TABLE AS SELECT copy, only shows up in ACCESS_HISTORY; both views lag up to 3 hours, and DMFs are not on trial accounts.
rect(720,90,560,150);
text('RAW.RAW_ORDERS',1000,165,44);
text('99 rows',1000,215,34,'middle',GREY);
rect(120,500,620,150);
text('DBT_DEV.STG_ORDERS',430,570,42);
text('a view on RAW_ORDERS',430,620,34,'middle',GREY);
arrow([[760,250],[620,340],[480,490]],{strokeWidth:3});
text('references',560,330,36,'end');
highlight(1240,480,660,190);                  // copied data is not a dependency
rect(1260,500,620,150);
text('WORK.ORDERS_GOV',1570,570,42);
text('CREATE TABLE ... AS SELECT',1570,620,34,'middle',GREY);
arrow([[1240,250],[1380,340],[1520,490]],{strokeWidth:3});
text('copies the data',1440,330,36,'start');
rect(120,760,620,170,{strokeWidth:2.4});
text('OBJECT_DEPENDENCIES',430,825,40);
text('lists STG_ORDERS',430,880,36,'middle',GREY);
rect(1260,760,620,170,{strokeWidth:2.4});
text('ACCESS_HISTORY',1570,825,40);
text('OBJECTS_MODIFIED: the copy',1570,880,36,'middle',GREY);
line(430,660,430,750,{strokeWidth:2.4,strokeDasharray:'10 10'});
line(1840,660,1840,750,{strokeWidth:2.4,strokeDasharray:'10 10'});
text('not in OBJECT_DEPENDENCIES',1570,720,32,'middle',BLUE);
text('SNOWFLAKE.ACCOUNT_USAGE, up to 3 hours late',1000,1020,38);
rect(780,330,440,120,{strokeWidth:2.2,strokeDasharray:'8 10'});
text('data metric functions',1000,380,34,'middle',GREY);
text('not on trial accounts',1000,425,34,'middle',GREY);
signature();
