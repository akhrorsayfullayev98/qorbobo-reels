const GAPS=__GAPS__;const DUR=__DUR__;const ANK=__ANK__;
const S=o=>{let w=ANK[ANK.length-1][1]+o-ANK[ANK.length-1][0];for(let i=1;i<ANK.length;i++)if(o<=ANK[i][0]){const[a,b]=ANK[i-1],[c,d]=ANK[i];w=b+(d-b)*(o-a)/(c-a);break}let d=0;for(const[a,g]of GAPS)if(w>a)d+=g;return w+d};
const TH=[
 {title:'Qanday ishlaydi',wall:'#A9D3EA',floor:'#6E9DB8',ink:INK,ink2:'#2E4F69'},
 {title:'Qanday oʻrnatiladi',wall:'#F5CF7A',floor:'#C79742',ink:INK,ink2:'#6B4E14'},
 {title:'Foydali tomonlari',wall:'#A8DBB0',floor:'#6BA777',ink:INK,ink2:'#28543A'},
 {title:'Ehtiyot boʻling',wall:'#F4A08C',floor:'#BC6754',ink:INK,ink2:'#6E2618'}];
const B=[S(4.85)-.15,S(22.85)-.45,S(43.35)-.45,S(49.62)-.45,S(62.45)-.5];
const SEG=[0,1,2,3].map(i=>({a:B[i],b:B[i+1]}));
const CAP=[[0,2.95,'Kir yuvish mashinasi ichida|nima sodir boʻladi?'],[3.49,4.8,'Ichiga qaraymiz'],
[4.9,7.1,'Suv kukun qutichasidan oʻtib,'],[7.35,8.25,'bakka tushadi'],[8.42,10.4,'Pastdagi isitgich|suvni isitadi'],[10.7,12.2,'Motor barabanni aylantiradi'],[12.42,13.7,'Kiyimlar koʻtariladi,'],[13.85,14.95,'suvga qaytib tushadi,'],[15.02,16.3,'dogʻlar shunday ketadi'],[16.46,18.6,'Nasos iflos suvni|haydab chiqaradi'],[18.9,20.95,'Baraban juda tez aylanib,'],[21.05,22.8,'kiyimdagi suvni siqadi'],
[22.9,23.65,'Endi oʻrnatish'],[23.84,24.6,'Eng muhimi:'],[24.8,27.65,'orqasidagi tashish|boltlarini yechib oling'],[27.9,30.2,'Tekis va qattiq|polga qoʻying'],[30.29,32.6,'Oyoqchalarini burab,|qimirlamaydigan qiling'],[32.85,34.45,'Suv shlangini|joʻmrakka ulang'],[34.75,36.0,'Chiqarish shlangi uchi'],[36.0,39.7,'poldan 60–90 sm|balandda tursin'],[39.95,41.8,'Yerga ulangan|rozetkaga tiqing'],[41.93,43.25,'Uzaytirgich ishlatmang'],
[44.55,46.5,'Vaqt va kuch tejaladi'],[46.56,47.9,'Suvni oʻzi isitadi'],[48.02,49.58,'Kiyim tezroq quriydi'],
[50.66,53.4,'Kichik bolalarni mashina|yonida yolgʻiz qoldirmang'],[53.5,54.9,'Ichiga kirib olishi mumkin'],[55.1,57.0,'Issiq yuvishda|eshik oynasi qiziydi'],[57.12,57.76,'Ushlamang'],[58.0,59.93,'Barabanni haddan tashqari|toʻldirmang'],[60.12,62.4,'Filtrni tozalashdan oldin|rozetkadan uzing'],
[62.5,64.75,'Saqlab qoʻying,|sotib olganda kerak boʻladi'],[65.05,67.1,'Keyingi videoda: muzlatkich']].map(c=>[S(c[0]),S(c[1]),c[2]]);

function hook(t){room({wall:'#A9D3EA',floor:'#6E9DB8'});const k=E(t,0,.5,out);G(()=>{X.translate(0,(1-k)*30);front({t:t+2,disp:'60°'})});
  G(()=>{txt('Kir yuvish',70,290,112,INK);txt('mashinasi',70,392,112,INK)})}
