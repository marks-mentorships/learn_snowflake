// size: 2000x1100
// out: images/stage5/fail_safe/lifecycle.png
// Reader gets: changed data in a permanent table passes through Time Travel and then a fixed 7-day Fail-safe that only Snowflake can read, while a transient table with retention 0 skips both.
text('permanent: ORDERS_RESTORED, retention 7',90,110,44,'start');
const y1=170,h=170,b=[90,520,1010,1500,1910];
highlight(b[2]+10,y1-15,b[3]-b[2]-20,h+30);    // the layer you cannot touch
rect(b[0],y1,b[1]-b[0],h);text('current data',(b[0]+b[1])/2,y1+100,44);
rect(b[1],y1,b[2]-b[1],h);text('Time Travel',(b[1]+b[2])/2,y1+80,46);text('7 days',(b[1]+b[2])/2,y1+135,40,'middle',GREY);
rect(b[2],y1,b[3]-b[2],h);text('Fail-safe',(b[2]+b[3])/2,y1+80,46);text('7 days, fixed',(b[2]+b[3])/2,y1+135,40,'middle',GREY);
text('gone',(b[3]+b[4])/2,y1+100,46);
text('the live table',(b[0]+b[1])/2,y1+h+65,36,'middle',GREY);
text('you: AT, BEFORE, UNDROP',(b[1]+b[2])/2,y1+h+65,36,'middle',GREY);
text('Snowflake Support only',(b[2]+b[3])/2,y1+h+65,36,'middle',GREY);
text('storage is billed through both',(b[1]+b[3])/2,y1+h+130,38);
text('transient: SCRATCH, retention 0',90,640,44,'start');
const y2=700;
rect(b[0],y2,b[1]-b[0],h);text('current data',(b[0]+b[1])/2,y2+100,44);
line(b[1]+40,y2+h/2,b[3]-40,y2+h/2+4,{strokeWidth:2,strokeDasharray:'10 14'});
text('no Time Travel, no Fail-safe',(b[1]+b[3])/2,y2+60,40,'middle',GREY);
arrow([[b[1]+30,y2+150],[1250,y2+200],[b[3]+120,y2+120]],{stroke:BLUE,strokeWidth:4});
text('gone',(b[3]+b[4])/2,y2+100,46,'middle',BLUE);
text('gone at once: nobody can get it back',(b[1]+b[3])/2,y2+h+110,38,'middle',GREY);
signature();
