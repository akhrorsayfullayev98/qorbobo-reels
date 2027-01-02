// KIR YUVISH MASHINASI
const NOM='Kir yuvish mashinasi';
const C={x:540,y:850},RT=250,RD=212;
const CL=[['shirt','#E4573D'],['sock','#F4C33B'],['towel','#3FA79B'],['shirt','#7C6BD0'],['towel','#F2F0E8'],['sock','#EE8FB0'],['shirt','#3E87D6']];
function cloth(kind,col,x,y,r,s=1,sq=1){G(()=>{X.translate(x,y);X.rotate(r);X.scale(s,s*sq);X.beginPath();
  if(kind=='shirt'){X.moveTo(-24,-46);X.quadraticCurveTo(0,-30,24,-46);X.lineTo(66,-22);X.lineTo(50,10);X.lineTo(36,0);X.quadraticCurveTo(44,30,36,54);X.quadraticCurveTo(0,64,-36,54);X.quadraticCurveTo(-30,20,-36,0);X.lineTo(-50,10);X.lineTo(-66,-22)}
  else if(kind=='sock'){X.moveTo(-18,-44);X.lineTo(18,-44);X.lineTo(20,10);X.quadraticCurveTo(54,20,50,40);X.quadraticCurveTo(44,54,8,48);X.quadraticCurveTo(-22,44,-18,4)}
  else{X.moveTo(-52,-34);X.quadraticCurveTo(0,-50,52,-32);X.quadraticCurveTo(40,0,54,34);X.quadraticCurveTo(0,26,-50,40);X.quadraticCurveTo(-38,0,-52,-34)}
  X.closePath();X.fillStyle=lg(-40,-50,40,56,mix(col,'#FFFFFF',.18),mix(col,'#14283C',.18));X.fill();X.strokeStyle=mix(col,'#14283C',.38);X.lineWidth=4;X.lineJoin='round';X.stroke();
  X.lineWidth=4;X.globalAlpha=.5;X.beginPath();if(kind=='towel'){X.moveTo(-36,-16);X.quadraticCurveTo(0,-28,38,-14);X.moveTo(-34,20);X.quadraticCurveTo(0,10,38,18)}else if(kind=='shirt'){X.moveTo(-14,-10);X.quadraticCurveTo(-8,20,-16,40);X.moveTo(14,-6);X.quadraticCurveTo(10,16,18,36)}else{X.moveTo(-16,-30);X.lineTo(18,-30)}X.stroke()})}
// aylanma harakat: devor bo'ylab ko'tariladi, tepadan tushadi (soat mili bo'yicha)
function tumble(u){const R=RD-58,top=2.35;if(u<.58){const a=Math.PI/2+.25+io(u/.58)*.0+(u/.58)*top;return[Math.cos(a)*R,Math.sin(a)*R,a]}
  const k=(u-.58)/.42,a=Math.PI/2+.25+top,x0=Math.cos(a)*R,y0=Math.sin(a)*R,x1=Math.cos(Math.PI/2+.25)*R,y1=Math.sin(Math.PI/2+.25)*R;return[lerp(x0,x1+30*Math.sin(k*Math.PI)*3,k),lerp(y0,y1,k*k*.85+k*.15)-46*Math.sin(k*Math.PI)*(1-k),a+k*2.4]}
function clothes(mode,tt,n=7,k=1){for(let i=0;i<n;i++){const[kind,col]=CL[i%7];
  const rest=[(i-3)*46+(i%2?14:-10),RD-66-(i%3)*34-Math.pow(Math.abs(i-3),2)*7,i*1.3];
  let p;if(mode=='rest')p=rest;else{const u=(tt/1.75+i/n)%1;const q=tumble(u);p=k<1?[lerp(rest[0],q[0],k),lerp(rest[1],q[1],k),lerp(rest[2],q[2],k)]:q}
  cloth(kind,col,C.x+p[0],C.y+p[1],p[2],1.02)}}
