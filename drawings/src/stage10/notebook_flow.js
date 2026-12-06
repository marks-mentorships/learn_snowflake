// size: 2000x1250
// out: images/stage10/notebooks/notebook_flow.png
// Reader gets: the graded step puts explore_orders.ipynb into COURSE_WS under notebooks/ with ADD LIVE VERSION, PUT and COMMIT; running it is optional and needs a notebook service on the container runtime, which may not start on a trial, while its SQL runs on LEARN_WH.
rect(60,120,560,170);
text('explore_orders.ipynb',340,195,40);
text('exercises/stage10/',340,250,34,'middle',GREY);
highlight(1020,100,920,210);                  // the graded part
rect(1040,120,880,170,{strokeWidth:2.6});
text('COURSE_WS',1480,190,44);
text('notebooks/explore_orders.ipynb',1480,250,36);
arrow([[630,205],[820,160],[1030,205]],{strokeWidth:3.4});
lines(['ADD LIVE VERSION','PUT','COMMIT'],825,250,32,40,'middle',GREY);
text('graded: the file is in the workspace',1480,370,36,'middle',BLUE);
line(60,450,1940,446,{strokeWidth:2,strokeDasharray:'12 14'});
text('optional, ungraded: run it in Snowsight',1000,530,40);
rect(60,610,680,300,{strokeWidth:2.4,strokeDasharray:'14 12'});
text('notebook service',400,680,42);
lines(['container runtime, Python kernel','SYSTEM_COMPUTE_POOL_CPU','may not start on a trial'],400,740,34,52,'middle',GREY);
rect(60,960,680,150,{strokeWidth:2.4});
text('query warehouse LEARN_WH',400,1030,38);
text('runs the SQL and DataFrames',400,1080,32,'middle',GREY);
const bars=[['completed',67],['shipped',13],['placed',13],['returned',4],['return_pending',2]];
const bx=900, by=1080, bw=170, sc=6.4;
bars.forEach(([n,v],i)=>{const x=bx+i*(bw+40);rect(x,by-v*sc,bw,v*sc,{strokeWidth:2.4});text(String(v),x+bw/2,by-v*sc-20,36);text(n,x+bw/2,by+50,30,'middle',GREY);});
line(bx-20,by,bx+5*(bw+40),by,{strokeWidth:2.4});
arrow([[750,760],[820,740],[880,800]],{strokeWidth:2.6});
text('orders per status',1500,610,36);
signature();
