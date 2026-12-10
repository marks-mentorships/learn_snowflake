// size: 2000x1450
// out: images/stage0/snowsight_map/menu_to_stages.png
// Reader gets: each group in the Snowsight left menu is taught in a named stage of this course, and the AI group is mostly taught in the sibling AI agents course.
text('Snowsight left menu',60,80,44,'start');
text('pages',520,80,40,'start',GREY);
text('taught in',1400,80,40,'start',GREY);
const R=[
 ['Work with data','Workspaces, Streamlit, App packages','Stages 0, 10, 11, 14, 17'],
 ['Ingestion','Add data, Openflow, Zero-Copy','Stages 3 and 17'],
 ['Transformation','dbt Projects, Tasks, Code bundles','Stages 6, 7 and 17'],
 ['AI','AI Functions, Analyst, Search','Stage 13'],
 ['Machine learning','Models, Features, Experiments','Stage 16'],
 ['Monitoring','Query history, Alerts, Traces & logs','Stages 1, 15 and 17'],
 ['Apps','App gallery, App Runtime admin','Stage 17'],
 ['Marketplace','Snowflake Marketplace, Provider Studio','Stage 12'],
 ['Horizon Catalog','Catalog, Data sharing, Governance','Stages 8, 12 and 15'],
 ['Manage','Compute, Postgres, Admin','Stages 1, 2 and 17'],
];
highlight(40,100+3*125-10,1900,125);          // AI row: partly another course
R.forEach(([g,p,s],i)=>{const y=120+i*125;
  rect(60,y,400,95,{strokeWidth:2.6});text(g,260,y+62,40);
  text(p,520,y+60,36,'start',GREY);
  text(s,1400,y+(g=='AI'?42:60),40,'start');
  if(i<R.length-1)line(60,y+112,1940,y+112,{strokeWidth:1.6,strokeDasharray:'10 14'});});
text('agents: the AI agents course',1400,120+3*125+88,34,'start',BLUE);
text('new in this course: Stages 15, 16 and 17 fill the gaps',1000,1400,38,'middle',GREY);
signature();
