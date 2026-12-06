// size: 2000x1150
// out: images/stage6/tasks/task_graph.png
// Reader gets: EXECUTE TASK starts the suspended root GRAPH_ROOT once, and the child GRAPH_CHILD runs after it only because it was resumed; a suspended child is skipped.
text('EXECUTE TASK GRAPH_ROOT',420,110,44,'middle',BLUE);
arrow([[420,140],[450,200],[420,260]],{stroke:BLUE,strokeWidth:4});
rect(170,270,500,190);
text('GRAPH_ROOT',420,345,50);
text('suspended, no schedule',420,410,36,'middle',GREY);
arrow([[420,470],[450,540],[420,610]],{strokeWidth:3});
text('AFTER',490,560,40,'start',GREY);
highlight(150,600,540,230);                    // the child must be resumed
rect(170,620,500,190);
text('GRAPH_CHILD',420,695,50);
text('resumed',420,760,40);
arrow([[680,715],[760,690],[840,715]],{strokeWidth:3});
rect(860,640,430,150,{strokeWidth:2.6});
text('INSERT INTO',1075,700,38);
text('GRAPH_RUNS',1075,755,40);
text('one row per run',1075,850,36,'middle',GREY);
rect(1360,250,560,520,{strokeWidth:2.4});
text('the rules',1640,320,44);
lines(['only the root has','  a schedule','EXECUTE TASK works','  only on the root','a suspended child','  is skipped','suspend the root before','  recreating a task'],1400,400,36,46);
text('root stays suspended: nothing runs it but you',1000,1000,40,'middle',GREY);
signature();
