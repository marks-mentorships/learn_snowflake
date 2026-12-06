// size: 2000x1150
// out: images/stage8/masking_policies/secondary_roles.png
// Reader gets: with primary role LEARN_READER and secondary roles ALL, CURRENT_ROLE() sees only LEARN_READER and masks the email, while IS_ROLE_IN_SESSION('ACCOUNTADMIN') finds ACCOUNTADMIN among the secondary roles and shows it; the checker turns secondary roles off.
const ty=frame(50,90,720,640,'editor','your session');
text('primary role',90,ty+90,38,'start',GREY);
rect(90,ty+120,640,100);text('LEARN_READER',410,ty+188,44);
text('secondary roles ALL',90,ty+300,38,'start',GREY);
rect(90,ty+330,640,170,{strokeWidth:2.4,strokeDasharray:'14 12'});
lines(['ACCOUNTADMIN','every other role granted to you'],410,ty+400,38,56,'middle');
highlight(860,150,1090,250);                  // what the course policies use
rect(880,170,1050,210);
text('CURRENT_ROLE()',1405,240,46);
text("= 'LEARN_READER'",1405,300,40,'middle',GREY);
text('***MASKED***',1405,355,40);
rect(880,470,1050,250,{strokeWidth:2.6});
text("IS_ROLE_IN_SESSION('ACCOUNTADMIN')",1405,540,40);
text('TRUE',1405,600,40,'middle',GREY);
text('michael.1@example.com',1405,670,40);
arrow([[785,ty+188],[830,ty+150],[870,270]],{strokeWidth:3});
arrow([[785,ty+400],[830,ty+430],[870,590]],{strokeWidth:3});
text('primary role only',1405,425,34,'middle',GREY);
text('primary and secondary roles',1405,770,34,'middle',GREY);
text('the checker: USE ROLE LEARN_READER; USE SECONDARY ROLES NONE',1000,920,40,'middle',BLUE);
text('so only LEARN_READER is active, and CURRENT_ROLE() decides',1000,990,36,'middle',GREY);
signature();
