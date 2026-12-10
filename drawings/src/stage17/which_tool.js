// size: 2000x1300
// out: images/stage17/ingestion_beyond_copy/which_tool.png
// Reader gets: files use COPY INTO and run on a trial, while SaaS and database sources, private networks, SAP, Salesforce or Workday, and other warehouses' SQL each have their own tool that a trial account cannot run.
highlight(40,100,1920,180);                    // the one that runs on a trial
const Q=[
 ['files in a stage or a bucket','COPY INTO, Snowpipe','Stage 3: runs here'],
 ['a SaaS tool, a database, a stream','Openflow connector','not on a trial'],
 ['a database on a private network','Openflow + proxy','not on a trial'],
 ['data in SAP, Salesforce, Workday','Zero-Copy connector','needs a partner system'],
 ['SQL written for another warehouse','SnowConvert AI','no source to convert'],
];
Q.forEach(([a,b,c],i)=>{const y=110+i*205;
  text(a,60,y+95,38,'start');
  arrow([[810,y+80],[850,y+75],[885,y+80]],{strokeWidth:3});
  rect(900,y,560,160,{strokeWidth:2.6});text(b,1180,y+98,40);
  text(c,1510,y+98,36,'start',i==0?INK:GREY);});
text('Ingestion > Openflow, Data connectivity proxy, Zero-Copy, Migrations',1000,1190,36,'middle',GREY);
text('four of the five are read along',1000,1250,40,'middle',BLUE);
signature();
