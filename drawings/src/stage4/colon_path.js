// size: 2000x1150
// out: images/stage4/variant_json/colon_path.png
// Reader gets: one event sits whole in the VARIANT column V, a colon path reads a key, :: casts it to a plain value, and a key in the wrong case returns NULL.
rect(60,80,1880,250);
text('ORDER_EVENTS . V   (VARIANT, one row per event)',100,150,40,'start',GREY);
lines(['{"order_id": 1, "event": "placed", "at": "2018-11-24T04:03:12+00:00",','  "items": [{"sku": "SKU-229", "qty": 2, "price": 88.9}]}'],100,220,38,62);
const r=(y,path,mid,out)=>{text(path,100,y,44,'start');arrow([[640,y-14],[700,y-30],[760,y-14]],{strokeWidth:2.6});
  text(mid,790,y,44,'start');if(out){arrow([[1200,y-14],[1260,y-30],[1320,y-14]],{strokeWidth:2.6});text(out,1350,y,44,'start');}};
r(470,'v:event','"placed"');
text('a VARIANT, quotes and all',1250,470,38,'start',GREY);
highlight(60,555,1400,110);                    // the cast gives a plain SQL value
r(630,'v:event::STRING','placed');
text('plain text',1250,630,38,'start',GREY);
r(790,'v:at::TIMESTAMP_NTZ','2018-11-24 04:03:12');
r(950,'v:Event','NULL');
ell(860,936,200,100,{stroke:BLUE,strokeWidth:3.4});
text('keys are case-sensitive: no error, just NULL',1000,950,38,'start',GREY);
signature();
