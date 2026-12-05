// size: 2000x1200
// out: images/stage4/latest_status/latest_status.png
// Reader gets: ROW_NUMBER numbers each order's events from newest to oldest, and QUALIFY keeps only RN = 1, so order 1 ends completed, order 7 ends shipped, and the view has 40 rows.
const cx=[90,330,660,1040],hdr=['ORDER_ID','EVENT','AT','RN'];
const ev=[[1,'placed','2018-11-24 04:03',3],[1,'shipped','2018-11-28 00:50',2],[1,'completed','2018-12-01 03:55',1],
          [7,'placed','2018-04-19 20:39',2],[7,'shipped','2018-04-22 22:55',1]];
const y0=200,dy=95,rowY=i=>y0+i*dy+(i>=3?40:0);
highlight(70,rowY(2)-62,1060,86);              // kept: newest event of order 1
highlight(70,rowY(4)-62,1060,86);              // kept: newest event of order 7
hdr.forEach((h,i)=>text(h,cx[i],110,38,'start',GREY));
line(70,140,1150,136,{strokeWidth:2});
ev.forEach((r,i)=>{const y=rowY(i);r.forEach((v,j)=>text(String(v),cx[j]+(j==3?20:0),y,40,'start',r[3]==1?INK:GREY));});
line(70,rowY(2)+50,1150,rowY(2)+46,{strokeWidth:1.6,strokeDasharray:'10 10'});
text('PARTITION BY ORDER_ID  ORDER BY AT DESC',600,rowY(4)+110,38,'middle',GREY);
arrow([[1180,520],[1300,470],[1420,520]],{stroke:BLUE,strokeWidth:4});
text('QUALIFY',1300,400,44,'middle',BLUE);
text('RN = 1',1300,450,44,'middle',BLUE);
rect(1450,280,500,330);
text('LATEST_ORDER_STATUS',1700,340,36,'middle',GREY);
line(1470,370,1930,366,{strokeWidth:2});
text('1   completed',1500,450,42,'start');
text('7   shipped',1500,540,42,'start');
text('117 events  ->  40 rows, one per order',1000,920,46);
text('17 completed, 12 shipped, 11 returned',1000,1000,42,'middle',GREY);
signature();