function works(t){const s0=B[0],v0=S(4.95);room(TH[0]);
  const fill=E(t,S(7.2),S(9.6)),drain=E(t,S(16.7),S(18.7)),run=S(10.75),spinS=S(18.95);
  const spin=E(t,spinS,spinS+.9),heat=E(t,S(8.5),S(9.1))*(1-E(t,S(10.7),S(11.6)));
  const mv=E(t,run-.1,run+.9);let a=0;{const w=2.3;const r=Math.max(0,t-run);a=w*Math.max(0,r-.4*(1-Math.exp(-r*2.5)));const q=Math.max(0,t-spinS);a+=q<.9?q*q*13:(.9*.9*13+(q-.9)*23)}
  const level=fill*(1-drain),dirt=E(t,S(11.8),S(16.2)),pump=E(t,S(16.5),S(16.9))*(1-E(t,S(22.4),S(23.2)));
  const st={t,tt:Math.max(0,t-run),a,level,dirt,heat,spin,mv,valve:E(t,v0,v0+.5)*(1-E(t,S(9.3),S(9.8))),pump,pumpA:Math.max(0,t-S(16.5))*16,churn:mv*(1-spin),soil:E(t,S(12.4),S(13.2))*(1-E(t,S(16.2),S(17)))};
  shell();
  const disp=t>spinS?'1000':t>S(8.5)?Math.round(lerp(15,60,E(t,S(8.5),S(10.6))))+'°':'60°';
  strip({open:true,wash:E(t,S(5.6),S(7.6)),valve:st.valve,disp});
  inside(st);
  // tashqariga chiqish va kirish naychalari
  pipe([[246,556],[246,500],[226,486],[150,486],[120,520],[120,1290]],24,'#D5DFE6','#8FA2B1');flow([[246,556],[246,500],[226,486],[150,486],[120,520],[120,1290]],16,mix('#38A9EE','#9A906C',dirt),t,pump);
  label('Kukun qutichasi',450,640,340,540,P(t,S(5.5),S(5.9))*(1-P(t,S(8.2),S(8.4))));
  label('Bak',740,690,690,760,P(t,S(7.45),S(7.8))*(1-P(t,S(10.4),S(10.7))));
  label('Isitgich',740,1090,618,1118,P(t,S(8.9),S(9.3))*(1-P(t,S(10.5),S(10.8))));
  label('Motor',790,1180,690,1180,P(t,S(10.7),S(11.1))*(1-P(t,S(13.6),S(13.9))));
  label('Baraban',720,640,660,720,P(t,S(11.1),S(11.5))*(1-P(t,S(13.6),S(13.9))));
  label('Nasos',400,1060,366,1150,P(t,S(16.8),S(17.2))*(1-P(t,S(18.8),S(19.1))));
  label('daqiqasiga ~1000 marta',540,850,540,850,P(t,S(19.7),S(20.1))*(1-P(t,S(22.5),S(22.8))));
}
function reveal(t){const k=E(t,S(3.55),S(4.75));if(k<=0)return hook(t);hook(t);G(()=>{X.beginPath();X.arc(C.x,C.y,k*1350,0,TAU);X.clip();works(t)});if(k<1)disc(C.x,C.y,k*1350,null,'rgba(255,255,255,.85)',14)}
function spanner(x,y,r){G(()=>{X.translate(x,y);X.rotate(r);box(20,-17,230,34,17,lg(0,-17,0,17,'#F2F6F8','#8C9DAA'),'#5F7383',4);X.beginPath();X.arc(0,0,44,.5,TAU-.5);X.lineTo(14,-12);X.lineTo(-6,-12);X.lineTo(-6,12);X.lineTo(14,12);X.closePath();X.fillStyle=lg(0,-44,0,44,'#F2F6F8','#8C9DAA');X.fill();X.strokeStyle='#5F7383';X.lineWidth=4;X.stroke()})}
function bolt(x,y,r,s=1){G(()=>{X.translate(x,y);X.scale(s,s);X.rotate(r);X.beginPath();for(let i=0;i<6;i++)X.lineTo(Math.cos(i*TAU/6)*25,Math.sin(i*TAU/6)*25);X.closePath();X.fillStyle=rg(-8,-8,2,28,'#FF8A5C','#C9371B');X.fill();X.strokeStyle='#7E1E0C';X.lineWidth=4;X.stroke();disc(0,0,9,'#7E1E0C')})}
function instBack(t){shadow(540,1276,400,34,.35);legs();box(200,430,680,820,26,lg(200,0,880,0,'#D9E2E8','#C3CFD8'),'#98A9B6',4);box(244,520,592,680,22,lg(0,520,0,1200,'#CDD8E0','#B4C3CE'),'#9FB0BD',4);
  for(let i=0;i<9;i++)box(452+i*20,1120,9,50,4,'#8193A1');disc(330,482,20,'#3C88D0','#1D4E80',5);disc(750,482,20,'#8193A1','#566977',5);
  G(()=>{X.setLineDash([22,16]);disc(540,850,250,null,'#7F93A2',5)});txt('orqa tomoni',540,866,46,'#566B7B','center',600);
  const pos=[[345,665],[735,665],[735,1035],[345,1035]],t0=S(24.85),d=.72;
  pos.forEach(([x,y],i)=>{const a=t0+i*d,tw=P(t,a+.08,a+.5),fly=P(t,a+.5,a+1.15);disc(x,y,31,'#4A5E6E','#8698A6',5);if(fly<1){const sgn=x<540?-1:1;G(()=>{X.globalAlpha=1-P(fly,.75,1);bolt(x+sgn*fly*130,y-Math.sin(fly*Math.PI)*90+fly*fly*330,-tw*9-fly*4,1+.35*Math.sin(Math.min(1,fly*1.4)*Math.PI))})}else disc(x,y,16,'#1F3040')});
  for(let i=0;i<4;i++){const a=t0+i*d;if(t>=a-.25&&t<a+d-.25){const k=E(t,a-.25,a+.08),q=pos[i],p=i?pos[i-1]:[1180,500];spanner(lerp(p[0],q[0],k),lerp(p[1],q[1],k),-.5-P(t,a+.08,a+.5)*3.2)}}
  label('Tashish boltlari',540,600,360,650,P(t,S(24.2),S(24.55))*(1-P(t,S(27.3),S(27.6))),{bg:'#C9371B',col:WHITE,line:'#C9371B'})}