function drum(a,blur=0){ // g'ilof ichidagi teshikli baraban
  disc(C.x,C.y,RD,rg(C.x-50,C.y-70,20,RD,'#AEBDC9','#7F92A2','#5E7385'));
  const n=blur>.3?3:1;for(let g=0;g<n;g++)G(()=>{X.globalAlpha=(blur>.3?.35:1);X.translate(C.x,C.y);X.rotate(a-g*.07);
    X.fillStyle='rgba(20,40,60,.55)';for(const[r,m]of[[186,40],[158,34],[130,28]])for(let i=0;i<m;i++){const b=i/m*TAU+r;if(blur>.3){X.beginPath();X.arc(0,0,r,b,b+.1);X.strokeStyle='rgba(20,40,60,.4)';X.lineWidth=7;X.stroke()}else{X.beginPath();X.arc(Math.cos(b)*r,Math.sin(b)*r,5,0,TAU);X.fill()}}
    for(let i=0;i<3;i++){X.save();X.rotate(i*TAU/3);X.beginPath();X.moveTo(RD-4,-34);X.quadraticCurveTo(RD-62,0,RD-4,34);X.closePath();X.fillStyle=lg(RD-60,-30,RD,30,'#E6EDF2','#93A5B3');X.fill();X.restore()}
    for(let i=0;i<5;i++){X.save();X.rotate(i*TAU/5);X.fillStyle='rgba(255,255,255,.12)';X.fillRect(14,-9,96,18);X.restore()}disc(0,0,26,'#8FA2B1','#5E7385',5)});
  disc(C.x,C.y,RD,null,'#DCE6ED',10)}
function tubPath(g=0){const r=RT-g;X.beginPath();const a0=Math.PI/2-.48,a1=Math.PI/2+.48;X.arc(C.x,C.y,r,a1,a0+TAU);X.lineTo(C.x+Math.cos(a0)*r,C.y+r+34-g);X.lineTo(C.x+Math.cos(a1)*r,C.y+r+34-g);X.closePath()}
function water(level,dirt,tt,churn=0){ // level 0..1
  if(level<=.01)return;const bot=C.y+RT+34,y=lerp(bot,C.y+RD-96,level);G(()=>{tubPath(8);X.clip();X.beginPath();X.moveTo(C.x-RT,bot+10);for(let x=-RT;x<=RT;x+=10)X.lineTo(C.x+x,y+Math.sin(x*.03+tt*5)*(4+churn*7)+Math.sin(x*.055-tt*7)*(2+churn*5));X.lineTo(C.x+RT,bot+10);X.closePath();const a=mix('#38A9EE','#8B8468',dirt),b=mix('#0F6FC4','#5F5B48',dirt);X.globalAlpha=.66;X.fillStyle=lg(0,y,0,bot,a,b);X.fill();X.globalAlpha=.8;X.strokeStyle=mix('#CFEFFF','#D8D2BC',dirt);X.lineWidth=5;X.stroke()})}
function legs(dx=0,turn=0){for(const[x,d]of[[250,0],[830,dx]]){box(x-13,1238,26,20,3,'#6B7B88');box(x-32,1254-d,64,16,6,'#22384D');G(()=>{X.fillStyle='#8FA0AD';for(let i=0;i<4;i++){const u=((i/4+turn)%1)*52-26;X.fillRect(x+u-3,1256-d,6,12)}})}}
function shell(){shadow(540,1276,400,34,.35);legs();box(200,430,680,820,34,lg(200,0,880,0,'#FFFFFF','#F4F8FA','#D5DFE6'),'#B9C7D1',4)}
function strip(o={}){ // boshqaruv paneli
  X.fillStyle='rgba(20,40,60,.14)';X.fillRect(202,562,676,4);
  if(o.open){box(232,452,190,92,12,'#1F3448','#B9C7D1',5);G(()=>{rr(236,456,182,84,9);X.clip();const pk=1-(o.wash||0);X.fillStyle='#F7FBFF';X.beginPath();X.moveTo(236,540);X.quadraticCurveTo(300,540-62*pk,345,540-30*pk);X.quadraticCurveTo(390,540-44*pk,420,540);X.fill();if(o.valve>0){X.globalAlpha=.75*o.valve;X.fillStyle='#38A9EE';X.fillRect(236,514,182,30)}})}
  else{box(232,452,190,92,12,'#EEF3F6','#B9C7D1',4);box(276,500,102,18,9,'#C5D1DA')}
  disc(540,497,42,lg(500,455,580,540,'#FFFFFF','#C9D5DD'),'#AEBDC8',4);G(()=>{X.translate(540,497);X.rotate(o.dial??.6);box(-4,-38,8,24,4,'#E4573D')});
  box(640,464,200,66,12,'#14283C');txt(o.disp||'60°',740,514,44,'#7FE3FF','center',700)}
