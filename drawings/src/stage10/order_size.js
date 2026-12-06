// size: 2000x1150
// out: images/stage10/python_udfs/order_size.png
// Reader gets: ORDER_SIZE runs a Python handler inside the warehouse for each AMOUNT in cents and splits the 113 payments into 39 small, 71 medium and 3 large, where all three large payments are exactly 3000.
const ty=frame(60,60,860,420,'editor','handler size, in LEARN_WH');
lines(['def size(amount):','    if amount < 1000:','        return \'small\'','    if amount < 3000:','        return \'medium\'','    return \'large\''],100,ty+60,36,52,'start');
rect(1120,90,800,150);
text('ORDER_SIZE(AMOUNT)',1520,160,44);
text('113 payments in RAW_PAYMENTS',1520,210,34,'middle',GREY);
arrow([[1100,170],[1010,140],[930,190]],{strokeWidth:3});
text('one call per row',1520,300,34,'middle',GREY);
const x0=160, x1=1840, sx=v=>x0+v*(x1-x0)/3600, ay=760;
line(x0,ay,x1,ay,{strokeWidth:2.6});
[0,1000,2000,3000].forEach(v=>{line(sx(v),ay-14,sx(v),ay+14,{strokeWidth:2.4});text(String(v),sx(v),ay+60,34,'middle',GREY);});
text('AMOUNT in cents',x0,ay+110,34,'start',GREY);
text('small',sx(500),ay-120,44);text('39',sx(500),ay-60,44);
text('medium',sx(2000),ay-120,44);text('71',sx(2000),ay-60,44);
highlight(sx(3000)-110,ay-170,280,140);      // the boundary that decides 3 payments
text('large',sx(3000)+30,ay-120,44);text('3',sx(3000)+30,ay-60,44);
ell(sx(3000),ay,70,70,{stroke:BLUE,strokeWidth:3.4});
text('all three are exactly 3000',sx(3000),ay+150,36,'middle',BLUE);
text('amount <= 3000 for medium would leave no large payment',1000,1040,38);
signature();