function level(x,y,w,off){box(x-w/2,y-32,w,64,14,lg(0,y-32,0,y+32,'#FFC93C','#E39A10'),'#8F5F06',4);box(x-92,y-21,184,42,21,lg(0,y-21,0,y+21,'#D9FF7A','#96D12B'),'#5E8418',4);X.fillStyle='#4C6B12';X.fillRect(x-32,y-21,4,42);X.fillRect(x+28,y-21,4,42);box(x-24+off,y-16,48,24,12,'rgba(255,255,255,.9)')}
function instLevel(t){const t1=S(30.3),t2=S(32.2),k=E(t,t1,t2);const drop=E(t,S(27.75),S(28.3),out);const tilt=(1-k)*.030,w=Math.sin(t*15)*.008*(1-k);
  G(()=>{X.translate(250,FLOOR);X.rotate(tilt*(1)+w);X.translate(-250,-FLOOR);X.translate(0,(drop-1)*40);X.translate(540,FLOOR);X.scale(.9,.9);X.translate(-540,-FLOOR);front({empty:true,disp:'--'});level(540,394,420,(1-k)*-46+w*900)});
  // burilayotgan oyoqcha
  const kk=P(t,t1,t1+.3)*(1-P(t,t2+.1,t2+.4));if(kk>0)G(()=>{X.globalAlpha=kk;X.strokeStyle='#C9371B';X.lineWidth=12;X.lineCap='round';const a=t*5;for(const q of[0,Math.PI]){X.beginPath();X.ellipse(801,1264,74,26,0,a+q,a+q+1.9);X.stroke()}});
  check(830,520,62,P(t,t2+.05,t2+.45))}
