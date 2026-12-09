// size: 2000x1250
// out: images/stage11/snowflake_dashboards/dashboard_artifact.png
// Reader gets: orders.dash is the source file in COURSE_WS; Publish artifact makes a read-only copy, and each viewer's tiles run with the viewer's own privileges, so a role with no grant on DBT_PROD sees an error in the tile.
rect(100,120,640,240);
text('orders.dash',420,200,46);
text('dashboards/ in COURSE_WS',420,262,36,'middle',GREY);
text('the source file',420,320,36,'middle',GREY);
arrow([[760,240],[920,205],[1080,240]],{strokeWidth:3.4});
text('Publish artifact',920,175,38);
rect(1100,120,640,240,{strokeWidth:2.6});
text('artifact',1420,200,46);
text('read-only published copy',1420,262,36,'middle',GREY);
text('share: Can view',1420,320,36,'middle',GREY);
lines(['moving or deleting','the source can break','the artifact link'],420,440,34,46,'middle',GREY);
highlight(390,960,1370,90);                   // caller's rights, the point of the page
arrow([[1420,380],[1180,500],[1000,620]],{strokeWidth:3});
arrow([[1420,380],[1560,500],[1640,620]],{strokeWidth:3});
rect(600,640,820,170,{strokeWidth:2.6});
text('a role that can read DBT_PROD',1010,705,38);
text('tiles show 99, the chart, the table',1010,765,36,'middle',GREY);
rect(1480,640,460,170,{strokeWidth:2.6});
text('LEARN_READER',1710,705,38);
text('no grant on DBT_PROD',1710,765,36,'middle',GREY);
text("caller's rights: each viewer's tile queries run with the viewer's own role",1070,1020,40);
lines(['error in the tile,','not the owner’s data'],1710,880,36,48,'middle',BLUE);
lines(['sharing needs','MANAGE ACCESS ON','DASHBOARD ARTIFACTS'],300,640,36,48,'middle');
lines(['each tile runs live on the viewer’s warehouse,','so a busy dashboard bills warehouse time for every viewer'],1000,1140,36,52,'middle',GREY);
signature();