function door(o={}){const r=222;disc(C.x,C.y,r+18,lg(330,620,760,1080,'#FFFFFF','#A9B9C5'),'#9DAEBB',4);disc(C.x,C.y,r-18,'#20364B');
  G(()=>{X.beginPath();X.arc(C.x,C.y,r-22,0,TAU);X.clip();X.fillStyle=rg(C.x,C.y,20,r,'#4D6579','#1B3044');X.fillRect(300,600,500,500);if(!o.empty){X.translate(C.x,C.y);X.scale(.94,.94);X.translate(-C.x,-C.y);clothes(o.mode||'tumble',o.t||0,7,o.k??1);water(.62,0,o.t||0,.6)}});
  if(o.hot>0){G(()=>{X.globalAlpha=o.hot*.75;disc(C.x,C.y,r-22,rg(C.x,C.y,30,r,[0,'rgba(255,120,40,.55)'],[1,'#E8361C']))})}
  G(()=>{X.globalAlpha=.3;X.strokeStyle=WHITE;X.lineWidth=22;X.lineCap='round';X.beginPath();X.arc(C.x,C.y,r-58,3.5,4.35);X.stroke();X.beginPath();X.arc(C.x,C.y,r-58,4.55,4.68);X.stroke()});
  box(C.x+r-4,C.y-46,34,92,14,lg(C.x+r,0,C.x+r+34,0,'#FFFFFF','#AFBECA'),'#9DAEBB',4)}
