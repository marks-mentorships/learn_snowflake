// size: 2000x1300
// out: images/stage13/ai_sql_functions/ai_per_row.png
// Reader gets: an AI function runs once per row the query returns and bills the tokens it reads and writes, so LIMIT 5 on CUSTOMER_ORDERS makes 5 model calls where no LIMIT would make 100; on a trial the AI features need a card on file.
rect(60,70,1880,110,{strokeWidth:2.4,strokeDasharray:'14 12'});
text('read along: on a trial the AI features are off until you add a card',1000,140,40);
const ty=frame(60,250,1000,520,'editor','read along, do not run');
lines(['SELECT customer_id,',"  AI_COMPLETE('claude-sonnet-5', ...)",'FROM LEARN_SNOWFLAKE.DBT_PROD','  .CUSTOMER_ORDERS'],100,ty+80,36,56,'start');
highlight(95,ty+267,250,70);                  // the line that caps the bill
text('LIMIT 5;',100,ty+320,40,'start');
for(let i=0;i<5;i++){rect(1200,260+i*92,260,70,{strokeWidth:2.4});text('row '+(i+1),1330,310+i*92,36);
  arrow([[1470,295+i*92],[1560,420],[1650,500]],{strokeWidth:2.4});}
ell(1780,520,300,220,{strokeWidth:2.8});
text('hosted LLM',1780,535,38);
text('one call per row',1330,760,40,'middle',BLUE);
text('billed per token: input and output',1000,880,40);
text('no LIMIT: 100 rows, 100 calls',1000,945,38,'middle',GREY);
const fn=[['AI_COMPLETE','writes text'],['AI_CLASSIFY','picks a label'],['AI_EXTRACT','pulls out facts']];
fn.forEach(([a,b],i)=>{const x=80+i*640;rect(x,1030,560,140,{strokeWidth:2.4});text(a,x+280,1093,40);text(b,x+280,1143,36,'middle',GREY);});
signature();
