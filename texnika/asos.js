// Umumiy chizish vositalari (har bir texnika videosi uchun bir xil). NOM har bir videoning chizma.js faylida.
const W=1080,H=1920,TAU=Math.PI*2;
const cv=document.getElementById('c');cv.width=W;cv.height=H;
const X=cv.getContext('2d');
const INK='#14283C',WHITE='#FFFFFF';
const clamp=(v,a=0,b=1)=>Math.max(a,Math.min(b,v));
const lerp=(a,b,k)=>a+(b-a)*k;
const P=(t,a,b)=>clamp((t-a)/(b-a));
const io=k=>k<.5?4*k*k*k:1-Math.pow(-2*k+2,3)/2;
const out=k=>1-Math.pow(1-k,3);
const back=k=>{const c=1.5;return 1+(c+1)*Math.pow(k-1,3)+c*Math.pow(k-1,2)};
const E=(t,a,b,f=io)=>f(P(t,a,b));
const mix=(h1,h2,k)=>{const f=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16));const a=f(h1),b=f(h2);return'#'+a.map((v,i)=>Math.round(lerp(v,b[i],k)).toString(16).padStart(2,'0')).join('')};
const rnd=s=>{const x=Math.sin(s*127.1+311.7)*43758.5453;return x-Math.floor(x)};
function G(f){X.save();f();X.restore()}
function rr(x,y,w,h,r){X.beginPath();X.roundRect(x,y,w,h,r)}
function box(x,y,w,h,r,fill,st,lw){rr(x,y,w,h,r);if(fill){X.fillStyle=fill;X.fill()}if(st){X.strokeStyle=st;X.lineWidth=lw||4;X.stroke()}}
function disc(x,y,r,fill,st,lw){X.beginPath();X.arc(x,y,Math.max(0,r),0,TAU);if(fill){X.fillStyle=fill;X.fill()}if(st){X.strokeStyle=st;X.lineWidth=lw||4;X.stroke()}}
function lg(x0,y0,x1,y1,...s){const g=X.createLinearGradient(x0,y0,x1,y1);s.forEach((c,i)=>Array.isArray(c)?g.addColorStop(c[0],c[1]):g.addColorStop(i/(s.length-1),c));return g}
function rg(x,y,r0,r1,...s){const g=X.createRadialGradient(x,y,r0,x,y,r1);s.forEach((c,i)=>Array.isArray(c)?g.addColorStop(c[0],c[1]):g.addColorStop(i/(s.length-1),c));return g}
function font(sz,w=800){X.font=`${w} ${sz}px Fira`}
function txt(s,x,y,sz,col=INK,al='left',w=800){font(sz,w);X.textAlign=al;X.textBaseline='alphabetic';X.fillStyle=col;X.fillText(s,x,y)}
// quvur: nuqtalardan ravon yo'l
function path(pts){X.beginPath();X.moveTo(pts[0][0],pts[0][1]);for(let i=1;i<pts.length-1;i++){const[a,b]=pts[i],[c,d]=pts[i+1];const last=i==pts.length-2;X.quadraticCurveTo(a,b,last?c:(a+c)/2,last?d:(b+d)/2)}if(pts.length==2)X.lineTo(pts[1][0],pts[1][1])}
function pipe(pts,w,col,edge){X.lineCap='round';X.lineJoin='round';path(pts);X.strokeStyle=edge;X.lineWidth=w+8;X.stroke();path(pts);X.strokeStyle=col;X.lineWidth=w;X.stroke()}
function flow(pts,w,col,t,a=1){if(a<=0)return;G(()=>{X.globalAlpha*=a;X.lineCap='round';path(pts);X.strokeStyle=col;X.lineWidth=w;X.stroke();X.setLineDash([26,40]);X.lineDashOffset=-t*240;X.strokeStyle='rgba(255,255,255,.55)';X.lineWidth=w*.34;X.stroke()})}
// yozuvli ko'rsatkich
function label(s,x,y,tx,ty,k,o={}){if(k<=0)return;const e=back(clamp(k));G(()=>{X.globalAlpha*=clamp(k*2);font(40,700);const w=X.measureText(s).width+48,h=68;
  X.strokeStyle=o.line||WHITE;X.lineWidth=5;X.lineCap='round';X.beginPath();X.moveTo(x,y);X.lineTo(lerp(x,tx,out(clamp(k))),lerp(y,ty,out(clamp(k))));X.stroke();disc(lerp(x,tx,out(clamp(k))),lerp(y,ty,out(clamp(k))),10,o.line||WHITE);
  X.translate(x,y);X.scale(e,e);box(-w/2,-h/2,w,h,16,o.bg||WHITE);txt(s,0,14,40,o.col||INK,'center',700)})}
