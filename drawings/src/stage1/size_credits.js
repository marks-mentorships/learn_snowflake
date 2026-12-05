// size: 2000x1250
// out: images/stage1/warehouses_credits/size_credits.png
// Reader gets: each size up doubles the credits per hour, and billing is per second with a 60 second minimum each time a warehouse resumes.
const S=[['x-small',1],['small',2],['medium',4],['large',8]];
const base=680,unit=60;
highlight(130,540,290,170);                     // where the course starts
S.forEach(([n,c],i)=>{const x=160+i*330,h=c*unit;
  rect(x,base-h,230,h);text(String(c),x+115,base-h-30,60);text(n,x+115,base+70,46);});
[0,1,2].forEach(i=>text('x2',160+i*330+280,base-30,44,'middle',GREY));
text('credits per hour',1700,220,52);
text('each size up',1700,300,42,'middle',GREY);
text('doubles it',1700,360,42,'middle',GREY);
const ty=860;
text('billing',80,ty+55,52,'start');
rect(330,ty,120,80,{fill:INK,fillStyle:'hachure',hachureGap:10,strokeWidth:2});
text('query runs 10 s',390,ty-20,38,'start',GREY);
rect(330,ty,620,80,{strokeWidth:3});
text('billed: 60 s minimum',640,ty+150,44);
arrow([[640,ty+170],[720,ty+250],[1000,ty+260]],{stroke:BLUE,strokeWidth:3});
text('then per second, suspended = 0',1040,ty+270,42,'start');
text('x-small for 10 min = about 0.17 credits',1880,ty+55,40,'end');
signature();