function instHose(t){ // yon ko'rinish, 1 sm = 7.65 px
  const mx=70,mw=400,my=620;shadow(mx+mw/2,1276,250,28,.35);box(mx,my,mw,630,24,lg(mx,0,mx+mw,0,'#FFFFFF','#CCD8E0'),'#AEBDC8',4);box(mx-16,770,18,230,9,'#AEBDC8');for(const x of[mx+50,mx+mw-50]){box(x-12,1248,24,10,2,'#6B7B88');box(x-26,1255,52,15,5,'#22384D')}txt('yon tomoni',mx+mw/2,950,40,'#8193A1','center',600);
  // devor
  box(984,430,110,840,0,lg(984,0,1080,0,'#D9A94B','#B98629'));X.fillStyle='rgba(20,40,60,.25)';X.fillRect(980,430,6,840);
  // jo'mrak
  const k1=E(t,S(32.8),S(33.9));box(880,508,108,30,8,lg(0,508,0,538,'#F4F8FA','#8395A3'),'#6A7C8A',3);box(868,500,40,70,8,lg(868,0,908,0,'#F4F8FA','#8395A3'),'#6A7C8A',3);box(858,470,60,18,9,'#3C88D0');box(882,484,12,20,2,'#6A7C8A');
  const tip=[lerp(700,888,k1),lerp(800,588,k1)];const hp=[[472,690],[560,690],[610,lerp(820,760,k1)],[lerp(660,800,k1),lerp(900,790,k1)],[tip[0],tip[1]+110],[tip[0],tip[1]+14]];pipe(hp,22,'#E9EFF3','#8FA2B1');box(tip[0]-24,tip[1]-14,48,40,8,'#3C88D0','#1D4E80',4);flow(hp.slice().reverse(),12,'#38A9EE',t,P(t,S(34.05),S(34.4)));disc(474,690,14,'#3C88D0');
  label('Suv joʻmragi',640,470,852,520,P(t,S(33.1),S(33.5))*(1-P(t,S(34.5),S(34.8))));
  // kanalizatsiya quvuri va shlang
  const k2=E(t,S(34.7),S(35.9));const topY=1270-75*7.65;
  const A0=[[472,1190],[520,1200],[570,1226],[620,1246],[650,1250],[680,1250],[700,1250]],A1=[[472,1190],[560,1190],[612,1130],[640,topY-40],[700,topY-120],[767,topY-70],[767,topY+44]];
  pipe(A0.map((p,i)=>[lerp(p[0],A1[i][0],k2),lerp(p[1],A1[i][1],k2)-(i>3?Math.sin(k2*Math.PI)*60:0)]),26,'#5D7485','#33495C');
  box(742,topY+6,50,1270-topY-6,6,lg(742,0,792,0,'#B9C6CF','#7E909D'),'#647683',4);box(734,topY,66,22,6,'#93A5B1','#647683',4);
  // o'lchov
  const r=P(t,S(35.9),S(36.6));if(r>0)G(()=>{X.globalAlpha=clamp(r*2);const x=880,y60=1270-60*7.65,y90=1270-90*7.65;X.fillStyle='rgba(30,158,87,.28)';const gk=E(t,S(36.1),S(37.2),out);X.fillRect(520,lerp(y60,y90,gk),460,(y60-y90)*gk);X.fillStyle=INK;X.fillRect(x-3,y90,6,1270-y90);for(let c=0;c<=90;c+=10){const y=1270-c*7.65,l=c%30?16:30;X.fillRect(x-l/2,y-2,l,5)}
    X.strokeStyle='#14783F';X.lineWidth=6;X.setLineDash([18,12]);for(const y of[y60,y90]){X.beginPath();X.moveTo(520,y);X.lineTo(980,y);X.stroke()}X.setLineDash([]);
    const q=back(P(t,S(36.2),S(36.6)));G(()=>{X.translate(880,y60+48);X.scale(q,q);box(-76,-34,152,66,14,INK);txt('60 sm',0,15,44,WHITE,'center',700)});const q2=back(P(t,S(37.2),S(37.6)));if(t>S(37.2))G(()=>{X.translate(880,y90-44);X.scale(q2,q2);box(-76,-34,152,66,14,INK);txt('90 sm',0,15,44,WHITE,'center',700)})});
  check(640,640,54,P(t,S(38.6),S(39)))}
