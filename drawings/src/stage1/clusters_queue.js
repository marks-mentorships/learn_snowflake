// size: 2000x1250
// out: images/stage1/multi_cluster/clusters_queue.png
// Reader gets: a multi-cluster warehouse adds clusters of the same size to run queued queries at once, and credits are size times clusters running.
text('one cluster',450,110,56);
rect(250,170,400,260);text('medium',450,280,52);text('4 credits / h',450,360,42,'middle',GREY);
['q4','q5','q6'].forEach((q,i)=>{rect(720+i*150,240,120,110,{strokeWidth:2.4});text(q,780+i*150,312,44);});
text('waiting in a queue',940,430,42,'middle',GREY);
text('max 3 clusters',1500,560,52);
arrow([[1180,300],[1420,330],[1500,500]],{stroke:BLUE,strokeWidth:3.2});
const y=650;
highlight(90,y+300,1380,120);                   // the cost rule
[0,1,2].forEach(i=>{const x=120+i*460;rect(x,y,400,240);text('medium',x+200,y+105,52);text(`q${i+4}`,x+200,y+185,44,'middle',GREY);});
text('4 + 4 + 4 = up to 12 credits / h',120,y+385,52,'start');
text('one cluster running = 4',1500,y+120,42,'start');
text('needs enterprise',1500,y+240,44,'start');
text('more clusters do not',1500,y+340,40,'start',GREY);
text('speed up one query',1500,y+395,40,'start',GREY);
signature();
