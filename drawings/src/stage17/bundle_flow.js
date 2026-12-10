// size: 2000x1300
// out: images/stage17/code_bundles/bundle_flow.png
// Reader gets: the folder order_report with code_bundle.yml and main.py is uploaded with PUT to the stage BUNDLES, CREATE CODE BUNDLE snapshots it as ORDER_REPORT, and EXECUTE CODE BUNDLE with ENTRYPOINT main.py:run returns a RETURN_VALUE and fills ORDER_REPORT_RESULT with 5 rows.
rect(60,100,500,300,{strokeWidth:2.6});
text('order_report/',310,170,42);lines(['code_bundle.yml','main.py'],310,240,38,58,'middle',GREY);
text('PUT',650,215,38,'middle');arrow([[575,250],[650,245],[715,250]],{strokeWidth:3.2});
rect(730,100,540,300,{strokeWidth:2.6});
text('@BUNDLES/order_report/',1000,170,38);text('a stage in WORK',1000,225,32,'middle',GREY);
text('AUTO_COMPRESS = FALSE',1000,320,36,'middle',BLUE);
arrow([[1280,250],[1330,245],[1380,250]],{strokeWidth:3.2});
highlight(1370,80,590,340);
rect(1390,100,550,300,{strokeWidth:2.8});
text('ORDER_REPORT',1665,170,44);text('a code bundle: a snapshot',1665,230,34,'middle',GREY);text('of the two files',1665,278,34,'middle',GREY);
text('CREATE OR REPLACE',1665,360,34,'middle');
arrow([[1665,415],[1660,470],[1665,520]],{strokeWidth:3.2});
rect(1100,530,840,230,{strokeWidth:2.6});
text('EXECUTE CODE BUNDLE',1520,600,42);lines(["ENTRYPOINT = 'main.py:run'",'runs on LEARN_WH, one run at a time'],1520,660,34,48,'middle',GREY);
rect(60,540,760,170,{strokeWidth:2.6});text('RETURN_VALUE',440,610,42);text('one VARCHAR column: the string run returns',440,665,32,'middle',GREY);
rect(60,780,760,170,{strokeWidth:2.6});text('ORDER_REPORT_RESULT',440,850,40);text('5 rows, one per order status',440,905,34,'middle',GREY);
arrow([[1090,640],[960,620],[830,625]],{strokeWidth:3});
arrow([[1090,700],[960,800],[830,860]],{strokeWidth:3});
text('fix main.py, then run the whole SQL file again:',60,1070,38,'start');
text('the bundle keeps its snapshot until CREATE OR REPLACE',60,1125,36,'start',GREY);
text('without :run the file runs and returns NULL',1940,1160,36,'end',GREY);
signature();
