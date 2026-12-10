// size: 2000x1300
// out: images/stage15/alerts/alert_parts.png
// Reader gets: ORDERS_ALERT checks RAW_ORDERS every 60 minutes on LEARN_WH and inserts a row into ALERT_LOG only when the condition returns a row, and EXECUTE ALERT runs it once while it stays suspended.
text('when',330,90,40,'middle',GREY);text('check',990,90,40,'middle',GREY);text('then',1650,90,40,'middle',GREY);
rect(60,120,540,290,{strokeWidth:2.6});
text('schedule',330,185,36,'middle',GREY);text("'60 MINUTE'",330,260,44);text('on LEARN_WH',330,330,40);
arrow([[610,265],[665,255],[715,265]],{strokeWidth:3.2});
highlight(710,100,570,340);
rect(730,120,540,290,{strokeWidth:2.8});
text('IF EXISTS',1000,185,36,'middle',GREY);text('COUNT(*) > 50',1000,255,44);text('RAW_ORDERS has 99 rows',1000,325,36);text('a row comes back: fires',1000,380,34,'middle',GREY);
arrow([[1280,265],[1335,255],[1380,265]],{strokeWidth:3.2});
rect(1390,120,550,290,{strokeWidth:2.6});
text('INSERT INTO',1665,185,36,'middle',GREY);text('ALERT_LOG',1665,255,44);text('FIRED_AT, ORDERS',1665,325,36);
line(60,500,1940,496,{strokeWidth:2,strokeDasharray:'12 14'});
rect(60,590,720,170,{strokeWidth:2.6});
text('EXECUTE ALERT',420,665,44);text('ORDERS_ALERT, once, off schedule',420,725,34,'middle',GREY);
arrow([[790,675],[870,670],[950,675]],{strokeWidth:3.2});
text('the run fills ALERT_LOG',1000,640,38,'start');
text('one new row each time',1000,695,36,'start',GREY);
text('state is still suspended',1000,790,40,'start',BLUE);
text('a new alert starts suspended; EXECUTE ALERT does not resume it',60,900,36,'start');
text('SHOW ALERTS shows the state: suspended or started',60,960,36,'start',GREY);
text('a started alert bills LEARN_WH at every run, even when the condition is false',60,1020,36,'start',GREY);
text('the course never resumes it',60,1110,40,'start');
signature();
