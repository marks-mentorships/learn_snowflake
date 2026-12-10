// size: 2000x1300
// out: images/stage17/apps_and_containers/choosing_a_tool.png
// Reader gets: a Streamlit app runs on a trial, while App Runtime and Snowpark Container Services are not available on one, a compute pool bills while it is idle, and a Native App is something you ship to other accounts, so the course only reads about the last three.
highlight(40,555,1920,200);                    // the pool that bills while idle
const Q=[
 ['a report or tool for your team','Streamlit in Snowflake','Work with data > Streamlit','runs on a trial','Stage 11'],
 ['a Node.js front end','App Runtime','Apps > App Runtime admin','not on a trial','docs: not available'],
 ['a custom service, API or GPU job','Snowpark Container Services','Monitoring > Services & jobs','not on a trial','docs: not supported'],
 ['something you ship to other accounts','Native App','Work with data > App packages','read along','no consumer here'],
];
Q.forEach(([a,b,m,c,d],i)=>{const y=110+i*230;
  text(a,60,y+90,38,'start');
  arrow([[780,y+80],[820,y+75],[855,y+80]],{strokeWidth:3});
  rect(870,y-5,640,180,{strokeWidth:2.6});text(b,1190,y+75,38);text(m,1190,y+130,32,'middle',GREY);
  text(c,1550,y+75,38,'start');text(d,1550,y+130,34,'start',GREY);});
text('a compute pool bills while it is IDLE: set AUTO_SUSPEND',1000,1100,40,'middle',BLUE);
text('that is also why Stage 16 logs the model for the WAREHOUSE target only',1000,1165,36,'middle',GREY);
signature();