function hatch(k=0){box(716,1152,124,74,10,'#E3EAEF','#B3C2CD',4);if(k>0)G(()=>{box(716,1152,124,74,10,'#2A4054');disc(778,1189,28,'#55C7B6','#14283C',4)})}
function front(o={}){shell();strip(o);door(o);hatch(o.hatch||0)}
function spring(x0,y0,x1,y1,n,w){X.beginPath();X.moveTo(x0,y0);for(let i=1;i<n;i++){const k=i/n;X.lineTo(lerp(x0,x1,k)+(i%2?w:-w),lerp(y0,y1,k))}X.lineTo(x1,y1);X.strokeStyle='#B7C6D2';X.lineWidth=8;X.lineJoin='round';X.stroke()}
function inside(s){ // kesim ko'rinishi
  G(()=>{rr(222,572,636,660,20);X.fillStyle=lg(0,572,0,1232,'#2C465D','#1B3145');X.fill();X.clip();
    const jx=s.spin>.1?Math.sin(s.t*70)*3*s.spin:0,jy=s.spin>.1?Math.cos(s.t*61)*2*s.spin:0;
    spring(300,572,372+jx,690+jy,11,13);spring(780,572,708+jx,690+jy,11,13);
    X.strokeStyle='#8296A6';X.lineWidth=22;X.lineCap='round';X.beginPath();X.moveTo(404+jx,1056+jy);X.lineTo(330,1232);X.moveTo(676+jx,1056+jy);X.lineTo(750,1232);X.stroke();
    // motor va tasma
    const M=[650,1180];X.strokeStyle='#0E1C2A';X.lineWidth=12;X.globalAlpha=.9;X.beginPath();X.moveTo(M[0]-30,M[1]-16);X.lineTo(C.x-150,C.y+70);X.moveTo(M[0]+30,M[1]-12);X.lineTo(C.x+165,C.y+10);X.stroke();X.globalAlpha=1;
    // suv keladigan naycha
    pipe([[330,572],[330,608],[362,636],[372,676]],30,'#5B7285','#8DA2B2');flow([[330,560],[330,608],[362,636],[376,690]],20,'#38A9EE',s.t,s.valve);
    // chiqish
    pipe([[470,1128],[440,1150],[392,1180]],34,'#5B7285','#8DA2B2');pipe([[330,1180],[262,1180],[246,1120],[246,560]],26,'#5B7285','#8DA2B2');
    const dc=mix('#38A9EE','#9A906C',s.dirt);flow([[470,1128],[440,1150],[392,1180]],24,dc,s.t,s.pump);flow([[330,1180],[262,1180],[246,1120],[246,560]],17,dc,s.t,s.pump);
    G(()=>{X.translate(jx,jy);tubPath();X.fillStyle='#3E596F';X.fill();X.strokeStyle='#A9BBC8';X.lineWidth=12;X.stroke();
      water(s.level,s.dirt,s.t,s.churn||0);drum(s.a,s.spin);
      if(s.spin>.5){for(let i=0;i<14;i++){const b=s.a*.9+i/14*TAU;for(let g=0;g<3;g++)G(()=>{X.globalAlpha=.4;cloth(CL[i%7][0],CL[i%7][1],C.x+Math.cos(b-g*.1)*(RD-40),C.y+Math.sin(b-g*.1)*(RD-40),b+Math.PI/2,.9,.62)})}}
      else clothes('tumble',s.tt,7,s.mv??1);
      water(s.level,s.dirt,s.t,s.churn||0);
      // siqishda tomchilar
      if(s.spin>.5)for(let i=0;i<46;i++){const u=(s.t*3.2+rnd(i))%1,b=rnd(i+50)*TAU,r=lerp(RD+4,RT-8,u);G(()=>{X.globalAlpha=(1-u)*.95;X.translate(C.x+Math.cos(b)*r,C.y+Math.sin(b)*r);X.rotate(b);box(-13,-4,26,8,4,'#7CCBFA')})}
      // kir zarralari
      if(s.soil>0)for(let i=0;i<26;i++){const u=(s.t*.55+rnd(i))%1;G(()=>{X.globalAlpha=s.soil*Math.sin(u*Math.PI);disc(C.x-150+rnd(i+9)*300+Math.sin(s.t*2+i)*12,C.y+RD-120+u*110,5+rnd(i)*4,'#6B5636')})}
      // isitgich
      const hc=mix('#8C9CA8','#FF5A1F',s.heat);if(s.heat>.05){G(()=>{X.globalAlpha=s.heat*(.75+.25*Math.sin(s.t*9));X.fillStyle=rg(C.x,C.y+RT+12,5,150,[0,'rgba(255,120,30,.95)'],[1,'rgba(255,120,30,0)']);X.fillRect(C.x-170,C.y+RT-110,340,190)})}
      X.strokeStyle=hc;X.lineWidth=13;X.lineCap='round';X.beginPath();for(let i=0;i<5;i++){const x=C.x-88+i*44;i?X.lineTo(x,C.y+RT+(i%2?22:-2)):X.moveTo(x,C.y+RT-2)}X.lineJoin='round';X.stroke();
      if(s.heat>.3)for(let i=0;i<9;i++){const u=(s.t*.9+rnd(i+3))%1;G(()=>{X.globalAlpha=s.heat*(1-u)*.9;disc(C.x-90+rnd(i)*180,C.y+RT-4-u*64,5+4*rnd(i+7),null,'#FFE0C2',3)})}
    });
    // motor
    disc(M[0],M[1],46,rg(M[0]-14,M[1]-16,4,50,'#F0B23C','#B56F12'),'#FFD98A',4);G(()=>{X.translate(...M);X.rotate(s.a*7);for(let i=0;i<4;i++){X.rotate(TAU/4);box(10,-5,24,10,4,'#5E3808')}disc(0,0,12,'#FFE9BC')});
    // nasos
    disc(362,1180,40,rg(350,1166,4,46,'#58D0BE','#1B7F73'),'#A9F0E4',4);G(()=>{X.translate(362,1180);X.rotate(s.pumpA||0);for(let i=0;i<4;i++){X.rotate(TAU/4);X.beginPath();X.ellipse(16,0,15,7,.5,0,TAU);X.fillStyle='#EafffA'.toUpperCase();X.fill()}});
  });rr(222,572,636,660,20);X.strokeStyle='#B9C7D1';X.lineWidth=6;X.stroke()}
