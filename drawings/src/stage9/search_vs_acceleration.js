// size: 2000x1250
// out: images/stage9/search_and_acceleration/search_vs_acceleration.png
// Reader gets: search optimization builds a search access path once so WHERE O_CUSTKEY = 60001 skips most micro-partitions, then costs only storage on an unchanging table and cannot be suspended; query acceleration is only estimated on a LINEITEM scan, never enabled.
text('search optimization',500,80,48);
text('ORDERS_SAMPLE, EQUALITY(O_CUSTKEY)',500,135,34,'middle',GREY);
rect(120,190,760,110);
text('WHERE O_CUSTKEY = 60001',500,262,42);
arrow([[500,310],[530,350],[500,390]],{strokeWidth:2.6});
text('search access path',560,370,34,'start',GREY);
const mx=150,mw=96;
highlight(mx+3*(mw+24)-12,410,mw+24,150);      // the only micro-partitions read
for(let i=0;i<6;i++){rect(mx+i*(mw+24),420,mw,130,{strokeWidth:2.2,strokeDasharray:(i===3?undefined:'8 10')});}
text('skipped',350,610,34,'middle',GREY);
text('read',mx+3*(mw+24)+mw/2,610,34,'middle');
lines(['added only when search_optimization = OFF','build once, serverless','then storage only: the table never changes','cannot be suspended, only dropped'],140,720,34,60,'start');
line(1000,70,995,1080,{strokeWidth:2,strokeDasharray:'10 14'});
text('query acceleration',1500,80,48);
text('LINEITEM, 6,001,215 rows',1500,135,34,'middle',GREY);
rect(1060,190,880,110);
text('SYSTEM$ESTIMATE_QUERY_ACCELERATION',1500,262,34);
arrow([[1500,310],[1530,350],[1500,390]],{strokeWidth:2.6});
rect(1160,410,680,170,{strokeWidth:2.6});
lines(["status: 'ineligible'","NO_LARGE_ENOUGH_SCAN"],1500,480,38,60,'middle');
text('often, on an X-Small warehouse',1500,640,34,'middle',GREY);
text('ENABLE_QUERY_ACCELERATION',1500,780,38);
text('never set on LEARN_WH',1500,840,38,'middle',BLUE);
ell(1500,800,820,190,{stroke:BLUE,strokeWidth:3});
text('estimate only, nothing to switch off',1500,980,36,'middle',GREY);
signature();
