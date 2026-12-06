// size: 2000x1200
// out: images/stage8/row_access/row_filter.png
// Reader gets: ORDERS_BY_STATUS on ORDERS_GOV looks up STATUS_ACCESS with the owner's rights, so LEARN_READER gets only the 67 completed orders while ACCOUNTADMIN still gets all 99; a second mapping row for shipped would make it 80.
text('ORDERS_GOV',330,90,48);
text('99 rows, copy of RAW_ORDERS',330,145,34,'middle',GREY);
const st=[['completed','67'],['shipped','13'],['placed','13'],['returned','4'],['return_pending','2']];
highlight(70,200,520,90);                     // the only status LEARN_READER sees
rect(60,180,540,480,{strokeWidth:2.6});
st.forEach((s,i)=>{text(s[0],100,260+i*85,40,'start');text(s[1],560,260+i*85,40,'end');});
rect(760,180,520,230);
text('ORDERS_BY_STATUS',1020,250,42);
lines(['ON (STATUS)','row access policy'],1020,310,34,46,'middle',GREY);
rect(760,560,520,230,{strokeWidth:2.4});
text('STATUS_ACCESS',1020,620,42);
line(790,650,1250,646,{strokeWidth:2});
text('LEARN_READER   completed',1020,710,36);
text('LEARN_READER has no grant on it',1020,850,34,'middle',GREY);
arrow([[1020,550],[1050,480],[1020,420]],{stroke:BLUE,strokeWidth:4});
text("owner's rights",1080,495,34,'start',BLUE);
arrow([[610,420],[680,380],[750,300]],{strokeWidth:3});
arrow([[1290,260],[1360,230],[1430,250]],{strokeWidth:3});
arrow([[1290,340],[1360,420],[1430,520]],{strokeWidth:3});
rect(1440,180,500,180);
text('ACCOUNTADMIN',1690,245,42);
text('99 rows, 5 statuses',1690,310,38,'middle',GREY);
rect(1440,460,500,180,{strokeWidth:2.6});
text('LEARN_READER',1690,525,42);
text('67 rows, completed',1690,590,38);
text("+ ('LEARN_READER', 'shipped')",1690,760,36,'middle',GREY);
text('80 rows, same policy',1690,815,36,'middle',GREY);
text('the table keeps all 99 rows; each query gets the rows the policy lets through',1000,1010,38);
signature();
