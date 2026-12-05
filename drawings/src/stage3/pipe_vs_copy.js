// size: 2000x1150
// out: images/stage3/snowpipe/pipe_vs_copy.png
// Reader gets: COPY INTO loads a batch when you run it on a warehouse, while a pipe runs its saved COPY for each file as it arrives, on serverless compute billed per GB.
text('COPY INTO',480,110,60);
text('you run it, when you choose',480,175,40,'middle',GREY);
cyl(270,240,420,260);
text('LEARN_WH_LOAD',480,420,40);
[0,1,2].forEach(i=>{rect(110+i*140,580,110,80,{strokeWidth:2.2});});
text('a batch of files',300,720,38,'middle',GREY);
arrow([[520,620],[600,600],[700,560]],{strokeWidth:3});
text('table',780,560,40);
lines(['billed: warehouse time','metadata: on the table, 64 days'],80,850,38,60,'start');
line(1000,80,995,1060,{strokeWidth:2,strokeDasharray:'10 14'});
text('pipe',1500,110,60);
text('a saved COPY, runs per new file',1500,175,40,'middle',GREY);
highlight(1060,260,880,190);                   // files arriving one by one
line(1080,400,1900,396,{strokeWidth:2.4});
['file 1','file 2','file 3'].forEach((t,i)=>{const x=1110+i*270;rect(x,290,160,80,{strokeWidth:2.2});text(t,x+80,345,36);
  arrow([[x+80,470],[x+105,520],[x+80,580]],{strokeWidth:2.4});});
text('they land one by one',1490,445,36,'middle',GREY);
rect(1100,600,780,110,{strokeWidth:2.6});
text('serverless, no warehouse',1490,670,42);
arrow([[1490,720],[1530,760],[1490,800]],{stroke:BLUE,strokeWidth:4});
text('table',1490,850,40);
lines(['billed: credits per GB loaded','metadata: on the pipe, 14 days'],1080,960,38,60,'start');
signature();
