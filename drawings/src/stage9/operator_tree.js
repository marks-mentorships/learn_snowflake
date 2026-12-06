// size: 2000x1250
// out: images/stage9/query_profile/operator_tree.png
// Reader gets: the market segment query is a tree of operators read from the bottom up: two TableScans feed a Join that keeps 1,500,000 rows, an Aggregate cuts them to 5, and GET_QUERY_OPERATOR_STATS gives each operator's rows, pruning and spilling.
const node=(x,y,w,name,sub,o)=>{rect(x-w/2,y-60,w,120,o);text(name,x,y-5,42);if(sub)text(sub,x,y+40,32,'middle',GREY);};
node(520,110,360,'Result','');
node(520,300,480,'Sort','ORDER BY REVENUE DESC');
node(520,490,560,'Aggregate','out 5 rows, one per segment');
highlight(250,620,540,140);                   // the operator to check first
node(520,690,500,'Join','out 1,500,000 rows');
node(250,1000,440,'TableScan','ORDERS, 1,500,000 rows');
node(790,1000,440,'TableScan','CUSTOMER, 150,000 rows');
[[520,240,520,180],[520,430,520,370],[520,630,520,560],[300,940,440,760],[740,940,600,760]].forEach(([x1,y1,x2,y2])=>arrow([[x1,y1],[x1+(x2-x1)/2+12,(y1+y2)/2],[x2,y2]],{strokeWidth:2.6}));
text('read from the bottom up',520,1130,36,'middle',GREY);
const ty=frame(1060,140,900,760,'editor','GET_QUERY_OPERATOR_STATS');
lines(['OPERATOR_ID','OPERATOR_TYPE','PARENT_OPERATORS','OPERATOR_STATISTICS',
  '  input_rows, output_rows','  pruning: partitions_scanned','           / partitions_total','  spilling: bytes_spilled_...',
  'EXECUTION_TIME_BREAKDOWN','  overall_percentage'],1100,ty+70,34,62,'start');
arrow([[1040,700],[920,650],[790,690]],{stroke:BLUE,strokeWidth:4});
text('output_rows / input_rows',1400,1000,38,'middle',BLUE);
text('far above 1 means an exploding join',1400,1060,36,'middle',GREY);
signature();
