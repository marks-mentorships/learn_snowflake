// size: 2000x1200
// out: images/stage0/course_workspace/put_into_workspace.png
// Reader gets: PUT copies your local hello.sql into COURSE_WS, and the checker reads the workspace, not your folder.
const ty=frame(60,100,780,520,'editor','exercises/stage0/hello.sql');
lines(["SELECT 'hello from","  the course workspace'","  AS message;"],100,ty+110,40,70);
text('your machine',450,700,48);
arrow([[870,360],[1050,320],[1230,360]],{stroke:BLUE,strokeWidth:4});
text('PUT',1050,270,60,'middle',BLUE);
highlight(1260,120,680,500);                    // the copy the checker reads
rect(1260,100,680,520);
text('workspace',1600,180,42,'middle',GREY);
text('COURSE_WS',1600,265,58);
rect(1340,330,520,110,{strokeWidth:2.4});text('hello.sql',1600,405,48);
text('in LEARN_SNOWFLAKE.WORK',1600,540,38,'middle',GREY);
text('snowflake',1600,700,48);
text('snow://workspace/LEARN_SNOWFLAKE.WORK.COURSE_WS/versions/head/hello.sql',1000,830,38);
line(120,860,1880,854,{strokeWidth:1.8});
text('AUTO_COMPRESS = FALSE    OVERWRITE = TRUE',1000,930,38,'middle',GREY);
arrow([[1900,1030],[1975,820],[1945,640]],{strokeWidth:2.6});
text('press v: the checker lists it here',1870,1070,42,'end');
signature();
