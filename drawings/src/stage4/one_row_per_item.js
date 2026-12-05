// size: 2000x1150
// out: images/stage4/flatten/one_row_per_item.png
// Reader gets: LATERAL FLATTEN turns order 3's items array into two rows, one per item, and the 40 placed events give 82 item rows.
rect(50,90,760,560);
text('one event, order 3',430,160,42,'middle',GREY);
lines(['"event": "placed",','"items": ['],90,250,38,62);
highlight(100,370,690,190);                    // the array that becomes rows
lines(['  {"sku": "SKU-105",','   "qty": 1, "price": 46.83},'],90,410,36,54);
lines(['  {"sku": "SKU-368", ...}',']'],90,540,36,54);
arrow([[840,370],[960,320],[1080,370]],{stroke:BLUE,strokeWidth:4});
text('LATERAL',960,240,42,'middle',BLUE);
text('FLATTEN',960,290,42,'middle',BLUE);
const cols=['ORDER_ID','SKU','QTY','PRICE'],cx=[1110,1380,1640,1790],cw=[270,260,150,170];
const rows=[['3','SKU-105','1','46.83'],['3','SKU-368','3','73.24']];
rect(1100,190,860,330);
cols.forEach((c,i)=>text(c,cx[i]+cw[i]/2-10,260,36,'middle',GREY));
line(1110,290,1950,286,{strokeWidth:2});
rows.forEach((r,j)=>r.forEach((v,i)=>text(v,cx[i]+cw[i]/2-10,370+j*100,42)));
line(1110,410,1950,412,{strokeWidth:1.6});
text('f.value is one item: f.value:sku',1530,600,38,'middle',GREY);
text('40 placed events  ->  82 item rows',1000,820,46);
text('the 77 events with an empty list drop out',1000,900,40,'middle',GREY);
text('outer => TRUE keeps them: 82 + 77 = 159 rows',1000,970,40,'middle',GREY);
signature();
