// size: 2000x1250
// out: images/stage0/course_setup/course_objects.png
// Reader gets: course_setup builds five named objects, and LEARN_MONITOR is attached to LEARN_WH to cap spend at 10 credits.
rect(760,60,480,130);text('your account',1000,145,56);
const objs=[
  [60,420,'resource monitor','LEARN_MONITOR','quota 10 credits'],
  [520,420,'warehouse','LEARN_WH','x-small, suspend 60 s'],
  [980,420,'role','LEARN_ROLE','granted to SYSADMIN'],
  [1440,500,'database','LEARN_SNOWFLAKE',''],
];
highlight(80,425,380,90);                       // the guardrail
objs.forEach(([x,w,k,n,d])=>{
  rect(x,340,w,260);text(k,x+w/2,400,42,'middle',GREY);text(n,x+w/2,485,46);if(d)text(d,x+w/2,555,38,'middle',GREY);
  curve([[1000,190],[(1000+x+w/2)/2,260],[x+w/2,340]],{strokeWidth:2.2});});
rect(1510,800,360,200);text('schema',1690,860,42,'middle',GREY);text('WORK',1690,940,52);
arrow([[1690,600],[1680,700],[1690,800]],{strokeWidth:2.6});
text('LEARN_SNOWFLAKE.WORK',1690,1060,38,'middle',GREY);
arrow([[270,600],[390,760],[620,780],[730,610]],{stroke:BLUE,strokeWidth:3.2});
text('attached',450,860,48,'middle',BLUE);
text('at 100% it suspends LEARN_WH',80,980,42,'start');
text('notify at 80%',80,1050,42,'start',GREY);
signature();
