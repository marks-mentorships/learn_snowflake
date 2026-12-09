// size: 2000x1250
// out: images/stage14/dcm_projects/dcm_plan_deploy.png
// Reader gets: a DCM Project takes files that say what should exist, a PLAN lists the CREATE, ALTER and DROP it would run without changing anything, and a DEPLOY applies them and is stored in the project object LEARN_SNOWFLAKE.WORK.COURSE_DCM.
rect(60,130,520,330,{strokeWidth:2.6});
text('course_dcm/',320,195,42);
lines(['manifest.yml','sources/definitions/','  *.sql with DEFINE'],110,255,36,52,'start');
text('what should exist',320,430,34,'middle',GREY);
arrow([[590,295],[640,290],[705,295]],{strokeWidth:3.2});
highlight(700,110,550,310);
rect(720,130,510,270,{strokeWidth:2.8});
text('PLAN',975,200,46);
text('a dry run',975,260,36,'middle',GREY);
text('lists CREATE, ALTER, DROP',975,315,34,'middle');
text('changes nothing',975,365,36,'middle',GREY);
arrow([[1245,265],[1280,260],[1310,265]],{strokeWidth:3.2});
rect(1320,130,620,270,{strokeWidth:2.8});
text('DEPLOY AS "v1"',1630,200,44);
text('applies the changes',1630,260,36,'middle',GREY);
text('objects the project manages',1630,315,34,'middle',GREY);
text('that you removed are dropped',1630,360,34,'middle',GREY);
arrow([[1630,410],[1630,470],[1630,540]],{strokeWidth:3.2});
cyl(1480,550,300,200);
text('your account',1630,700,40);
text('a plan also shows drift:',970,500,36,'middle',GREY);
text('files against what is really there',970,545,36,'middle',GREY);
text('a surprise DROP shows in the plan, not after',970,640,38,'middle',BLUE);
rect(60,880,1880,200,{strokeWidth:2.6});
text('LEARN_SNOWFLAKE.WORK.COURSE_DCM',1000,945,42);
text('the DCM project object keeps every deployment: who deployed what, and when',1000,1000,36,'middle',GREY);
text('needs snow CLI 3.24.0 or later, or EXECUTE DCM PROJECT in SQL',1000,1050,36,'middle',GREY);
text('read along: no exercises, no checks',560,1160,34,'middle',GREY);
signature();