function person(x,y,h,col,skin,o={}){ // oddiy figura: y - oyoq osti
  const s=h/100;G(()=>{X.translate(x,y+(o.bob||0));X.scale(s*(o.flip?-1:1),s);X.lineCap='round';X.lineJoin='round';const big=o.baby;
   X.strokeStyle='#2B4258';X.lineWidth=big?13:10;const st=(o.walk||0);X.beginPath();X.moveTo(-5,-34);X.lineTo(-6+st*9,-4);X.moveTo(5,-34);X.lineTo(6-st*9,-4);X.stroke();
   X.strokeStyle='#14283C';X.lineWidth=big?10:8;X.beginPath();X.moveTo(-6+st*9,-4);X.lineTo(st*9,-4);X.moveTo(6-st*9,-4);X.lineTo(13-st*9,-4);X.stroke();
   X.beginPath();if(big)X.roundRect(-15,-62,30,36,13);else X.roundRect(-14,-76,28,48,12);X.fillStyle=col;X.fill();
   const sy=big?-54:-69;X.strokeStyle=mix(col,'#14283C',.15);X.lineWidth=big?9:8;X.beginPath();X.moveTo(8,sy+2);X.lineTo(...(o.hand||[16,-40]));X.stroke();disc(...(o.hand||[16,-40]),big?5:4.4,skin);
   const hr=big?18:11,hy=big?-78:-88;disc(0,hy,hr,skin);X.beginPath();X.arc(0,hy-1,hr+1,Math.PI*.95,Math.PI*1.98);X.quadraticCurveTo(hr*.2,hy-hr*.35,-hr,hy);X.fillStyle=o.hair||'#3A2A20';X.fill();disc(hr*.5,hy+hr*.15,hr*.11,INK)})}
function plug(x,y,s=1){G(()=>{X.translate(x,y);X.scale(s,s);box(-118,-13,46,10,5,'#B9C2C9');box(-118,11,46,10,5,'#B9C2C9');box(-74,-46,92,92,22,lg(0,-46,0,46,'#40566A','#1C3044'),'#14283C',4);box(14,-24,40,48,10,'#2A4054')})}
function socket(x,y,r,o={}){box(x-r*1.3,y-r*1.3,r*2.6,r*2.6,r*.3,lg(x-r,y-r,x+r,y+r,'#FFFFFF','#DDE6EC'),'#B9C7D1',4);disc(x,y,r,rg(x,y-r*.3,r*.1,r,'#D3DDE4','#F2F6F8'),'#B3C2CD',5);disc(x-r*.36,y,r*.11,INK);disc(x+r*.36,y,r*.11,INK);const g=o.gr||0;G(()=>{if(g>0){X.shadowColor='#2FBF6B';X.shadowBlur=40*g}box(x-r*.15,y-r*1.02,r*.3,r*.3,6,mix('#A9B4BC','#2FBF6B',g));box(x-r*.15,y+r*.72,r*.3,r*.3,6,mix('#A9B4BC','#2FBF6B',g))})}
