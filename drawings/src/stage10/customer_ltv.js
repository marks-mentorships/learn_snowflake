// size: 2000x1250
// out: images/stage10/customer_ltv/customer_ltv.png
// Reader gets: customer_ltv.py runs on your laptop in its own uv environment with Snowpark and connector 4.x; its DataFrames become one SQL statement that LEARN_WH runs, building CUSTOMER_LTV with 62 rows and a largest value of 9900, and only the count comes back.
const ty=frame(50,80,860,700,'terminal','your laptop');
text('uv run --script customer_ltv.py',90,ty+75,38,'start');
rect(90,ty+120,780,150,{strokeWidth:2.4,strokeDasharray:'14 12'});
text('its own environment, from # /// script',480,ty+180,34);
text('Snowpark + connector 4.x',480,ty+235,36);
text('not the course venv (connector 5)',480,ty+310,34,'middle',GREY);
lines(['orders.join(payments, "ORDER_ID")','  .group_by("CUSTOMER_ID")','  .agg(sum_("AMOUNT"))','  .write.save_as_table(...)'],90,ty+400,36,52,'start');
highlight(930,250,330,170);                   // the work goes to Snowflake as SQL
arrow([[920,330],[1090,280],[1250,330]],{strokeWidth:3.4});
text('one SQL',1090,370,40);
text('statement',1090,415,40);
rect(1270,80,680,700,{strokeWidth:2.6});
text('Snowflake',1610,150,46);
cyl(1410,200,400,200);
text('LEARN_WH',1610,330,40);
text('join, group, sum',1610,455,36,'middle',GREY);
rect(1320,500,580,240);
text('WORK.CUSTOMER_LTV',1610,560,40);
lines(['62 rows, CUSTOMER_ID','largest LIFETIME_VALUE 9900'],1610,625,34,52,'middle',GREY);
arrow([[1500,800],[1000,900],[500,800]],{stroke:BLUE,strokeWidth:4});
text('only the count comes back: CUSTOMER_LTV has 62 rows',1000,1000,38,'middle',BLUE);
text('press v: the checker runs the same uv run --script, then counts',1000,1080,34,'middle',GREY);
signature();
