// size: 2000x1150
// out: images/stage3/put_files/local_to_table.png
// Reader gets: PUT copies the three local CSV files into @LEARN_SNOWFLAKE.RAW.LANDING as gzip files, and COPY INTO then loads them into the RAW tables as 100, 99 and 113 rows.
const files=['raw_customers.csv','raw_orders.csv','raw_payments.csv'];
const ty=frame(40,120,520,520,'terminal','data/');
files.forEach((f,i)=>{rect(80,ty+50+i*130,440,100,{strokeWidth:2.4});text(f,300,ty+115+i*130,38);});
text('your machine',300,720,44);
arrow([[580,380],[640,330],[710,380]],{stroke:BLUE,strokeWidth:4});
text('PUT',645,290,54,'middle',BLUE);
highlight(720,140,600,500);                    // the stage: files wait here, gzipped
rect(730,120,580,520);
text('@LEARN_SNOWFLAKE',1020,190,40);
text('.RAW.LANDING',1020,240,40);
files.forEach((f,i)=>{text(f+'.gz',1020,350+i*100,40);});
text('AUTO_COMPRESS = TRUE',1020,720,38,'middle',GREY);
arrow([[1330,380],[1390,330],[1450,380]],{strokeWidth:3});
lines(['COPY','INTO'],1390,250,40,46,'middle');
const tabs=[['RAW_CUSTOMERS',100],['RAW_ORDERS',99],['RAW_PAYMENTS',113]];
tabs.forEach(([t,n],i)=>{const y=150+i*165;rect(1470,y,480,130);text(t,1710,y+60,40);text(n+' rows',1710,y+108,38,'middle',GREY);});
text('LEARN_SNOWFLAKE.RAW',1710,720,38,'middle',GREY);
text('this exercise: PUT',300,880,42);
text('next lesson: COPY INTO',1710,880,42);
text('LIST @LEARN_SNOWFLAKE.RAW.LANDING;  shows the three .csv.gz files',1000,1010,38,'middle',GREY);
signature();
