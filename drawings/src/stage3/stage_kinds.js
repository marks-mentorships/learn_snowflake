// size: 2000x1150
// out: images/stage3/stages_formats/stage_kinds.png
// Reader gets: the course keeps its files in the named internal stage LANDING, and CSV_FMT tells COPY to skip the header line and read quoted fields.
const forms=[['user stage','@~','one per user'],['table stage','@%RAW_ORDERS','one table only'],['named stage','@LEARN_SNOWFLAKE.RAW.LANDING','the course uses this']];
const xs=[40,420,930],ws=[350,470,1010];
highlight(910,60,1050,340);                    // the stage the course uses
forms.forEach(([k,n,s],i)=>{rect(xs[i],80,ws[i],300);text(k,xs[i]+ws[i]/2,150,40,'middle',GREY);
  text(n,xs[i]+ws[i]/2,240,i==2?44:48);text(s,xs[i]+ws[i]/2,320,38,'middle',GREY);});
text('internal stages: snowflake keeps the files',1000,460,42);
const ty=frame(60,540,900,500,'editor','data/raw_orders.csv');
lines(['id,user_id,order_date,status','1,1,2018-01-01,returned','2,3,2018-01-02,completed','3,94,2018-01-04,completed'],100,ty+80,38,66);
line(90,ty+70,890,ty+60,{strokeWidth:3});
arrow([[1000,ty+60],[960,ty+40],[915,ty+60]],{stroke:BLUE,strokeWidth:4});
text('skipped',1020,ty+75,44,'start',BLUE);
rect(1180,660,760,340,{strokeWidth:2.6});
text('CSV_FMT',1560,730,50);
lines(['TYPE = CSV','SKIP_HEADER = 1',"FIELD_OPTIONALLY_ENCLOSED_BY = '\"'"],1210,810,34,60);
signature();
