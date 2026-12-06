// size: 2000x1250
// out: images/stage10/snowpark/lazy_dataframe.png
// Reader gets: session.table and group_by().agg() only describe a query; save_as_table is the action that sends one SQL statement to the warehouse, which writes PAYMENT_TOTALS with 4 rows, credit_card 87100, inside BUILD_PAYMENT_TOTALS.
const step=(y,code,note,o)=>{rect(60,y,1080,130,o);text(code,100,y+80,38,'start');text(note,1180,y+80,36,'start',GREY);};
text('BUILD_PAYMENT_TOTALS(), CALL runs the handler',600,80,40);
step(130,'session.table("...RAW_PAYMENTS")','no SQL yet');
arrow([[600,270],[625,300],[600,330]],{strokeWidth:2.6});
step(340,'.group_by("PAYMENT_METHOD").agg(sum_)','no SQL yet');
arrow([[600,480],[625,510],[600,540]],{strokeWidth:2.6});
highlight(40,535,1120,170);                   // the action
step(550,'.write.save_as_table(..., "overwrite")','the action: one SQL',{strokeWidth:3.4});
cyl(220,820,400,240);
text('LEARN_WH',420,960,42);
arrow([[600,700],[640,760],[600,820]],{stroke:BLUE,strokeWidth:4});
arrow([[640,940],[800,900],[960,930]],{strokeWidth:3});
rect(980,800,900,300,{strokeWidth:2.6});
text('PAYMENT_TOTALS, 4 rows',1430,860,42);
line(1010,885,1850,881,{strokeWidth:2});
const t=[['credit_card','87100'],['bank_transfer','41100'],['gift_card','20500'],['coupon','18500']];
t.forEach((r,i)=>{text(r[0],1040,940+i*46,36,'start');text(r[1],1820,940+i*46,36,'end');});
signature();
