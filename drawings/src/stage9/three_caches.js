// size: 2000x1200
// out: images/stage9/caching/three_caches.png
// Reader gets: a repeated query is answered from the result cache with 0 bytes scanned, COUNT(*) from partition metadata with no warehouse, and other queries on LEARN_WH read from its local cache until it suspends, otherwise from remote storage.
text('cloud services',90,90,44,'start');
highlight(80,130,860,330);                    // the cache the exercise shows
rect(100,150,820,290);
text('result cache',510,215,46);
lines(['same query text, data unchanged','kept 24 hours, up to 31 days','0 bytes scanned'],510,280,36,52,'middle',GREY);
rect(1080,150,820,290,{strokeWidth:2.6});
text('metadata',1490,215,46);
lines(['row counts, min and max','per micro-partition',"SELECT COUNT(*) ... no warehouse"],1490,280,36,52,'middle',GREY);
line(60,520,1940,516,{strokeWidth:2,strokeDasharray:'12 14'});
text('LEARN_WH',90,600,44,'start');
cyl(160,640,440,300);
text('local disk',380,790,40);
text('warehouse cache',380,845,36,'middle',GREY);
lines(['any query on the same columns','dropped when LEARN_WH suspends','after 60 seconds idle'],1000,690,36,56,'start');
rect(1240,940,560,150,{strokeWidth:2.6});
text('remote storage',1520,1010,42);
text('a cold read',1520,1060,34,'middle',GREY);
arrow([[620,900],[900,990],[1220,1010]],{strokeWidth:2.6});
text('not cached',880,1040,34,'middle');
text('second run, same text',590,500,36,'start',BLUE);
arrow([[575,490],[540,480],[510,452]],{stroke:BLUE,strokeWidth:4});
signature();