function cross(x,y,r,k){if(k<=0)return;G(()=>{X.translate(x,y);const e=back(k);X.scale(e,e);disc(0,0,r,'#D92D2D',WHITE,r*.13);X.strokeStyle=WHITE;X.lineWidth=r*.26;X.lineCap='round';const d=r*.38;X.beginPath();X.moveTo(-d,-d);X.lineTo(d,d);X.moveTo(d,-d);X.lineTo(-d,d);X.stroke()})}
function check(x,y,r,k){if(k<=0)return;G(()=>{X.translate(x,y);const e=back(k);X.scale(e,e);disc(0,0,r,'#1E9E57',WHITE,r*.13);X.strokeStyle=WHITE;X.lineWidth=r*.26;X.lineCap='round';X.lineJoin='round';X.beginPath();X.moveTo(-r*.42,r*.04);X.lineTo(-r*.1,r*.36);X.lineTo(r*.45,-r*.32);X.stroke()})}
function shadow(x,y,rx,ry,a=.22){G(()=>{X.translate(x,y);X.scale(1,ry/rx);disc(0,0,rx,rg(0,0,0,rx,[0,`rgba(10,25,40,${a})`],[.6,`rgba(10,25,40,${a*.6})`],[1,'rgba(10,25,40,0)']))})}
// xona: devor + pol
const FLOOR=1270;
function room(c){X.fillStyle=c.wall;X.fillRect(0,-70,W,H+70);X.fillStyle=rg(540,820,80,980,[0,'rgba(255,255,255,.42)'],[1,'rgba(255,255,255,0)']);X.fillRect(0,-70,W,FLOOR+70);
  X.fillStyle=c.floor;X.fillRect(0,FLOOR,W,H-FLOOR);X.fillStyle=lg(0,FLOOR,0,H,'rgba(0,0,0,.10)','rgba(0,0,0,0)');X.fillRect(0,FLOOR,W,H-FLOOR);X.fillStyle='rgba(255,255,255,.55)';X.fillRect(0,FLOOR-16,W,16)}
// sarlavha
function header(c,t,t0,t1){const k=E(t,t0,t0+.5,out)*(1-E(t,t1-.3,t1));if(k<=0)return;G(()=>{X.globalAlpha=k;X.translate((1-E(t,t0,t0+.5,out))*-60,0);txt(NOM,70,262,40,c.ink2,'left',600);txt(c.title,66,354,92,c.ink,'left',800)})}
function steps(cs,t,cur){for(let i=0;i<4;i++){const s=cs[i],w=224,x=70+i*(w+15);box(x,178,w,12,6,'rgba(20,40,60,.18)');const k=P(t,s.a,s.b);if(k>0)box(x,178,Math.max(12,w*k),12,6,INK)}}
function caption(cap,t){const c=cap.find(c=>t>=c[0]&&t<c[1]);if(!c)return;const k=out(P(t,c[0],c[0]+.16));const lines=c[2].split('|');font(58,700);const w=Math.max(...lines.map(l=>X.measureText(l).width))+76,h=lines.length*72+44;G(()=>{X.translate(540,1400+(1-k)*14);X.globalAlpha=k;box(-w/2,-h/2+30,w,h,24,INK);lines.forEach((l,i)=>txt(l,0,-h/2+30+78+i*72,58,WHITE,'center',700))})}
