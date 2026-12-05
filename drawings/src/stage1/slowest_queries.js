// size: 2000x1150
// out: images/stage1/query_history/slowest_queries.png
// Reader gets: QUERY_HISTORY sorted by TOTAL_ELAPSED_TIME descending puts the slowest query first, and the time is in milliseconds.
text('ORDER BY total_elapsed_time DESC',100,110,46,'start');
const cols=[['QUERY_ID',100],['WAREHOUSE_NAME',580],['TOTAL_ELAPSED_TIME',1060]];
const rows=[['01b8...a1f2','LEARN_WH_LOAD','48210'],['01b8...07c4','LEARN_WH','12940'],['01b8...9e3d','LEARN_WH','3105'],['01b8...5b20','NULL','41']];
const y0=200,rh=130,xr=1560;
highlight(80,y0+rh+5,xr-90,rh-10);              // the slowest query
rect(70,y0,xr-70,rh*(rows.length+1));
cols.forEach(([c,x])=>text(c,x,y0+85,40,'start'));
for(let i=1;i<=rows.length;i++)line(70,y0+i*rh,xr,y0+i*rh+2,{strokeWidth:2});
[550,1030].forEach(x=>line(x,y0,x+2,y0+rh*(rows.length+1),{strokeWidth:2}));
rows.forEach((r,i)=>r.forEach((v,j)=>text(v,cols[j][1],y0+(i+1)*rh+85,44,'start',i===3?GREY:INK)));
arrow([[1700,y0+rh+70],[1620,y0+rh+40],[1380,y0+rh+65]],{stroke:BLUE,strokeWidth:3});
text('48210 ms',1640,y0+rh+150,48,'start',BLUE);
text('= 48.2 s',1640,y0+rh+215,48,'start',BLUE);
text('CREATE or ALTER, no warehouse:',100,920,40,'start',GREY);
text('filter these out',100,980,40,'start',GREY);
arrow([[420,885],[540,880],[650,858]],{strokeWidth:2.2});
signature();
