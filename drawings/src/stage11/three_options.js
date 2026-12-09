// size: 2000x1250
// out: images/stage11/choosing_a_dashboard/three_options.png
// Reader gets: a dashboard runs as the viewer's role, a Streamlit app as its owner's role, and a BI tool as its connection user, yet all three should read the same 99 orders from DBT_PROD.ORDERS, with the number defined once in dbt.
const cx=[360,1000,1640];
const heads=['Snowflake Dashboard','Streamlit app','BI tool outside'];
heads.forEach((h,i)=>{rect(cx[i]-300,80,600,110,{strokeWidth:2.8});text(h,cx[i],152,44);});
text('you write',90,300,36,'start',GREY);
['JSON, or tiles, or a sentence','Python','clicks and drag'].forEach((s,i)=>text(s,cx[i],360,36));
highlight(60,430,1880,200);                   // who the queries run as
text('runs as',90,470,36,'start',GREY);
[["the viewer's role","(caller's rights)"],["the owner's role","(owner's rights)"],["the tool's connection","user"]].forEach((s,i)=>{text(s[0],cx[i],530,38);text(s[1],cx[i],590,36,'middle',GREY);});
text('compute',90,700,36,'start',GREY);
['the viewer’s warehouse','the app’s query warehouse','the tool’s own connection'].forEach((s,i)=>text(s,cx[i],760,36));
text('lives in',90,850,36,'start',GREY);
['a file in a workspace','a STREAMLIT object','the tool’s server'].forEach((s,i)=>text(s,cx[i],910,36));
arrow([[360,950],[500,1020],[800,1060]],{strokeWidth:3});
arrow([[1000,960],[1000,1000],[1000,1040]],{strokeWidth:3});
arrow([[1640,950],[1500,1020],[1250,1060]],{strokeWidth:3});
rect(760,1060,480,110,{strokeWidth:2.8});
text('DBT_PROD.ORDERS',1000,1117,40);
text('99 rows, defined once in dbt',1000,1215,36,'middle',BLUE);
signature();
