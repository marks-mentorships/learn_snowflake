// size: 2000x1250
// out: images/stage17/postgres/oltp_vs_analytics.png
// Reader gets: an application that reads and writes single rows all day uses a Snowflake Postgres instance, analytics over many rows uses a Snowflake table and a warehouse, the Postgres data must be loaded into Snowflake to analyze it, and an instance bills per hour even when idle, so the course has no exercise for it.
rect(60,110,420,230,{strokeWidth:2.6});text('a web app',270,185,42);lines(['one row at a time,','many times a second'],270,245,34,48,'middle',GREY);
arrow([[490,225],[560,220],[630,225]],{strokeWidth:3.2});
highlight(630,90,620,290);
rect(650,110,580,250,{strokeWidth:2.8});
text('Postgres instance',940,175,42);lines(['dedicated VM, PgBouncer','versions 16, 17 and 18','Manage > Postgres'],940,235,34,48,'middle',GREY);
arrow([[940,375],[935,450],[940,520]],{strokeWidth:3.2});
text('load the data into Snowflake',900,455,34,'end');
rect(60,540,420,230,{strokeWidth:2.6});text('analysts',270,615,42);lines(['scan millions of rows','and aggregate them'],270,675,34,48,'middle',GREY);
arrow([[490,655],[560,650],[630,655]],{strokeWidth:3.2});
rect(650,540,580,230,{strokeWidth:2.6});
text('Snowflake table',940,615,42);lines(['read by a warehouse','as in Stages 1 to 16'],940,675,34,48,'middle',GREY);
text('what it bills',1590,160,42);
lines(['credits per hour','of compute','plus the storage','you allocate','not per query'],1400,225,36,56,'start');
text('so no exercise: an idle',1590,640,36,'middle',BLUE);text('instance spends your trial',1590,688,36,'middle',BLUE);text('credits while you read',1590,736,36,'middle',BLUE);
text('CREATE POSTGRES INSTANCE is shown to read and never run',60,930,38,'start');
text('a new instance accepts no connections until a network policy is attached',60,990,34,'start',GREY);
text('usage: POSTGRES_COMPUTE_USAGE_HISTORY and POSTGRES_STORAGE_USAGE_HISTORY',60,1050,34,'start',GREY);
signature();
