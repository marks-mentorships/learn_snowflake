// size: 2000x1050
// out: images/stage2/roles_grants/role_tree.png
// Reader gets: GRANT ROLE child TO ROLE parent puts LEARN_READER under LEARN_ROLE, so privileges flow up the tree to LEARN_ROLE and SYSADMIN, never down.
const bx=230,bw=560,bh=130;
const box=(y,name,sub)=>{rect(bx,y,bw,bh);text(name,bx+bw/2,y+70,58);if(sub)text(sub,bx+bw/2,y+112,36,'middle',GREY);};
highlight(bx-25,690,bw+50,bh+40);              // the new read-only role
box(80,'SYSADMIN','system role');
box(400,'LEARN_ROLE','course role');
box(710,'LEARN_READER','read-only role');
line(bx+bw/2,210,bx+bw/2,400,{strokeWidth:3});
line(bx+bw/2,530,bx+bw/2,710,{strokeWidth:3});
text('granted to',bx+bw/2+30,320,40,'start',GREY);
text('granted to',bx+bw/2+30,630,40,'start',GREY);
arrow([[160,800],[90,620],[160,470]],{stroke:BLUE,strokeWidth:4});
text("privileges flow up",60,900,44,'start',BLUE);
lines(['GRANT ROLE LEARN_READER','  TO ROLE LEARN_ROLE;'],1030,330,46,64);
text('give the child to the parent',1030,470,42,'start',GREY);
lines(['GRANT ROLE LEARN_ROLE','  TO ROLE SYSADMIN;'],1030,130,46,64);
rect(990,620,900,260,{strokeWidth:2.4});
text('LEARN_ROLE can do everything',1440,700,42);
text('LEARN_READER can do',1440,760,42);
text('LEARN_READER gains nothing back',1440,840,42,'middle',GREY);
signature();
