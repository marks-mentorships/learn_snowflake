// size: 2000x1200
// out: images/stage0/architecture/three_layers.png
// Reader gets: Snowflake has three layers, and each one is billed in a different way.
const L=[
  ['cloud services','login, query planning, metadata, result cache','mostly free','up to 10% of daily compute'],
  ['compute','virtual warehouses run your queries','credits per second','only while running'],
  ['storage','compressed micro-partitions, 50 to 500 MB','per TB a month','a small bill'],
];
highlight(110,440,1780,250);                    // compute: the part you pay for most
L.forEach(([n,d,c,c2],i)=>{const y=110+i*340;
  rect(130,y,1160,240);text(n,170,y+95,60,'start');text(d,170,y+175,40,'start',GREY);
  text(c,1600,y+105,52);text(c2,1600,y+170,40,'middle',GREY);});
[1,2].forEach(i=>arrow([[710,110+i*340-100],[700,110+i*340-60],[710,110+i*340]],{strokeWidth:2.4}));
text('you pay',1600,70,40,'middle',GREY);
ell(1600,575,640,210,{stroke:BLUE,strokeWidth:3});
signature();
