// size: 2000x1300
// out: images/stage13/cortex_search/search_service.png
// Reader gets: a Cortex Search service builds and refreshes its own index over full_name from DBT_PROD.CUSTOMER_ORDERS on LEARN_WH, a SEARCH_PREVIEW call for "Micheal" returns matching rows, and the service bills for serving and storage even when nobody searches.
rect(60,110,540,230,{strokeWidth:2.6});
text('CUSTOMER_ORDERS',330,175,42);
text('in DBT_PROD',330,235,34,'middle',GREY);
text('customer_id, full_name',330,295,34,'middle',GREY);
arrow([[610,225],[690,210],[770,225]],{strokeWidth:3.2});
highlight(780,90,720,290);
rect(800,110,680,250,{strokeWidth:2.8});
text('CUSTOMER_SEARCH',1140,170,42);
lines(['ON full_name','WAREHOUSE = LEARN_WH',"TARGET_LAG = '1 day'"],1140,225,36,46,'middle',GREY);
arrow([[1490,235],[1570,225],[1640,235]],{strokeWidth:3.2});
cyl(1650,120,290,230);
text('index',1795,280,42);
text('keeps itself current',1140,415,36,'middle',GREY);
line(60,500,1940,496,{strokeWidth:2,strokeDasharray:'12 14'});
text('"Micheal"',330,610,44);
arrow([[330,640],[330,690],[330,730]],{strokeWidth:3});
rect(60,740,540,130,{strokeWidth:2.6});
text('SEARCH_PREVIEW',330,818,40);
arrow([[610,805],[720,800],[820,805]],{stroke:BLUE,strokeWidth:4});
rect(830,740,560,130,{strokeWidth:2.6});
text('customer_id, full_name',1110,818,38);
text('keyword and meaning together, up to limit rows',1110,920,34,'middle',GREY);
text('for testing only: an app uses the REST or Python API',1110,975,34,'middle',GREY);
text('what it bills',1700,590,44);
lines(['warehouse, each refresh','embedding, per token','serving, per GB per month','storage'],1450,650,36,56,'start');
highlight(1430,718,520,62);
text('serving bills even when nobody searches',1940,1060,36,'end');
text('stop it: SUSPEND SERVING, or drop the service',1940,1115,34,'end',GREY);
signature();
