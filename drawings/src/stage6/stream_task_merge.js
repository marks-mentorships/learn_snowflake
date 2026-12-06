// size: 2000x1200
// out: images/stage6/task_merge/stream_task_merge.png
// Reader gets: the task APPLY_ORDERS checks SYSTEM$STREAM_HAS_DATA, then its MERGE reads ORDERS_STREAM and applies the changes from ORDERS_SRC to ORDERS_CURRENT, which consumes the stream.
const by=230, bh=330, my=by+bh/2;
const B={src:[60,520],str:[700,1180],task:[1380,1940]};
const mid=k=>(B[k][0]+B[k][1])/2, w=k=>B[k][1]-B[k][0];
rect(B.src[0],by,w('src'),bh);
text('ORDERS_SRC',mid('src'),by+75,44);
lines(['99 orders','+ 1001, 1002, 1003','order 1 updated'],mid('src'),by+155,38,55,'middle',GREY);
rect(B.str[0],by,w('str'),bh,{strokeDasharray:'14 12'});
text('ORDERS_STREAM',mid('str'),by+75,44);
lines(['3 INSERT rows','1 update pair','only the changes'],mid('str'),by+155,38,55,'middle',GREY);
highlight(B.task[0]-20,by-20,w('task')+40,bh+40);   // the task decides whether to run
rect(B.task[0],by,w('task'),bh);
text('APPLY_ORDERS',mid('task'),by+75,46);
lines(['WHEN','SYSTEM$STREAM_HAS_DATA','WAREHOUSE = LEARN_WH','suspended'],mid('task'),by+145,34,52,'middle');
arrow([[B.src[1]+20,my],[B.src[1]+90,my-30],[B.str[0]-20,my]],{strokeWidth:3});
arrow([[B.str[1]+20,my],[B.str[1]+90,my-30],[B.task[0]-35,my]],{strokeWidth:3});
const cy=730;
rect(B.task[0],cy,w('task'),300);
text('ORDERS_CURRENT',mid('task'),cy+75,44);
lines(['1001  placed','1002  placed','1003  placed','1  new status'],B.task[0]+150,cy+140,38,46,'start');
arrow([[mid('task'),by+bh+30],[mid('task')+30,(by+bh+cy)/2],[mid('task'),cy-15]],{strokeWidth:3});
text('MERGE',mid('task')-40,(by+bh+cy)/2+15,40,'end');
text('EXECUTE TASK APPLY_ORDERS',mid('task')-20,100,36,'middle',BLUE);
arrow([[mid('task'),125],[mid('task')+30,165],[mid('task'),205]],{stroke:BLUE,strokeWidth:4});
text('EXECUTE TASK runs it once, it stays suspended',660,700,38,'middle',GREY);
text('read in a committed MERGE,',660,830,42);
text('the stream is empty afterwards',660,890,42);
text('matched IDs update, new INSERT rows go in',660,980,38,'middle',GREY);
signature();
