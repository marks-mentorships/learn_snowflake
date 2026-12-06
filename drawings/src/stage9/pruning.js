// size: 2000x1350
// out: images/stage9/clustering/pruning.png
// Reader gets: when orders arrive in random date order, every micro-partition covers 1992 to 1998 and a January 1995 filter reads all of them; clustered by O_ORDERDATE, each covers a narrow range and the filter reads only one.
const x0=560, x1=1880, yr=y=>x0+(y-1992)*(x1-x0)/6.6;   // 1992-01 to 1998-08
const axis=y=>{line(x0,y,x1,y,{strokeWidth:2});[1992,1993,1994,1995,1996,1997,1998].forEach(v=>{line(yr(v),y-10,yr(v),y+10,{strokeWidth:2});text(String(v),yr(v),y+45,32,'middle',GREY);});};
const band=(ytop,ybot)=>{line(yr(1995),ytop,yr(1995),ybot,{stroke:BLUE,strokeWidth:2.6,strokeDasharray:'10 10'});line(yr(1995.085),ytop,yr(1995.085),ybot,{stroke:BLUE,strokeWidth:2.6,strokeDasharray:'10 10'});};
text('no clustering key, rows in random date order',1000,70,44);
for(let i=0;i<6;i++){const y=120+i*60;text('mp '+(i+1),x0-40,y+36,32,'end',GREY);rect(yr(1992),y+10,yr(1998.58)-yr(1992),36,{strokeWidth:2.2});}
axis(500);
band(110,490);
text('scans 6 of 6',260,330,40,'middle');
text('sketch: 6 micro-partitions, O_ORDERDATE 1992-01-01 to 1998-08-02',1000,600,34,'middle',GREY);
text('CLUSTER BY (O_ORDERDATE)',1000,710,44);
const rng=[[1992,1993.1],[1993.1,1994.2],[1994.2,1995.3],[1995.3,1996.4],[1996.4,1997.5],[1997.5,1998.58]];
highlight(yr(1994.2)-15,760+2*60+2,yr(1995.3)-yr(1994.2)+30,50);   // the only partition read
rng.forEach(([a,b],i)=>{const y=760+i*60;text('mp '+(i+1),x0-40,y+36,32,'end',GREY);rect(yr(a),y+10,yr(b)-yr(a),36,{strokeWidth:2.2});});
axis(1140);
band(750,1130);
text('scans 1 of 6',260,970,40,'middle');
text('WHERE O_ORDERDATE BETWEEN 1995-01-01 AND 1995-01-31',1000,1250,36,'middle',BLUE);
signature();
