// size: 2000x1300
// out: images/stage11/snowflake_dashboards/orders_dash.png
// Reader gets: the three chart and table tiles of orders.dash name datasources by id, the "datasources" object is empty in the exercise file and you write its three SQL entries, which read DBT_PROD.ORDERS (99 rows) and DBT_PROD.CUSTOMER_ORDERS (100 rows).
text('orders.dash, tab Overview',620,80,44);
text('tiles',310,160,40,'middle',GREY);
text('datasources',980,160,40,'middle',GREY);
text('Stage 7 marts',1680,160,40,'middle',GREY);
const ty=[220,420,620,820];
const tiles=[['header','text'],['kpi-orders','chart, scorecard'],['orders-by-month','chart, line'],['orders-by-status','table']];
tiles.forEach(([a,b],i)=>{rect(60,ty[i],500,150,{strokeWidth:2.6});text(a,310,ty[i]+68,40);text(b,310,ty[i]+118,36,'middle',GREY);});
text('no datasource',980,ty[0]+90,36,'middle',GREY);
highlight(680,ty[1]-20,640,ty[3]-ty[1]+190);  // the three entries you write
const ds=[['ds-kpi-orders','ORDERS = 99'],['ds-orders-by-month','29, 27, 35, 8 orders'],['ds-orders-by-status','completed: 67, 48 customers']];
ds.forEach(([a,b],i)=>{const y=ty[i+1];rect(700,y,600,150,{strokeWidth:2.6});text(a,1000,y+68,40);text(b,1000,y+118,34,'middle',GREY);
  arrow([[570,y+75],[630,y+75],[690,y+75]],{strokeWidth:2.8});});
rect(1440,400,500,170,{strokeWidth:2.6});
text('ORDERS',1690,470,44);
text('DBT_PROD, 99 rows',1690,530,36,'middle',GREY);
rect(1440,800,500,170,{strokeWidth:2.6});
text('CUSTOMER_ORDERS',1690,870,44);
text('DBT_PROD, 100 rows',1690,930,36,'middle',GREY);
arrow([[1310,ty[1]+75],[1370,ty[1]+75],[1430,460]],{strokeWidth:2.8});
arrow([[1310,ty[2]+75],[1370,ty[2]+30],[1430,520]],{strokeWidth:2.8});
arrow([[1310,ty[3]+40],[1380,700],[1430,560]],{strokeWidth:2.8});
arrow([[1310,ty[3]+110],[1370,ty[3]+110],[1430,880]],{strokeWidth:2.8});
text('join on CUSTOMER_ID',1380,1040,34,'middle',GREY);
text('the exercise file has "datasources": {}, you write the three entries',1000,1130,40,'middle',BLUE);
text('type sql, columns, sql: the check runs each query on its own',1000,1200,36,'middle',GREY);
signature();
