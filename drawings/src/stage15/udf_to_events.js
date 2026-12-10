// size: 2000x1400
// out: images/stage15/event_tables_and_logging/udf_to_events.png
// Reader gets: the Python function LOG_ORDER_SIZE writes a log line and a trace event only because LOG_LEVEL and TRACE_LEVEL are set, the rows land in SNOWFLAKE.TELEMETRY.EVENTS after a short delay, and you filter them by SCOPE name and a UTC time.
const ty=frame(60,90,900,480,'editor','LOG_ORDER_SIZE');
lines(['logger = getLogger("order_logger")','def size(amount):','  telemetry.add_event("sized_order")','  logger.info("sizing amount")','  return large or small'],95,ty+75,34,56,'start');
arrow([[975,330],[1030,325],[1075,330]],{strokeWidth:3.2});
text('both OFF by default',1260,185,34,'middle',GREY);
highlight(1070,200,380,300);
rect(1085,215,350,270,{strokeWidth:2.8});
lines(['LOG_LEVEL','= INFO','TRACE_LEVEL','= ON_EVENT'],1260,285,38,58,'middle');
arrow([[1445,350],[1495,345],[1535,350]],{strokeWidth:3.2});
cyl(1560,200,380,300);
text('events',1750,370,44);
text('SNOWFLAKE.TELEMETRY.EVENTS',1940,570,34,'end',GREY);
line(60,680,1940,676,{strokeWidth:2,strokeDasharray:'12 14'});
const cx=[60,520,1000,1940];
const rows=[['RECORD_TYPE','SCOPE name','VALUE'],['LOG','order_logger','sizing amount'],['SPAN_EVENT','','the trace event']];
rows.forEach((r,i)=>{const y=730+i*85;line(60,y+60,1940,y+60,{strokeWidth:i==0?2.8:1.6});
  r.forEach((c,j)=>text(c,cx[j]+20,y+42,38,'start',i==0?GREY:INK));});
[520,1000].forEach(x=>line(x,730,x,730+3*85-25,{strokeWidth:1.8}));
lines(['rows can take several seconds to appear: wait and run it again','TIMESTAMP is UTC: compare with SYSDATE(), not CURRENT_TIMESTAMP()'],60,1070,36,56,'start');
text('the function name carries its signature: LIKE \'LOG_ORDER_SIZE%\'',60,1230,36,'start',GREY);
text('an INFO function called a million times writes a million rows',60,1295,36,'start',BLUE);
signature();
