// size: 2000x1150
// out: images/stage5/time_travel/restore_timeline.png
// Reader gets: the DELETE of the 4 returned orders makes a new version of ORDERS_TT, and BEFORE(STATEMENT => $del_qid) reads the version just before it, so ORDERS_RESTORED gets all 99 rows back.
const ty=380, xs=[330,1000,1640];
highlight(330,ty-40,660,80);                   // the version before the DELETE
arrow([[100,ty],[1000,ty+4],[1920,ty]],{strokeWidth:2.6});
text('time',1930,ty+60,36,'end',GREY);
xs.forEach(x=>line(x,ty-30,x,ty+30,{strokeWidth:3}));
text('CREATE OR REPLACE',xs[0],170,42);
text('copy of RAW_ORDERS',xs[0],230,36,'middle',GREY);
text('DELETE 4 returned',xs[1],170,42);
text('SET del_qid = LAST_QUERY_ID()',xs[1],230,36,'middle',GREY);
text('CREATE ORDERS_RESTORED',xs[2],170,42);
text('from the old version',xs[2],230,36,'middle',GREY);
const box=(x,name,n)=>{rect(x-190,470,380,180);text(name,x,545,42);text(n,x,610,46);};
box(xs[0],'ORDERS_TT','99 rows');
box(xs[1],'ORDERS_TT','95 rows');
rect(xs[2]-230,470,460,180);text('ORDERS_RESTORED',xs[2],545,42);text('99 rows',xs[2],610,46);
arrow([[xs[2]-40,670],[1000,820],[xs[0]+60,670]],{stroke:BLUE,strokeWidth:4});
text('BEFORE(STATEMENT => $del_qid)',1000,890,46,'middle',BLUE);
text('AT(STATEMENT => $del_qid) includes the DELETE: 95 rows',1000,1000,38,'middle',GREY);
signature();