function instPlug(t){const k=E(t,S(40.5),S(41.5)),sw=E(t,S(41.72),S(42.1));
  G(()=>{X.globalAlpha=1-sw;X.translate(-sw*200,0);const x=540,y=760;socket(x,y,190,{gr:P(t,S(39.9),S(40.3))*(1-k)});
    label('Yerga ulangan rozetka',540,490,540,584,P(t,S(39.95),S(40.3)),{bg:'#1E9E57',col:WHITE,line:'#1E9E57'});
    // vilka (old ko'rinish)
    const py=lerp(1500,760,k),sc=lerp(1.25,1,k);G(()=>{X.beginPath();X.rect(0,0,W,FLOOR-16);X.clip();pipe([[x,py+40],[x+10,py+240],[x-60,py+380],[x-40,1700]],24,'#2A4054','#14283C');G(()=>{X.translate(x,py);X.scale(sc,sc);disc(0,0,150,rg(-40,-50,10,160,'#566E84','#1C3044'),'#14283C',6);box(-54,-96,108,192,40,'#33495E','#14283C',5);for(let i=-2;i<3;i++)box(-32,i*30-4,64,8,4,'#1C3044')})});
    check(770,600,62,P(t,S(41.4),S(41.7)))});
  if(sw>0)G(()=>{X.globalAlpha=sw;X.translate((1-sw)*200,0);box(150,760,780,190,44,lg(0,760,0,950,'#FFFFFF','#D3DEE5'),'#A9B9C5',5);for(let i=0;i<3;i++){const cx=290+i*200;disc(cx,855,70,'#DDE6EC','#B3C2CD',5);disc(cx-24,855,10,INK);disc(cx+24,855,10,INK)}box(862,830,44,50,10,'#E4573D');pipe([[150,856],[70,856],[40,960],[-40,1010]],22,'#F4F8FA','#A9B9C5');
    G(()=>{X.translate(490,720);disc(0,0,0);box(-62,-110,124,190,34,lg(0,-110,0,80,'#566E84','#1C3044'),'#14283C',5)});pipe([[490,610],[490,540],[560,480],[700,470],[1140,470]],24,'#2A4054','#14283C');
    for(let i=0;i<5;i++){const u=(t*1.6+i/5)%1;G(()=>{X.globalAlpha=(1-u)*.6;disc(430+i*32+Math.sin(u*6+i)*14,740-u*150,16+u*24,'#5B5550')})}
    txt('Uzaytirgich',540,1060,64,INK,'center',800);cross(790,700,104,P(t,S(42.1),S(42.5)))})}
function benefits(t){const c=TH[2],rows=[[44.45,'Vaqt va kuch','tejaladi'],[46.5,'Suvni oʻzi','isitadi'],[47.95,'Siqilgan kiyim','tezroq quriydi']];
  rows.forEach(([o,a,b],i)=>{const k=E(t,S(o)-.1,S(o)+.4,out);if(k<=0)return;const y=430+i*284;G(()=>{X.globalAlpha=k;X.translate((1-k)*90,0);box(70,y,940,260,36,WHITE);X.fillStyle=lg(70,0,360,0,'#DDF2E1','#C4E7CB');rr(70,y,280,260,[36,0,0,36]);X.fill();
    const cx=210,cy=y+130;
    if(i==0){disc(cx,cy,88,WHITE,'#1E7F4B',13);for(let j=0;j<12;j++)G(()=>{X.translate(cx,cy);X.rotate(j*TAU/12);box(-3,-74,6,j%3?10:18,3,'#1E7F4B')});G(()=>{X.translate(cx,cy);X.lineCap='round';X.strokeStyle=INK;X.lineWidth=11;X.save();X.rotate(t*.5);X.beginPath();X.moveTo(0,0);X.lineTo(0,-36);X.stroke();X.restore();X.rotate(t*5);X.lineWidth=8;X.beginPath();X.moveTo(0,0);X.lineTo(0,-60);X.stroke();disc(0,0,9,'#E4573D')})}
    if(i==1){G(()=>{X.beginPath();X.moveTo(cx-30,cy-92);X.bezierCurveTo(cx+40,cy-10,cx+44,cy+20,cx+40,cy+36);X.bezierCurveTo(cx+30,cy+104,cx-90,cy+104,cx-100,cy+36);X.bezierCurveTo(cx-104,cy+10,cx-80,cy-20,cx-30,cy-92);X.fillStyle=lg(0,cy-90,0,cy+90,'#6BC6F7','#1577CC');X.fill()});box(cx+56,cy-92,36,140,18,WHITE,'#8193A1',5);const m=.25+.75*E(t,S(46.6),S(47.9));box(cx+66,cy+40-120*m,16,120*m+20,8,'#E4431F');disc(cx+74,cy+58,30,'#E4431F','#8193A1',5)}
    if(i==2){X.strokeStyle='#8A6B3C';X.lineWidth=7;X.beginPath();X.moveTo(70,cy-82);X.quadraticCurveTo(cx,cy-66,350,cy-82);X.stroke();G(()=>{X.translate(cx,cy-74);X.rotate(Math.sin(t*3)*.07);X.translate(0,92);cloth('shirt','#3E87D6',0,0,0,1.75);box(-44,-98,13,34,5,'#E9B44C');box(31,-98,13,34,5,'#E9B44C')});}
    txt(a,392,cy-6,62,INK,'left',800);txt(b,392,cy+66,62,'#1E7F4B','left',800)})})}
