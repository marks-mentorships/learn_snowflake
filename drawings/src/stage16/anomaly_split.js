// size: 2000x1250
// out: images/stage16/ml_functions/anomaly_split.png
// Reader gets: the daily totals are split at 1998-01-01, the days before train ORDERS_ANOMALY with no labels, DETECT_ANOMALIES judges the later days, and the result table ORDER_ANOMALIES has an IS_ANOMALY column.
rect(100,150,1620,100,{strokeWidth:2.6});text('ORDER_TOTALS_TRAIN, before 1998-01-01',910,215,40);
highlight(1700,130,240,140);
rect(1740,150,200,100,{strokeWidth:2.6});text('TEST',1840,215,40);
line(100,330,1940,330,{strokeWidth:3});
[100,1740,1940].forEach(x=>line(x,310,x,350,{strokeWidth:3}));
text('1992-01-01',100,400,34,'start',GREY);text('1998-01-01',1740,400,34,'middle',GREY);text('1998-08-02',1940,455,34,'end',GREY);
text('ORDER_TOTALS_TEST, from 1998-01-01',1940,520,34,'end');arrow([[1840,535],[1830,555],[1830,575]],{strokeWidth:3.2});
rect(60,580,860,330,{strokeWidth:2.8});
text('ORDERS_ANOMALY',490,650,42);lines(['SNOWFLAKE.ML.ANOMALY_DETECTION',"LABEL_COLNAME => ''  (no labels)",'trained on the train view'],490,710,34,48,'middle',GREY);
arrow([[490,460],[470,520],[490,570]],{strokeWidth:3.2});
arrow([[930,725],[1020,715],[1090,725]],{strokeWidth:3.2});
rect(1110,580,830,330,{strokeWidth:2.6});
text('ORDER_ANOMALIES',1525,650,42);lines(['from DETECT_ANOMALIES','TS, Y, FORECAST','LOWER_BOUND, UPPER_BOUND','IS_ANOMALY, PERCENTILE, DISTANCE'],1525,710,34,48,'middle',GREY);
text('the test days must come after the training days',60,1020,38,'start',BLUE);
text('CREATE OR REPLACE: the exercise trains again on each run',60,1085,36,'start',GREY);
text('the catch-up file asks SHOW first, so it trains once',60,1140,36,'start',GREY);
signature();
