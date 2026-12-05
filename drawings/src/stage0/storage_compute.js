// size: 2000x1100
// out: images/stage0/what_is_snowflake/storage_compute.png
// Reader gets: storage and compute are separate, many warehouses read the same data, and an idle warehouse costs nothing.
text('compute',90,200,60,'start');
text('pay per second',90,262,40,'start',GREY);
highlight(1440,110,460,240);                    // the idle warehouse
const wh=[['bi','running'],['dbt','running'],['analysts','suspended']];
wh.forEach(([n,s],i)=>{const x=520+i*480;rect(x,120,400,210);text(n,x+200,200,56);text(s,x+200,280,46,'middle',i===2?INK:GREY);});
text('0 credits',1660,400,46);
arrow([[1860,520],[1900,450],[1840,390]],{stroke:BLUE,strokeWidth:3});
text('nobody querying',1900,580,40,'end',BLUE);
[720,1200].forEach((x,i)=>arrow([[x,340],[x+(i?40:120),470],[x+(i?60:240),640]],{strokeWidth:2.6}));
curve([[1680,430],[1560,540],[1420,640]],{strokeWidth:2.2,stroke:GREY});
text('storage',90,820,60,'start');
text('pay per TB a month',90,882,40,'start',GREY);
cyl(780,650,820,380);
text('one copy of your tables',1190,915,52);
text('read by every warehouse',1190,980,40,'middle',GREY);
signature();