function cauKids(t){const k=E(t,S(53.0),S(54.2)),cl=E(t,S(53.9),S(54.7));
  G(()=>{X.translate(40,FLOOR);X.scale(.74,.74);X.translate(-200,-FLOOR);shell();strip({disp:'--'});hatch();disc(C.x,C.y,240,lg(330,620,760,1080,'#FFFFFF','#A9B9C5'),'#9DAEBB',4);disc(C.x,C.y,204,rg(C.x,C.y-30,20,210,'#1C3044','#4A6175'));G(()=>{X.globalAlpha=.9;X.translate(C.x,C.y);for(let i=0;i<3;i++){X.rotate(TAU/3);box(140,-16,58,32,12,'#8FA2B1')}});
    // ochiq eshik yopiladi
    const o=Math.cos(lerp(2.35,0,cl));G(()=>{X.translate(C.x-240,C.y);X.scale(Math.abs(o)<.06?.06*(o<0?-1:1):o,1);X.translate(240,0);X.globalAlpha=1;disc(0,0,240,lg(-200,-200,200,200,'#FFFFFF','#A9B9C5'),'#9DAEBB',4);disc(0,0,196,'rgba(60,90,115,.82)','#8FA2B1',4);X.globalAlpha=.35;X.strokeStyle=WHITE;X.lineWidth=20;X.lineCap='round';X.beginPath();X.arc(0,0,160,3.5,4.4);X.stroke()})});
  const wk=P(t,S(50.3),S(52.6));const bx=lerp(1130,770,out(wk))+k*26;const step=wk<1&&t>S(50.3)?Math.sin(t*9):k>0&&k<1?Math.sin(t*10):0;
  const px=lerp(1290,945,E(t,S(52.5),S(53.6)));
  person(px,FLOOR+2,700,'#3E6FA8','#E7B08A',{flip:true,hand:[lerp(18,13,k),-44],hair:'#2B1D16'});
  person(bx,FLOOR+2,330,'#F4C33B','#F0BE99',{baby:true,flip:true,walk:step*.8,hand:k>.4?[-20,-66]:[24,-60],hair:'#5A3B22'});
  const wr=P(t,S(51.3),S(51.7))*(1-P(t,S(53.6),S(54)));if(wr>0)G(()=>{const s=back(wr)*(1+.05*Math.sin(t*12));X.translate(700,560);X.scale(s,s);X.beginPath();X.moveTo(0,-92);X.lineTo(104,86);X.lineTo(-104,86);X.closePath();X.lineJoin='round';X.fillStyle='#D92D2D';X.fill();X.strokeStyle=WHITE;X.lineWidth=14;X.stroke();box(-9,-36,18,66,9,WHITE);disc(0,54,11,WHITE)});
  check(300,690,66,P(t,S(54.5),S(54.85)))}
function hand(x,y,s=1){G(()=>{X.translate(x,y);X.scale(s,s);X.rotate(-.5);box(-46,86,92,260,20,'#3E6FA8','#254A75',5);X.fillStyle='#F0BE99';X.strokeStyle='#B97F58';X.lineWidth=5;X.beginPath();X.roundRect(-54,-20,108,126,38);X.fill();X.stroke();for(const[i,l]of[[0,96],[1,118],[2,112],[3,84]]){X.beginPath();X.roundRect(-54+i*27,-l-4,27,l+30,13);X.fill();X.stroke()}X.beginPath();X.roundRect(-50,0,100,60,20);X.fill();G(()=>{X.translate(54,46);X.rotate(.75);X.beginPath();X.roundRect(-16,-84,32,100,16);X.fill();X.stroke()});X.beginPath();X.roundRect(-44,16,96,60,20);X.fill()})}
function cauHot(t){const k=E(t,S(55.1),S(56.4));G(()=>{front({t:t,hot:k,disp:'60°'});});
  for(let i=0;i<4;i++){const x=400+i*94;G(()=>{X.globalAlpha=k*(.5+.4*Math.sin(t*4+i));X.strokeStyle='#FFE1C9';X.lineWidth=16;X.lineCap='round';X.beginPath();for(let j=0;j<=12;j++){const y=960-j*20;const q=x+Math.sin(j*.75+t*6+i)*18;j?X.lineTo(q,y):X.moveTo(q,y)}X.stroke()})}
  const h=E(t,S(55.9),S(56.9)),bk=E(t,S(57.1),S(57.5));hand(lerp(1180,810,h)+bk*130,lerp(1330,1070,h)+bk*70,1.15);cross(790,800,92,P(t,S(57.05),S(57.4)))}
