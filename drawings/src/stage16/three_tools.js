// size: 2000x1150
// out: images/stage16/features_and_insights/three_tools.png
// Reader gets: Classification and Top Insights are ML functions you call with a method, the Feature Store keeps model inputs as entities and feature views, a managed feature view is a dynamic table that keeps costing credits, and all three are read along.
highlight(1330,100,610,600);
const C=[
 [60,'Classification','Machine learning > Functions',['labels each row','learned from rows you','labeled: 2 classes or more','','!PREDICT']],
 [700,'Top Insights','Machine learning > Functions',['control rows vs test rows','which segments explain','the change in a metric','','!GET_DRIVERS']],
 [1340,'Feature Store','Machine learning > Features',['a schema in Snowflake','entity: CUSTOMER','join key CUSTOMER_ID','feature view: a dynamic','table, refresh 1 day']],
];
C.forEach(([x,n,m,l])=>{rect(x,120,590,560,{strokeWidth:2.8});text(n,x+295,205,46);text(m,x+295,265,32,'middle',GREY);
  line(x+40,300,x+550,298,{strokeWidth:2});lines(l,x+295,370,36,62,'middle');});
lines(['a managed feature view','refreshes on a warehouse','and keeps costing credits','until dropped'],1635,770,34,46,'middle',BLUE);
text('read along: the course runs none of these',60,960,40,'start');
text('the course tables hold no labeled data, and a trial is no place to test the edition',60,1025,36,'start',GREY);
signature();
