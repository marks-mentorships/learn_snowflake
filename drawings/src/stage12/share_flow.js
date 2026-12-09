// size: 2000x1300
// out: images/stage12/secure_sharing/share_flow.png
// Reader gets: a provider puts a secure view of RAW_ORDERS into the share ORDERS_SHARE and the consumer account builds a read-only database from it, with no copy of the data; a plain view is refused by a default share, and this is a read-only example the course never runs.
rect(60,100,940,900,{strokeWidth:2.8,strokeDasharray:'14 12'});
text('provider account',530,170,46);
rect(1060,100,880,900,{strokeWidth:2.8,strokeDasharray:'14 12'});
text('consumer account',1500,170,46);
rect(240,230,580,130,{strokeWidth:2.6});
text('RAW.RAW_ORDERS',530,290,40);
text('99 rows, one copy',530,340,34,'middle',GREY);
arrow([[530,370],[530,400],[530,440]],{strokeWidth:3});
highlight(210,450,640,230);                   // the secure view is what makes it shareable
rect(240,460,580,200,{strokeWidth:2.6});
text('secure view ORDERS_PUBLIC',530,520,38);
text('ID, ORDER_DATE, STATUS',530,580,36,'middle',GREY);
text('USER_ID stays out',530,630,36,'middle',GREY);
arrow([[530,670],[530,720],[530,770]],{strokeWidth:3});
rect(240,780,580,150,{strokeWidth:2.6});
text('share ORDERS_SHARE',530,840,40);
text('GRANT SELECT ... TO SHARE',530,895,34,'middle',GREY);
arrow([[830,855],[940,800],[1150,800]],{stroke:BLUE,strokeWidth:4});
text('ADD ACCOUNTS',1100,700,34,'start',BLUE);
text('no data copied',1000,1065,40,'middle',BLUE);
rect(1200,740,600,200,{strokeWidth:2.6});
text('ORDERS_FROM_PROVIDER',1500,805,38);
text('read-only database',1500,860,36,'middle',GREY);
text('same single copy',1500,910,34,'middle',GREY);
lines(['CREATE DATABASE ... FROM SHARE','GRANT IMPORTED PRIVILEGES','  ON DATABASE ... TO ROLE LEARN_ROLE'],1100,420,34,50,'start');
text('the consumer pays only for the warehouse that queries it',1000,1130,36,'middle',GREY);
text('read-only example: a share needs a second account in the same region',1000,1190,36,'middle',GREY);
signature();
