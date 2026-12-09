// size: 2000x1250
// out: images/stage12/marketplace/share_vs_listing.png
// Reader gets: a direct share reaches named accounts in the same region, a listing adds a description, examples and terms and reaches other regions, other clouds and the Marketplace, and a trial account can share but cannot publish on the Marketplace.
text('direct share',500,95,48);
text('listing',1480,95,48);
rect(60,150,880,360,{strokeWidth:2.4,strokeDasharray:'14 12'});
text('one region',500,205,38,'middle',GREY);
rect(120,270,300,130,{strokeWidth:2.6});
text('provider',270,350,40);
rect(580,270,300,130,{strokeWidth:2.6});
text('consumer',730,350,40);
arrow([[430,335],[500,325],[570,335]],{strokeWidth:3.2});
text('accounts you name',500,455,36,'middle',GREY);
rect(1000,150,940,360,{strokeWidth:2.6});
rect(1030,270,260,130,{strokeWidth:2.6});
text('provider',1160,350,40);
highlight(1340,210,300,250);                  // the listing page is what a share lacks
rect(1360,225,260,220,{strokeWidth:2.6});
text('listing',1490,285,40);
lines(['description','examples','terms'],1490,335,34,38,'middle',GREY);
arrow([[1300,335],[1330,330],[1350,330]],{strokeWidth:3});
['region B','cloud C','Marketplace'].forEach((s,i)=>{rect(1680,185+i*105,235,85,{strokeWidth:2.4});text(s,1797,244+i*105,34);
  arrow([[1630,330],[1670,260+i*100],[1680,228+i*105]],{strokeWidth:2.6});});
lines(['the same region only','no page for consumers'],500,590,38,60,'middle');
lines(['other regions and clouds too','free or paid, private or public'],1470,590,38,60,'middle');
line(60,750,1940,746,{strokeWidth:2,strokeDasharray:'12 14'});
text('on a trial account',1000,830,46);
text('can share with named consumers',500,930,38);
text('cannot list on the Marketplace',1500,930,38,'middle',BLUE);
text('to publish you need a full Capacity or On Demand account',1000,1040,36,'middle',GREY);
text('To get a listing as a consumer: ACCOUNTADMIN, or CREATE DATABASE and IMPORT SHARE',1000,1110,34,'middle',GREY);
signature();
