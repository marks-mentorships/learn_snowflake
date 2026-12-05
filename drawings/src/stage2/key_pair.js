// size: 2000x1050
// out: images/stage2/key_pair_auth/key_pair.png
// Reader gets: the private key stays in ~/.snowflake/keys/ and only signs a token; Snowflake checks that token with the public key stored on the LEARN_SVC service user.
highlight(70,190,760,330);                     // the half that never leaves your machine
const ty=frame(60,100,780,640,'terminal','your machine');
text('~/.snowflake/keys/',100,ty+80,42,'start',GREY);
rect(110,ty+120,680,150,{strokeWidth:3});
text('learn_svc.p8',450,ty+195,54);
text('private key',450,ty+250,40,'middle',GREY);
text('chmod 600, never sent',450,ty+370,42);
text('never in the course folder',450,ty+430,40,'middle',GREY);
rect(1180,100,760,640);
text('snowflake',1560,170,42,'middle',GREY);
lines(['USER LEARN_SVC','  TYPE = SERVICE','  DEFAULT_ROLE = LEARN_READER',"  RSA_PUBLIC_KEY = '<public key>'"],1215,260,37,64);
rect(1210,520,700,150,{strokeWidth:2.4});
text('public key checks',1560,585,44);
text('the signature',1560,640,44);
arrow([[860,380],[1010,320],[1170,370]],{stroke:BLUE,strokeWidth:4});
text('JWT signed',1010,270,46,'middle',BLUE);
lines(['with the','private key'],1010,430,38,48,'middle',GREY);
text('no password, no MFA prompt: nobody is there to approve it',1000,860,42);
text('a copy of the public key lets no one in',1000,940,42,'middle',GREY);
signature();
