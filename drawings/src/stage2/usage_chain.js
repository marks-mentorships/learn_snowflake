// size: 2000x1200
// out: images/stage2/least_privilege/usage_chain.png
// Reader gets: LEARN_READER needs USAGE on the database, USAGE on the schema and SELECT on the tables, plus USAGE on LEARN_WH, and a future grant covers tables Stage 3 has not created yet.
rect(60,90,1260,960);
text('database LEARN_SNOWFLAKE',100,170,50,'start');
text('USAGE',1280,170,46,'end');
rect(130,230,1120,760);
text('schema LEARN_SNOWFLAKE.RAW',170,310,48,'start');
text('USAGE',1210,310,46,'end');
highlight(200,400,980,520);                    // future tables: the grant that waits for Stage 3
[0,1,2].forEach(i=>{const x=240+i*310;rect(x,440,270,190,{strokeDasharray:'14 12',strokeWidth:2.6});
  text('table',x+135,525,42,'middle',GREY);text('(Stage 3)',x+135,585,38,'middle',GREY);});
text('SELECT on FUTURE TABLES',690,730,48);
text('each new table comes with SELECT',690,800,40,'middle',GREY);
text('existing tables need ON ALL TABLES',690,870,38,'middle',GREY);
cyl(1500,180,320,300);
text('LEARN_WH',1660,370,48);
text('USAGE',1660,560,46,'middle');
text('no warehouse,',1660,650,40,'middle',GREY);
text('no query',1660,700,40,'middle',GREY);
text('LEARN_READER holds these four, owns nothing',1000,1130,44);
signature();
