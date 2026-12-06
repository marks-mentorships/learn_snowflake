// size: 2000x1050
// out: images/stage5/time_travel_undrop/drop_undrop.png
// Reader gets: DROP TABLE does not delete ORDERS_TT; it moves into Time Travel for the retention period, and UNDROP TABLE brings it back with all 95 rows.
text('live',380,110,46,'middle',GREY);
rect(130,150,500,260);
text('ORDERS_TT',380,250,56);
text('95 rows',380,330,46);
text('dropped_on = NULL',380,470,40,'middle',GREY);
highlight(1330,140,560,290);                   // where a dropped table waits
text('in Time Travel',1610,110,46,'middle',GREY);
rect(1360,150,500,260,{strokeDasharray:'14 12'});
text('ORDERS_TT',1610,250,56);
text('95 rows, still there',1610,330,42);
text('dropped_on is set',1610,470,40,'middle',GREY);
text('for the retention period, 1 day by default',1580,530,36,'middle',GREY);
arrow([[660,220],[1000,140],[1330,220]],{strokeWidth:3.4});
text('DROP TABLE',1000,110,48);
arrow([[1330,360],[1000,450],[660,360]],{stroke:BLUE,strokeWidth:4});
text('UNDROP TABLE',1000,520,48,'middle',BLUE);
rect(130,640,1740,240,{strokeWidth:2.4});
text('SHOW TABLES HISTORY LIKE \'ORDERS_TT\' lists both kinds',1000,720,42);
text('UNDROP fails if a new ORDERS_TT took the name',1000,790,40,'middle',GREY);
text('CREATE OR REPLACE is a drop too',1000,850,40,'middle',GREY);
signature();
