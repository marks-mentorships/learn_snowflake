// size: 2000x1200
// out: images/stage8/mask_email/mask_email.png
// Reader gets: the same SELECT on CUSTOMERS_PII returns the real emails to ACCOUNTADMIN and ***MASKED*** to LEARN_READER, because EMAIL_MASK decides with CURRENT_ROLE() at query time while the table keeps the real values.
rect(420,50,1160,110);
text('SELECT ID, EMAIL FROM WORK.CUSTOMERS_PII',1000,122,40);
rect(560,240,880,190,{strokeWidth:2.6});
text('EMAIL_MASK on EMAIL',1000,300,44);
lines(["CURRENT_ROLE() = 'ACCOUNTADMIN'","then val, else '***MASKED***'"],1000,355,34,46,'middle',GREY);
line(1000,170,1000,230,{strokeWidth:2.6});
arrow([[700,440],[560,500],[460,560]],{strokeWidth:3});
arrow([[1300,440],[1440,500],[1540,560]],{strokeWidth:3});
const rows=[['1','michael.1@example.com'],['2','shawn.2@example.com'],['3','kathleen.3@example.com']];
const tbl=(x,title,sub,vals)=>{text(title,x+420,620,44);text(sub,x+420,670,34,'middle',GREY);
  rect(x,700,840,330,{strokeWidth:2.6});line(x+130,700,x+130,1030,{strokeWidth:2});line(x,780,x+840,780,{strokeWidth:2});
  text('ID',x+65,755,36);text('EMAIL',x+485,755,36);
  vals.forEach((v,i)=>{text(v[0],x+65,840+i*70,38);text(v[1],x+485,840+i*70,38);});};
highlight(1210,790,700,230);                  // what LEARN_READER sees
tbl(60,'as ACCOUNTADMIN','the real values',rows);
tbl(1100,'as LEARN_READER','USE SECONDARY ROLES NONE',rows.map(r=>[r[0],'***MASKED***']));
text('all 100 rows, masked at query time',1520,1085,34,'middle',BLUE);
text('the table still stores the real emails',480,1085,34,'middle',GREY);
signature();
