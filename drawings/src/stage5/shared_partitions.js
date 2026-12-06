// size: 2000x1150
// out: images/stage5/zero_copy_clone/shared_partitions.png
// Reader gets: a clone starts by pointing at the same micro-partitions as RAW, so it copies no data; the DELETE on RAW_DEV writes new micro-partitions that only the clone sees, leaving 89 rows in RAW_DEV and 99 in RAW.
text('after CLONE',480,100,50);
text('no data copied',480,160,38,'middle',GREY);
rect(90,220,360,140);text('RAW',270,280,42);text('RAW_ORDERS',270,330,36,'middle',GREY);
rect(510,220,360,140);text('RAW_DEV',690,280,42);text('RAW_ORDERS',690,330,36,'middle',GREY);
rect(280,560,400,160,{strokeWidth:2.6});text('micro-partitions',480,625,40);text('99 rows',480,685,42);
arrow([[270,370],[300,460],[400,550]],{strokeWidth:2.6});
arrow([[690,370],[660,460],[560,550]],{strokeWidth:2.6});
text('both read the same files',480,800,38,'middle',GREY);
line(1000,70,995,860,{strokeWidth:2,strokeDasharray:'10 14'});
text('after the DELETE on RAW_DEV',1500,100,50);
text('DELETE ... WHERE ID <= 10',1500,160,38,'middle',GREY);
highlight(1500,540,460,200);                   // written only for the clone
rect(1090,220,360,140);text('RAW',1270,280,42);text('RAW_ORDERS',1270,330,36,'middle',GREY);
rect(1550,220,360,140);text('RAW_DEV',1730,280,42);text('RAW_ORDERS',1730,330,36,'middle',GREY);
rect(1050,560,440,160,{strokeWidth:2.6});text('old micro-partitions',1270,625,38);text('99 rows',1270,685,42);
rect(1520,560,420,160,{strokeWidth:2.6});text('new micro-partitions',1730,625,38);text('89 rows',1730,685,42);
arrow([[1270,370],[1290,460],[1270,550]],{strokeWidth:2.6});
arrow([[1730,370],[1760,460],[1740,550]],{stroke:BLUE,strokeWidth:4});
text('only the clone sees these',1700,800,38,'middle',BLUE);
text('extra storage only for micro-partitions that are new on either side',1000,960,40);
signature();
