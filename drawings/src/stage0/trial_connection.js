// size: 2000x1250
// out: images/stage0/sign_up/trial_connection.png
// Reader gets: sign up for an Enterprise trial on AWS (30 days or $400), then the course connects through the [learn] block in ~/.snowflake/connections.toml.
rect(60,100,700,800);
text('free trial',410,200,62);
text('30 days or $400',410,300,52);
text('whichever comes first',410,360,38,'middle',GREY);
highlight(100,410,620,190);                     // the choices you cannot change later
text('edition: enterprise',130,480,48,'start');
text('cloud: aws',130,570,48,'start');
text('cannot change later',410,660,38,'middle',GREY);
text('add a card',410,770,44);
text('before stage 13',410,830,44);
const ty=frame(880,100,1060,700,'editor','~/.snowflake/connections.toml');
lines(['[learn]','account = "myorg-myaccount"','user = "YOUR_USER_NAME"','password = "YOUR_PASSWORD"',
  'authenticator = "username_password_mfa"','warehouse = "COMPUTE_WH"'],920,ty+90,38,82);
text('chmod 600, never commit it',900,870,40,'start',GREY);
arrow([[1680,810],[1710,890],[1680,975]],{stroke:BLUE,strokeWidth:3.2});
text('reads the [learn] block',1640,920,40,'end',BLUE);
rect(1440,990,480,120);text('snowflake-learn',1680,1068,48);
signature();
