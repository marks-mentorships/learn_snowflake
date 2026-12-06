// size: 2000x1150
// out: images/stage8/tags_classification/tag_masking.png
// Reader gets: PII = 'name' on LAST_NAME brings in PII_TAG_MASK through the tag, EMAIL keeps its own EMAIL_MASK because a column policy wins, and SYSTEM$CLASSIFY tags EMAIL with SEMANTIC_CATEGORY = 'EMAIL'.
text('CUSTOMERS_PII',1000,80,50);
const cols=[['ID',60,260],['FIRST_NAME',280,660],['LAST_NAME',680,1220],['EMAIL',1240,1940]];
cols.forEach(([n,a,b])=>{rect(a,120,b-a,100,{strokeWidth:2.6});text(n,(a+b)/2,185,42);});
text('no tag, no policy',360,300,36,'middle',GREY);
highlight(700,270,500,560);                   // masked through the tag
rect(740,300,420,130);
text("PII = 'name'",950,355,42);
text('tag on the column',950,405,32,'middle',GREY);
arrow([[950,230],[975,260],[950,292]],{strokeWidth:2.6});
rect(740,520,420,130);
text('PII_TAG_MASK',950,575,42);
text('set on the tag PII',950,625,32,'middle',GREY);
arrow([[950,440],[980,480],[950,512]],{strokeWidth:2.6});
text('LEARN_READER',950,730,38);
text('***MASKED***',950,790,38);
rect(1340,300,500,130);
text('EMAIL_MASK',1590,355,42);
text('set on the column',1590,405,32,'middle',GREY);
arrow([[1590,230],[1615,260],[1590,292]],{strokeWidth:2.6});
text('a column policy wins',1590,490,36,'middle',GREY);
text('so PII stays off EMAIL',1590,540,36,'middle',GREY);
rect(1250,640,680,170,{strokeWidth:2.4,strokeDasharray:'14 12'});
text('SNOWFLAKE.CORE.',1590,700,36);
text("SEMANTIC_CATEGORY = 'EMAIL'",1590,760,38);
text("CALL SYSTEM$CLASSIFY(..., {'auto_tag': true})",1540,930,34,'middle',BLUE);
arrow([[1590,890],[1620,860],[1590,822]],{stroke:BLUE,strokeWidth:4});
text('a new column with PII is masked',580,1000,38);
text('the moment the tag is set',580,1055,38);
signature();
