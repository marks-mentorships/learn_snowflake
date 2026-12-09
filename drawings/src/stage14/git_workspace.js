// size: 2000x1250
// out: images/stage14/git_workspaces/git_workspace.png
// Reader gets: a Git workspace is a new workspace created from a repository, owned by you and not shared, while COURSE_WS cannot be connected so you copy its files in; pushing and pulling moves files, never tables.
rect(60,150,470,230,{strokeWidth:2.6});
text('Git repository',295,225,42);
text('a branch to start from',295,290,36,'middle',GREY);
text('under 2 GB',295,340,34,'middle',GREY);
highlight(780,120,540,320);
rect(800,140,500,280,{strokeWidth:2.8});
text('Git workspace',1050,215,44);
text('new, made from the repo',1050,280,36,'middle',GREY);
text('owned by you, not shared',1050,335,36,'middle',GREY);
text('Changes tab: A, M, D',1050,390,34,'middle',GREY);
arrow([[540,215],[670,190],[790,215]],{strokeWidth:3.2});
text('pull',665,160,38);
arrow([[790,330],[670,360],[540,330]],{strokeWidth:3.2});
text('commit, push',665,420,36);
rect(1520,150,420,230,{strokeWidth:2.6,strokeDasharray:'14 12'});
text('COURSE_WS',1730,225,42);
text('Snowflake only,',1730,290,36,'middle',GREY);
text('cannot be connected',1730,340,36,'middle',GREY);
arrow([[1510,275],[1420,280],[1335,275]],{stroke:BLUE,strokeWidth:4});
lines(['copy','files in'],1420,200,36,40,'middle',BLUE);
line(60,560,1940,556,{strokeWidth:2,strokeDasharray:'12 14'});
text('a pull changes files, never tables',1000,650,46);
cyl(300,720,300,200);
text('tables, views',450,870,38);
text('exactly as they were',450,970,34,'middle',GREY);
arrow([[640,830],[760,830],[880,830]],{strokeWidth:3.2});
rect(900,740,520,170,{strokeWidth:2.6});
text('something must run',1160,810,40);
text('the files',1160,865,40);
text('the next two lessons',1700,830,36,'middle',GREY);
text('read along: no exercises, no checks',1000,1130,36,'middle',GREY);
signature();
