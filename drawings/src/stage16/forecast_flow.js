// size: 2000x1250
// out: images/stage16/ml_functions/forecast_flow.png
// Reader gets: a view of daily TPCH order totals trains the forecast model ORDERS_FORECAST on LEARN_WH, and calling its FORECAST method for 14 periods gives the 14 rows saved in ORDERS_FORECAST_RESULT.
rect(60,100,500,270,{strokeWidth:2.6});
text('DAILY_ORDER_TOTALS',310,170,38);lines(['view over TPCH ORDERS','columns TS and TOTAL','about 2,400 daily rows'],310,230,34,48,'middle',GREY);
arrow([[570,235],[620,225],[665,235]],{strokeWidth:3.2});
highlight(660,80,580,310);
rect(680,100,540,270,{strokeWidth:2.8});
text('ORDERS_FORECAST',950,170,40);lines(['SNOWFLAKE.ML.FORECAST','trains on LEARN_WH','immutable: drop to retrain'],950,230,34,48,'middle',GREY);
arrow([[1230,235],[1290,225],[1345,235]],{strokeWidth:3.2});
rect(1360,100,580,270,{strokeWidth:2.6});
text('ORDERS_FORECAST_RESULT',1650,170,38);lines(['14 rows','TS, FORECAST,','LOWER_BOUND, UPPER_BOUND'],1650,230,34,48,'middle',GREY);
text('ORDERS_FORECAST!FORECAST(FORECASTING_PERIODS => 14)',1290,440,34,'middle');
line(60,520,1940,516,{strokeWidth:2,strokeDasharray:'12 14'});
// the series: history, then 14 days ahead with a band
line(100,900,1260,900,{strokeWidth:2.6});line(100,600,100,900,{strokeWidth:2.6});
curve([[100,800],[180,740],[260,790],[340,700],[420,760],[500,690],[580,740],[660,680],[740,730],[820,670],[900,720],[980,660],[1060,710],[1140,650]],{strokeWidth:3});
curve([[1140,650],[1180,690],[1220,640],[1260,680],[1300,640],[1340,670],[1380,630]],{stroke:BLUE,strokeWidth:3.4});
curve([[1140,650],[1220,590],[1300,575],[1380,560]],{strokeWidth:2,strokeDasharray:'10 10'});
curve([[1140,650],[1220,710],[1300,725],[1380,740]],{strokeWidth:2,strokeDasharray:'10 10'});
text('1992-01-01',100,955,34,'start',GREY);text('1998-08-02',1140,955,34,'middle',GREY);
text('14 days ahead',1380,820,36,'middle',BLUE);
lines(['at least 12 rows','TS: TIMESTAMP_NTZ','not DATE','unused models cost','storage: DROP them'],1520,620,36,56,'start');
text('the interval is 0.95 by default',100,1060,36,'start',GREY);
signature();
