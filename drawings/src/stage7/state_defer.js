// size: 2000x1200
// out: images/stage7/dbt_ci_clone/state_defer.png
// Reader gets: when stg_orders changes, state:modified+ selects it and the three marts that read it, and --defer points the unselected stg_customers at DBT_PROD instead of building it in DBT_CI.
const sx=140, mx=1100, bw=440, bh=110;
const S={stg_customers:220,stg_orders:470,stg_payments:720}, M={customer_orders:220,customer_order_counts_dt:470,orders:720};
highlight(sx-30,S.stg_orders-30,bw+60,bh+60);  // the changed model
add(rc.polygon([[100,430],[640,430],[1050,180],[1720,180],[1720,860],[1050,860],[640,680],[100,680]],O({strokeWidth:2.4,strokeDasharray:'14 12'})));
Object.entries(S).forEach(([n,y])=>{rect(sx,y,bw,bh,{strokeWidth:n=='stg_orders'?3.4:2.4});text(n,sx+bw/2,y+68,40,'middle',n=='stg_orders'?INK:GREY);});
Object.entries(M).forEach(([n,y])=>{rect(mx,y,bw+120,bh,{strokeWidth:2.6});text(n,mx+(bw+120)/2,y+68,40);});
text('modified',sx+bw/2,S.stg_orders+bh+50,36,'middle',GREY);
[M.customer_orders,M.customer_order_counts_dt,M.orders].forEach(y=>arrow([[sx+bw+10,S.stg_orders+bh/2],[(sx+bw+mx)/2,(S.stg_orders+y)/2+bh/2+10],[mx-10,y+bh/2]],{strokeWidth:2.6}));
line(sx+bw+10,S.stg_customers+bh/2,mx-10,M.customer_orders+bh/2,{strokeWidth:2,strokeDasharray:'8 10'});
text('state:modified+ selects these',1390,140,42);
lines(['--defer reads','DBT_PROD.stg_customers'],60,80,38,48,'start',BLUE);
arrow([[560,110],[600,170],[560,215]],{stroke:BLUE,strokeWidth:4});
text('not selected, not in DBT_CI',sx+bw/2,S.stg_customers+bh+45,34,'middle',GREY);
text('dbt build --select state:modified+ --defer --state prod-artifacts/ --target ci',1000,1010,36);
text('the manifest from the last production run is what --state reads',1000,1080,36,'middle',GREY);
signature();
