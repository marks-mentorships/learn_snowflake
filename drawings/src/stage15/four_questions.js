// size: 2000x1200
// out: images/stage15/performance_and_trust/four_questions.png
// Reader gets: four questions about a running account each have one Snowsight page, alerts and the event table have exercises in this stage, and Performance explorer and the Trust Center are read along.
highlight(40,100,1920,420);                    // the two pages with an exercise
const Q=[
 ['Did a data condition cross a line?','Alerts','Monitoring > Alerts'],
 ['What did my function do while it ran?','Event table','Monitoring > Traces & logs'],
 ['Which warehouses and tables got slower?','Performance explorer','Monitoring > Performance explorer'],
 ['Is the account set up safely?','Trust Center','Horizon Catalog > Governance & security'],
];
Q.forEach(([q,n,m],i)=>{const y=120+i*215;
  text(q,60,y+95,40,'start');
  arrow([[1010,y+85],[1060,y+80],[1110,y+85]],{strokeWidth:3});
  rect(1120,y,820,170,{strokeWidth:2.6});text(n,1530,y+75,44);text(m,1530,y+130,34,'middle',GREY);});
text('exercises in this stage',60,1015,38,'start');
text('alerts and the event table',60,1070,36,'start',GREY);
text('read along: nothing is graded',1940,1015,38,'end',BLUE);
text('Performance explorer and the Trust Center',1940,1070,36,'end',GREY);
signature();
