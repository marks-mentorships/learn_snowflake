// size: 2000x1250
// out: images/stage7/dbt_projects_on_snowflake/project_object.png
// Reader gets: PUT copies learn_dbt into the COURSE_WS workspace, CREATE and ALTER ... DEPLOY copy it into the dbt project object LEARN_DBT, and EXECUTE DBT PROJECT runs dbt 1.12.3 inside Snowflake to build DBT_PROD, by hand or from the suspended task DBT_NIGHTLY.
const by=170, bh=280;
rect(60,by,480,bh);
text('your machine',300,by-30,36,'middle',GREY);
text('learn_dbt/',300,by+80,46);
lines(['dbt_project.yml','models/staging/','models/marts/'],300,by+145,34,46,'middle',GREY);
arrow([[560,by+bh/2],[630,by+bh/2-30],[700,by+bh/2]],{strokeWidth:3});
text('PUT',630,by+bh/2+60,38);
rect(720,by,520,bh,{strokeDasharray:'14 12'});
text('workspace',980,by-30,36,'middle',GREY);
text('COURSE_WS',980,by+80,46);
lines(['learn_dbt/','files you edit'],980,by+150,36,50,'middle',GREY);
arrow([[1260,by+bh/2],[1320,by+bh/2-30],[1390,by+bh/2]],{strokeWidth:3});
text('DEPLOY',1325,by+bh/2+60,36);
highlight(1390,by-20,560,bh+40);               // the copy Snowflake runs
rect(1410,by,520,bh);
text('dbt project object',1670,by-30,36,'middle',GREY);
text('WORK.LEARN_DBT',1670,by+80,44);
lines(["DBT_VERSION = '1.12.3'",'dbt_projects_profiles.yml'],1670,by+150,34,50,'middle');
arrow([[1670,by+bh+20],[1700,600],[1670,690]],{stroke:BLUE,strokeWidth:4});
text('EXECUTE DBT PROJECT',1640,560,38,'end',BLUE);
text("ARGS = 'build --target prod'",1640,610,34,'end',GREY);
rect(1350,710,590,220);
text('DBT_PROD',1645,790,46);
lines(['owned by LEARN_TRANSFORMER','ORDERS: 99 rows'],1645,850,34,48,'middle',GREY);
rect(60,710,1000,220,{strokeWidth:2.4});
text('task DBT_NIGHTLY',560,780,44);
text("SCHEDULE = 'USING CRON 0 6 * * * UTC'",560,840,34,'middle',GREY);
text('runs the same EXECUTE, left suspended',560,895,34,'middle',GREY);
arrow([[1080,820],[1210,790],[1330,820]],{strokeWidth:3,strokeDasharray:'10 10'});
text("no key, no account: dbt runs as you, or as the task owner, with LEARN_TRANSFORMER's privileges",1000,1060,36);
text('editing the workspace changes nothing until you DEPLOY again',1000,1130,36,'middle',GREY);
signature();