function miniDrum(x,y,r,list,t){disc(x,y,r+22,lg(x-r,y-r,x+r,y+r,'#FFFFFF','#A9B9C5'),'#9DAEBB',4);disc(x,y,r,rg(x-30,y-50,10,r,'#8EA1B0','#51687B'));G(()=>{X.beginPath();X.arc(x,y,r,0,TAU);X.clip();X.fillStyle='rgba(20,40,60,.4)';for(let i=0;i<26;i++){const b=i/26*TAU;X.beginPath();X.arc(x+Math.cos(b)*(r-22),y+Math.sin(b)*(r-22),5,0,TAU);X.fill()}list.forEach(([dx,dy,a,i,s])=>cloth(CL[i%7][0],CL[i%7][1],x+dx,y+dy,a,s))})}
function cauFull(t){const r=205,A=[],Bk=[];for(let i=0;i<11;i++){const row=Math.floor(i/4);A.push([(i%4-1.5)*88+(row%2?30:0),150-row*72,i*1.1,i,1.1])}for(let i=0;i<32;i++){const row=Math.floor(i/5);Bk.push([(i%5-2)*84+(row%2?34:0),176-row*66,i*1.7,i,1.15])}
  const n=Math.floor(lerp(6,32,P(t,S(58.0),S(59.1))));const sh=t>S(59)?Math.sin(t*50)*4:0;
  miniDrum(285,770,r,A.slice(0,11),t);miniDrum(795+sh,770,r,Bk.slice(0,n),t);
  box(75,1030,420,190,28,WHITE);txt('Tepasida',285,1108,54,INK,'center',800);txt('joy qolsin',285,1172,54,'#1E7F4B','center',800);
  const q=P(t,S(59),S(59.3));G(()=>{X.globalAlpha=q;box(585,1030,420,190,28,WHITE);txt('Tiqilgan',795,1108,54,INK,'center',800);txt('yomon yuviladi',795,1172,54,'#C9371B','center',800)});
  check(440,590,62,P(t,S(58.1),S(58.5)));cross(950,590,62,P(t,S(59),S(59.35)))}
function cauFilter(t){const k=E(t,S(61.15),S(62.1)),f=E(t,S(62.25),S(62.42)+.75);
  G(()=>{X.translate(390,FLOOR);X.scale(.94,.94);X.translate(-200,-FLOOR);front({empty:true,disp:k>.4?' ':'--',hatch:1});
   if(f>0){G(()=>{X.translate(778-f*60,1189+f*0);X.scale(1+f*.9,1+f*.9);X.rotate(-f*5);disc(0,0,28,'#55C7B6','#14283C',4);box(-20,-5,40,10,4,'#14283C')})}
  });
  const sx=180,sy=700;socket(sx,sy,96);const px=sx+14,py=sy+14+k*250;
  pipe([[px,py+30],[px+10,py+150],[px+60,1230],[300,1236],[400,1200]],20,'#2A4054','#14283C');G(()=>{X.translate(lerp(sx,px,k),lerp(sy,py,k));const s=1+k*.15;X.scale(s,s);if(k>.05){box(-34,-112,14,44,5,'#B9C2C9');box(20,-112,14,44,5,'#B9C2C9')}disc(0,0,76,rg(-20,-26,6,82,'#566E84','#1C3044'),'#14283C',5);box(-28,-48,56,96,20,'#33495E','#14283C',4)});
  label('Filtr',740,1040,929,1180,P(t,S(60.15),S(60.45)));
  const one=P(t,S(61.2),S(61.5));const num=(n,x,y,q)=>{if(q>0)G(()=>{X.translate(x,y);const s=back(q);X.scale(s,s);disc(0,0,44,INK,WHITE,6);txt(n,0,19,54,WHITE,'center',800)})};num('1',300,560,one);num('2',1010,1060,P(t,S(62.3),S(62.42)+.3))}
