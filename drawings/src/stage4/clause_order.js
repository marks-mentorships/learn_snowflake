// size: 2000x1150
// out: images/stage4/qualify/clause_order.png
// Reader gets: WHERE runs before window functions exist, so it cannot see ROW_NUMBER, while QUALIFY runs right after them and can filter on RN = 1.
const steps=['FROM','WHERE','GROUP BY','HAVING','WINDOW','QUALIFY','DISTINCT','ORDER BY','LIMIT'];
const x=200,y0=110,dy=108;
highlight(x-40,y0+5*dy-70,360,100);            // QUALIFY: after the window functions
steps.forEach((s,i)=>{text(String(i+1),x-60,y0+i*dy,44,'end',GREY);text(s,x,y0+i*dy,50,'start');});
line(x-20,y0+4*dy-48,x+520,y0+4*dy-51,{strokeWidth:2,strokeDasharray:'12 12'});
text('ROW_NUMBER() is computed here',x+340,y0+4*dy,42,'start');
text('WHERE RN = 1',900,y0+dy-20,46,'start');
text('fails: RN does not exist yet',900,y0+dy+45,40,'start',GREY);
arrow([[890,y0+dy-35],[760,y0+dy-70],[480,y0+dy-20]],{strokeWidth:2.6});
text('QUALIFY RN = 1',900,y0+5*dy+20,46,'start');
text('works, and can use SELECT aliases',900,y0+5*dy+85,40,'start',GREY);
arrow([[890,y0+5*dy+5],[700,y0+5*dy+40],[480,y0+5*dy-15]],{stroke:BLUE,strokeWidth:4});
text('like HAVING for aggregates',900,y0+5*dy+145,40,'start',GREY);
signature();
