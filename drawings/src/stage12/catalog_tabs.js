// size: 2000x1250
// out: images/stage12/horizon_catalog/catalog_tabs.png
// Reader gets: the Catalog page of Horizon Catalog has four tabs, only Explorer is something you can use on a trial with read-only SQL, and the other three need an external catalog, a preview feature or an ORGADMIN.
text('Horizon Catalog > Catalog',60,80,44,'start');
const T=[
 ['Explorer','browse databases, schemas, tables','shows only what your role can see','use it','read-only SQL'],
 ['Connections','metadata connectors (Tableau, Power BI)','catalog-linked database for Iceberg','read along','needs an outside catalog'],
 ['Business Ontology','agreed business terms, like net revenue','PREVIEW, private preview only','read along','not used here'],
 ['Internal Marketplace','data products other teams published','organizational listings','read along','needs an ORGADMIN'],
];
highlight(40,130-12,1900,200);                // Explorer: the tab you can use
T.forEach(([n,a,b,c,d],i)=>{const y=130+i*230;
  rect(60,y,520,176,{strokeWidth:2.8});text(n,320,y+88,42);text('tab '+(i+1),320,y+140,34,'middle',GREY);
  arrow([[590,y+88],[620,y+88],[650,y+88]],{strokeWidth:2.8});
  text(a,680,y+75,36,'start');text(b,680,y+130,36,'start',GREY);
  text(c,1560,y+75,40,'start');text(d,1560,y+130,34,'start',GREY);});
text('query a listing without mounting it: ORGDATACLOUD$<profile>$<listing>.schema.table',1000,1105,36,'middle',GREY);
text('copy the locator from the listing, never type it',1000,1165,36,'middle',BLUE);
signature();