function fridge(x,y,s){G(()=>{X.translate(x,y);X.scale(s,s);shadow(0,4,210,24,.35);box(-170,-800,340,790,30,lg(-170,0,170,0,'#FFFFFF','#EEF3F6','#C9D5DD'),'#AEBDC8',5);X.fillStyle='#9DAEBB';X.fillRect(-168,-548,336,7);box(118,-720,18,130,9,'#8FA2B1');box(118,-500,18,210,9,'#8FA2B1');box(-130,-12,50,16,4,'#22384D');box(80,-12,50,16,4,'#22384D')})}
function outro(t){room({wall:'#A9D3EA',floor:'#6E9DB8'});const m=E(t,S(64.85),S(65.5));
  G(()=>{X.globalAlpha=1-m;X.translate(-m*260,0);const k=back(P(t,B[4]+.15,B[4]+.6)),f=E(t,S(62.9),S(63.4));G(()=>{X.translate(540,800);X.scale(k,k);X.beginPath();X.moveTo(-150,-230);X.lineTo(150,-230);X.lineTo(150,230);X.lineTo(0,100);X.lineTo(-150,230);X.closePath();X.lineJoin='round';X.fillStyle=WHITE;X.fill();G(()=>{X.clip();X.fillStyle='#E4573D';X.fillRect(-160,240-480*f,320,480)});X.strokeStyle=INK;X.lineWidth=20;X.stroke()});txt('Saqlab qoʻying',540,330,112,INK,'center')});
  if(m>0)G(()=>{X.globalAlpha=m;X.translate((1-m)*260,0);fridge(540,FLOOR,1.02);txt('Keyingisi:',540,270,60,'#2E4F69','center',600);txt('muzlatkich',540,372,112,INK,'center')})}
function sec(t){let i=-1;for(let j=0;j<4;j++)if(t>=SEG[j].a&&t<SEG[j].b)i=j;return i}
function body(i,t){if(i==0)return works(t);room(TH[i]);
  if(i==1){const cuts=[[S(27.55),instBack],[S(32.62),instLevel],[S(39.72),instHose],[1e9,instPlug]];const f=cuts.findIndex(c=>t<c[0]);const a=f?cuts[f-1][0]:-9,k=E(t,a,a+.4,out);G(()=>{X.globalAlpha=f?P(t,a,a+.22):1;X.translate((1-k)*(f?110:0),0);cuts[f][1](t)})}
  if(i==2)benefits(t);
  if(i==3){const cuts=[[S(54.95),cauKids],[S(57.85),cauHot],[S(59.98),cauFull],[1e9,cauFilter]];const f=cuts.findIndex(c=>t<c[0]);const a=f?cuts[f-1][0]:-9,k=E(t,a,a+.4,out);G(()=>{X.globalAlpha=f?P(t,a,a+.22):1;X.translate((1-k)*(f?110:0),0);cuts[f][1](t)})}}
window.draw=t=>{X.setTransform(1,0,0,1,0,62);X.globalAlpha=1;
  if(t<B[0])reveal(t);else if(t>=B[4]-0)outro(t);else body(sec(t),t);
  // bo'limlar orasida yangi rang pastdan ko'tariladi
  for(let j=1;j<5;j++){const k=P(t,B[j]-.0,B[j]+.45);if(t>=B[j]&&k<1){G(()=>{const y=-H*out(k)*1.02;X.translate(0,y);if(j==1)works(B[1]-.01);else body(j-1,B[j]-.01);header(TH[j-1],B[j]-.5,-9,1e9);steps(SEG,B[j]-.01);X.fillStyle=lg(0,H,0,H+60,'rgba(10,25,40,.3)','rgba(10,25,40,0)');X.fillRect(0,H,W,60)})}}
  const i=sec(t);if(i>=0){if(!(i>0&&t<B[i]+.25)){header(TH[i],t,B[i]+(i?.25:-.2),1e9);steps(SEG,t)}}
  caption(CAP,t)};
window.DUR=DUR;
