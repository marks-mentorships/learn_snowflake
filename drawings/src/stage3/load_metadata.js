// size: 2000x1150
// out: images/stage3/copy_into/load_metadata.png
// Reader gets: RAW_ORDERS remembers which files it loaded for 64 days, so a second COPY of raw_orders.csv.gz loads 0 rows instead of doubling the table.
const row=(y,label,status,rows)=>{text(label,60,y+70,44,'start');
  rect(400,y,440,110,{strokeWidth:2.6});text('raw_orders.csv.gz',620,y+68,38);
  arrow([[860,y+55],[930,y+35],[1000,y+55]],{strokeWidth:3});
  rect(1020,y,400,110,{strokeWidth:2.6});text('RAW_ORDERS',1220,y+68,40);
  text(status,1470,y+50,40,'start');text(rows,1470,y+100,40,'start',GREY);};
row(110,'1st COPY','LOADED','rows_loaded 99');
highlight(1440,370,440,140);                   // the re-run loads nothing
row(380,'2nd COPY','skipped','rows_loaded 0');
rect(1020,640,400,200,{strokeWidth:2.4});
text('load metadata',1220,710,40);
text('raw_orders.csv.gz',1220,770,36,'middle',GREY);
text('kept 64 days',1220,820,36,'middle',GREY);
arrow([[1180,630],[1140,560],[1180,500]],{stroke:BLUE,strokeWidth:4});
text('already loaded',1120,580,40,'end',BLUE);
text('to load it again on purpose:',60,950,42,'start');
text('CREATE OR REPLACE TABLE or TRUNCATE TABLE, then COPY',60,1020,38,'start',GREY);
text('FORCE = TRUE on a full table duplicates rows',60,1080,38,'start',GREY);
signature();
