// size: 2000x1250
// out: images/stage6/dynamic_tables/dt_lag.png
// Reader gets: a dynamic table is a SELECT plus a target lag; CUSTOMER_ORDER_COUNTS keeps 62 rows from 99 orders, and CUSTOMER_SCD2 turns customer 1's three emails into versions where only the last has no VALID_TO.
rect(80,140,400,200);
text('RAW_ORDERS',280,220,46);
text('99 rows',280,290,42);
arrow([[500,240],[640,200],[780,240]],{strokeWidth:3});
text('refresh',640,160,38,'middle',GREY);
rect(800,110,560,260,{strokeWidth:2.6});
text('SELECT USER_ID, COUNT(*)',1080,190,38);
text("TARGET_LAG = '1 hour'",1080,260,40,'middle',BLUE);
text('WAREHOUSE = LEARN_WH',1080,320,36,'middle',GREY);
arrow([[1380,240],[1450,200],[1520,240]],{strokeWidth:3});
rect(1540,140,400,200);
text('CUSTOMER_',1740,205,40);
text('ORDER_COUNTS',1740,255,40);
text('62 rows',1740,315,40);
text('then ALTER DYNAMIC TABLE ... SUSPEND: no refreshes, still answers queries',1000,450,38,'middle',GREY);
line(80,520,1920,516,{strokeWidth:2,strokeDasharray:'10 14'});
text('CUSTOMER_SCD2, customer 1',1000,610,46);
const cx=[100,700,1110,1520], hdr=['EMAIL','VALID_FROM','VALID_TO','IS_CURRENT'];
const rows=[['michael@old.example.com','2018-01-01','2018-02-10','FALSE'],['michael@work.example.com','2018-02-10','2018-03-20','FALSE'],['michael@new.example.com','2018-03-20','NULL','TRUE']];
const ry=i=>800+i*95;
highlight(80,ry(2)-62,1840,88);                // the current version
hdr.forEach((h,i)=>text(h,cx[i],700,36,'start',GREY));
line(80,725,1920,721,{strokeWidth:2});
rows.forEach((r,i)=>r.forEach((v,j)=>text(v,cx[j],ry(i),38,'start')));
text('LEAD(CHANGED_AT): 8 rows for 5 customers, 5 current',1000,1140,40);
signature();
