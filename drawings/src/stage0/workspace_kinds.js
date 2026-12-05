// size: 2000x1100
// out: images/stage0/workspaces/workspace_kinds.png
// Reader gets: there are three kinds of workspace, and only a shared one is a schema object you can grant to a role.
const K=[
  ['private','in your personal database','only you'],
  ['git-synced','private, synced to a branch','only you'],
  ['shared','a schema-level object','roles you grant'],
];
highlight(1320,120,620,560);                    // the kind the course uses
K.forEach(([n,w,s],i)=>{const x=80+i*630;
  rect(x,140,560,520);text(n,x+280,250,62);
  text('lives',x+280,350,38,'middle',GREY);text(w,x+280,410,36);
  text('who sees it',x+280,520,38,'middle',GREY);text(s,x+280,580,44);});
arrow([[1630,820],[1600,760],[1630,700]],{stroke:BLUE,strokeWidth:3.2});
text('the course uses this one',1560,880,48);
text('LEARN_SNOWFLAKE.WORK.COURSE_WS',1560,950,40,'middle',GREY);
text('grant READ or WRITE',780,800,44);
arrow([[1100,790],[1260,760],[1370,600]],{strokeWidth:2.4});
signature();
