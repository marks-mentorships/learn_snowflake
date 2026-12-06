// size: 2000x1150
// out: images/stage9/clustering/suspend_recluster.png
// Reader gets: setting the key turns Automatic Clustering on, which spends serverless credits, so the exercise sets O_ORDERDATE only when cluster_by is missing and runs SUSPEND RECLUSTER after it on every run, leaving automatic_clustering OFF.
rect(40,140,520,200);
text('SHOW TABLES',300,210,44);
lines(["cluster_by =","'LINEAR(O_ORDERDATE)' ?"],300,265,34,46,'middle',GREY);
rect(690,140,660,200,{strokeWidth:2.6});
text('CLUSTER BY (O_ORDERDATE)',1020,210,40);
text('only when the key is missing',1020,270,34,'middle',GREY);
arrow([[570,220],[620,190],[680,220]],{strokeWidth:3});
text('missing',625,165,34);
rect(1480,140,460,200);
text('automatic_clustering',1710,210,40);
text('ON',1710,280,48);
arrow([[1360,220],[1420,190],[1470,220]],{strokeWidth:3});
lines(['serverless credits,','outside resource monitors'],1730,400,34,44,'middle',GREY);
highlight(1440,560,520,240);                  // the state every run ends in
rect(1460,580,480,200,{strokeWidth:2.6});
text('automatic_clustering',1700,650,40);
text('OFF',1700,720,48);
rect(740,580,560,200);
text('SUSPEND RECLUSTER',1020,665,42);
text('every run, after the block',1020,720,34,'middle',GREY);
arrow([[1500,350],[1430,480],[1310,600]],{stroke:BLUE,strokeWidth:4});
arrow([[1310,680],[1385,650],[1450,680]],{strokeWidth:3});
arrow([[320,350],[360,520],[730,670]],{strokeWidth:3});
text('key already set: skip',150,650,36,'start');
text('changing the key, even only to LINEAR(...), turns clustering back on',1000,940,38);
text('ORDERS_SAMPLE: 1,500,000 rows, far below the size where a key pays off',1000,1010,34,'middle',GREY);
signature();
