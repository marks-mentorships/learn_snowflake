// size: 2000x1150
// out: images/stage6/streams/stream_rows.png
// Reader gets: ORDERS_STREAM only keeps an offset; after it, 3 inserts and one update of order 1 come back as 5 rows, with the update as a DELETE and INSERT pair marked ISUPDATE.
text('ORDERS_SRC history',340,100,46);
const hx=70, bw=540, hy=[200,330,500,630];
rect(hx,hy[0]-55,bw,90,{strokeWidth:2.4});text('CREATE OR REPLACE: 99 rows',hx+bw/2,hy[0]+5,34);
rect(hx,hy[2]-55,bw,90,{strokeWidth:2.4});text('INSERT 1001, 1002, 1003',hx+bw/2,hy[2]+5,34);
rect(hx,hy[3]-55,bw,90,{strokeWidth:2.4});text('UPDATE ID 1: completed',hx+bw/2,hy[3]+5,34);
line(hx-30,hy[1]+20,hx+bw+30,hy[1]+16,{stroke:BLUE,strokeWidth:4});
text('offset',hx+bw/2,hy[1]+5,40,'middle',BLUE);
text('ORDERS_STREAM is a bookmark',hx+bw/2,hy[1]+75,34,'middle',GREY);
curve([[650,hy[2]-60],[690,(hy[2]+hy[3])/2],[650,hy[3]+40]],{strokeWidth:2.6});
arrow([[700,(hy[2]+hy[3])/2],[780,(hy[2]+hy[3])/2-30],[870,(hy[2]+hy[3])/2-80]],{strokeWidth:2.8});
text('after the offset',670,hy[3]+110,36,'middle',GREY);
const cx=[920,1060,1290,1550], hdr=['ID','STATUS','ACTION','ISUPDATE'];
const rows=[[1,'returned','DELETE','TRUE'],[1,'completed','INSERT','TRUE'],[1001,'placed','INSERT','FALSE'],[1002,'placed','INSERT','FALSE'],[1003,'placed','INSERT','FALSE']];
const ry=i=>310+i*90;
highlight(900,ry(0)-60,1020,180);              // an UPDATE arrives as a pair
text('SELECT * FROM ORDERS_STREAM',1400,150,40);
hdr.forEach((h,i)=>text(h,cx[i],230,36,'start',GREY));
line(900,255,1900,251,{strokeWidth:2});
rows.forEach((r,i)=>r.forEach((v,j)=>text(String(v),cx[j],ry(i),38,'start')));
lines(['update','pair'],1820,ry(0)+5,36,44,'middle');
text('3 inserts + 2 update rows = 5',1400,ry(4)+110,38,'middle',GREY);
text('a SELECT leaves the offset alone; a committed MERGE moves it',1000,1030,40);
signature();
