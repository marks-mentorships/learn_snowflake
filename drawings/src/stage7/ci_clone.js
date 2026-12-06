// size: 2000x1200
// out: images/stage7/ci_clone/ci_clone.png
// Reader gets: CREATE OR REPLACE SCHEMA DBT_CI CLONE DBT_DEV copies every model in seconds, the schema goes to LEARN_TRANSFORMER, and dbt build --select orders --target ci merges into the cloned orders, keeping 99 rows.
const objs=['stg_customers','stg_orders','stg_payments','customer_orders','customer_order_counts_dt','orders'];
const oy=i=>310+i*82;
const box=(x,name,bw)=>{rect(x,140,bw,700);text(name,x+bw/2,210,50);line(x+30,240,x+bw-30,236,{strokeWidth:2});
  objs.forEach((o,i)=>text(o,x+40,oy(i),36,'start'));};
box(60,'DBT_DEV',640);
highlight(1170,oy(5)-55,780,80);            // the one model dbt rebuilds
box(1180,'DBT_CI',760);
text('suspended',1915,oy(4),34,'end',GREY);
text('merge, 99 rows',1915,oy(5),34,'end');
arrow([[720,480],[940,420],[1160,480]],{strokeWidth:3.4});
text('CLONE',940,380,46);
text('CREATE OR REPLACE',940,560,34,'middle',GREY);
text('SCHEMA',940,605,34,'middle',GREY);
text('no data copied',940,670,34,'middle',GREY);
arrow([[1180,1000],[1330,960],[1420,900],[1440,780]],{stroke:BLUE,strokeWidth:4});
text('dbt build --select orders --target ci',1000,1040,40,'middle',BLUE);
text('GRANT OWNERSHIP ON SCHEMA DBT_CI TO ROLE LEARN_TRANSFORMER',1000,1120,36,'middle',GREY);
signature();
