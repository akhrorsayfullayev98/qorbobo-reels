/* Haqiqiy 3D logotip chizuvchi: har bir harf, tokcha va emblema alohida jism, studiya yorug'ligi,
   polda yumshoq soya va aks. Faqat o'zgargan joylar qayta chiziladi. Birlik: logotip eni ~900. y yuqoriga, z tomoshabinga. */
#include <math.h>
#include <stdlib.h>
#include <string.h>
typedef struct {float x,y,z;} V;
static inline V v(float x,float y,float z){V r={x,y,z};return r;}
static inline V qosh(V a,V b,float k){return v(a.x+b.x*k,a.y+b.y*k,a.z+b.z*k);}
static inline float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static inline V birlik(V a){float n=1/sqrtf(dot(a,a)+1e-12f);return v(a.x*n,a.y*n,a.z*n);}
static inline float qis(float x,float a,float b){return x<a?a:x>b?b:x;}
static inline float silliq(float a,float b,float x){x=qis((x-a)/(b-a),0,1);return x*x*(3-2*x);}

#define VX 3.f
typedef struct {
  int w,h; float k,W,H,T,pol;                 /* tekstura o'lchami, masshtab, jism o'lchami, qalinlik, pol sathi */
  const float *z,*d2,*nx,*ny,*ao; const unsigned char *id,*alb,*em; const float *ramp; /* ramp[8][512][3] */
  float oy;                                    /* orqa tomon: 1 ko'zgu (harf), -1 burilgan (emblema) */
  const float *mat;                            /* mat[id][3]: tur (0 sir,1 metall,2 qor), ramp raqami, yaltirash */
  int bx,by,bz; unsigned char *hajm;           /* bo'sh masofa, VX/8 aniqlikda */
  struct Zd {float z,d;} *zd; struct Xos {short nx,ny;unsigned char ao,id,alb[3],em[3];} *xos; /* keshga qulay joylashuv */
} Jism;

/* --- masofa hajmi: nur bo'sh joyda katta qadam tashlaydi --- */
static void edt1(float *f,int n,int s,float *g,int *u,float *q){
  int k=0;for(int i=0;i<n;i++)g[i]=f[i*s];
  u[0]=0;q[0]=-1e20f;q[1]=1e20f;
  for(int i=1;i<n;i++){float t;for(;;){int p=u[k];t=((g[i]+i*(float)i)-(g[p]+p*(float)p))/(2.f*(i-p));if(t<=q[k]&&k>0)k--;else break;}
    if(t<=q[k]){u[0]=i;k=0;q[0]=-1e20f;}else{k++;u[k]=i;q[k]=t;}q[k+1]=1e20f;}
  k=0;for(int i=0;i<n;i++){while(q[k+1]<i)k++;int p=u[k];f[i*s]=(i-p)*(float)(i-p)+g[p];}
}
Jism *jism_och(int w,int h,float k,float T,float pol,const float*z,const float*d2,const float*nx,const float*ny,const float*ao,
               const unsigned char*id,const unsigned char*alb,const unsigned char*em,const float*ramp,const float*mat,int oyna){
  Jism*j=calloc(1,sizeof*j);*j=(Jism){.w=w,.h=h,.k=k,.W=w/k,.H=h/k,.T=T,.pol=pol,.z=z,.d2=d2,.nx=nx,.ny=ny,.ao=ao,.id=id,.alb=alb,.em=em,.ramp=ramp,.mat=mat,.oy=oyna>0?1:-1};
  int bx=j->bx=(int)(j->W/VX)+2,by=j->by=(int)(j->H/VX)+2,bz=j->bz=(int)(T/VX)+4;float*f=malloc(sizeof(float)*bx*by*bz);j->hajm=malloc(bx*by*bz);
  for(int c=0;c<bz;c++)for(int b=0;b<by;b++)for(int a=0;a<bx;a++){
    int x=(int)qis(a*VX*k,0,w-1),y=(int)qis(b*VX*k,0,h-1),i=y*w+x;f[(c*by+b)*bx+a]=(d2[i]>0&&c*VX<=z[i])?0:1e9f;}
  int n=bx>by?bx:by;n=n>bz?n:bz;float*g=malloc(n*4),*q=malloc((n+2)*4);int*u=malloc((n+1)*4);
  for(int c=0;c<bz;c++)for(int b=0;b<by;b++)edt1(f+(c*by+b)*bx,bx,1,g,u,q);
  for(int c=0;c<bz;c++)for(int a=0;a<bx;a++)edt1(f+c*by*bx+a,by,bx,g,u,q);
  for(int b=0;b<by;b++)for(int a=0;a<bx;a++)edt1(f+b*bx+a,bz,bx*by,g,u,q);
  for(int i=0;i<bx*by*bz;i++)j->hajm[i]=(unsigned char)qis(sqrtf(f[i])*8,0,255);
  j->zd=malloc(sizeof(struct Zd)*w*h);j->xos=malloc(sizeof(struct Xos)*w*h);
  for(int i=0;i<w*h;i++){j->zd[i]=(struct Zd){z[i],d2[i]};struct Xos*x=j->xos+i;x->nx=nx[i]*32000;x->ny=ny[i]*32000;x->ao=ao[i]*255;x->id=id[i];for(int c=0;c<3;c++){x->alb[c]=alb[i*3+c];x->em[c]=em?em[i*3+c]:0;}}
  free(f);free(g);free(q);free(u);return j;
}
void jism_yop(Jism*j){free(j->hajm);free(j->zd);free(j->xos);free(j);}

static inline float bil(const float*t,int w,int h,float x,float y){
  x=qis(x,0,w-1.01f);y=qis(y,0,h-1.01f);int a=(int)x,b=(int)y;x-=a;y-=b;const float*p=t+b*w+a;
  return (p[0]*(1-x)+p[1]*x)*(1-y)+(p[w]*(1-x)+p[w+1]*x)*y;}
static inline struct Zd zdol(const Jism*j,float x,float y){
  x=qis(x,0,j->w-1.01f);y=qis(y,0,j->h-1.01f);int a=(int)x,b=(int)y;x-=a;y-=b;const struct Zd*p=j->zd+b*j->w+a,*q=p+j->w;float A=(1-x)*(1-y),B=x*(1-y),C=(1-x)*y,D=x*y;
  return (struct Zd){p[0].z*A+p[1].z*B+q[0].z*C+q[1].z*D,p[0].d*A+p[1].d*B+q[0].d*C+q[1].d*D};}
/* orqa tomon old tomonning 180 gradus burilgani: yozuv orqadan ham to'g'ri o'qiladi */
static inline int ichida(const Jism*j,V p){
  if(p.z<0){p.x*=j->oy;p.z=-p.z;}float x=(p.x+j->W*.5f)*j->k,y=(j->H-p.y)*j->k;
  struct Zd g=zdol(j,x,y);return g.d>0&&p.z<g.z;}
static inline float masofa(const Jism*j,V p){
  if(p.z<0){p.x*=j->oy;p.z=-p.z;}int a=(int)qis((p.x+j->W*.5f)/VX+.5f,0,j->bx-1),b=(int)qis((j->H-p.y)/VX+.5f,0,j->by-1),c=(int)qis(p.z/VX+.5f,0,j->bz-1);
  return j->hajm[(c*j->by+b)*j->bx+a]*(VX/8);}
/* nur jismga tegsa masofani, aks holda -1 qaytaradi; tez=1 soya uchun */
static float nur(const Jism*j,V o,V d,int tez,float t0,float t1){
  float a=0,b=t1,q[3][3]={{o.x,d.x,j->W*.5f},{o.y-j->H*.5f,d.y,j->H*.5f},{o.z,d.z,j->T}};
  for(int i=0;i<3;i++){float D=fabsf(q[i][1])<1e-7f?1e-7f:q[i][1],s=(-q[i][2]-q[i][0])/D,t=(q[i][2]-q[i][0])/D;if(s>t){float m=s;s=t;t=m;}if(s>a)a=s;if(t<b)b=t;}
  if(a>=b)return -1;
  if(t0>a)a=t0;float t=a,old=a;V l;
  for(int i=0;i<160&&t<b;i++){
    l=qosh(o,d,t);float m=masofa(j,l);
    if(m>1.9f*VX){old=t;t+=m-1.1f*VX;continue;}
    if(tez){if(m<VX*.6f)return t;old=t;t+=VX;continue;}
    float zx=l.z,xx=l.x,dz=d.z;if(zx<0){zx=-zx;xx*=j->oy;dz=-dz;}
    float x=(xx+j->W*.5f)*j->k,y=(j->H-l.y)*j->k,q,g;struct Zd G=zdol(j,x,y);q=G.d;g=zx-G.z;
    if(q>0&&g<0){for(int s=0;s<3;s++){float c=(old+t)*.5f;if(ichida(j,qosh(o,d,c)))t=c;else old=c;}return t;}
    old=t;float e=q<0?-q*.8f:0,k=dz<-.05f?g*.8f/-dz:g>0?4.f:0;if(q>0&&k<e)k=e;else if(q<=0)k=e;
    /* yon tomondagi baland joylar uchun qadam cheklanadi */
    float ch=m>VX?m-.5f*VX:1.6f;if(q>0&&dz<-.75f)ch=6.f;t+=qis(k,1.1f,ch>1.1f?ch:1.1f);}
  return -1;}

/* butun ekran katagi uchun: jismga r masofadan yaqin kelmaydigan boshlanish */
static float boshi(const Jism*j,V o,V d,float r){
  float a=0,b=1e9f,q[3][3]={{o.x,d.x,j->W*.5f+r},{o.y-j->H*.5f,d.y,j->H*.5f+r},{o.z,d.z,j->T+r}};
  for(int i=0;i<3;i++){float D=fabsf(q[i][1])<1e-7f?1e-7f:q[i][1],s=(-q[i][2]-q[i][0])/D,t=(q[i][2]-q[i][0])/D;if(s>t){float m=s;s=t;t=m;}if(s>a)a=s;if(t<b)b=t;}
  if(a>=b)return -1;for(int i=0;i<90&&a<b;i++){V p=qosh(o,d,a);float x=fabsf(p.x)-j->W*.5f,y=fabsf(p.y-j->H*.5f)-j->H*.5f,z=fabsf(p.z)-j->T,tq=x>y?x:y;if(z>tq)tq=z;if(tq<0)tq=0;
    float m=masofa(j,p)-tq*1.75f-1.1f*VX-r;if(m<1)return a;a+=m;}
  return a<b?a:-1;}

/* --- studiya: yumshoq qutilar, sakkizyoqlik xaritada --- */
#define EM 256
static float muh[EM*EM];static int muh_bor=0;
static float quti(V r,V m,V u,float w,float h,float k){ /* m yo'nalishdagi yorug' quti */
  float c=dot(r,m);if(c<=.05f)return 0;V s=birlik(v(m.y*u.z-m.z*u.y,m.z*u.x-m.x*u.z,m.x*u.y-m.y*u.x)),t=v(s.y*m.z-s.z*m.y,s.z*m.x-s.x*m.z,s.x*m.y-s.y*m.x);
  float a=fabsf(dot(r,s)/c)/w,b=fabsf(dot(r,t)/c)/h,q=a>b?a:b;return k*(1-silliq(.72f,1.12f,q));}
static float studiya(V r){
  float e=r.y,m=e<-.03f?.10f+.30f*silliq(-.03f,-1,e)+.10f*silliq(-.35f,-.05f,e):.30f+.30f*silliq(.02f,.3f,e)-.20f*silliq(.35f,1,e);
  V u=v(0,1,0);
  m+=quti(r,birlik(v(-.62f,.62f,.62f)),u,.62f,.36f,.62f)+quti(r,birlik(v(.85f,.30f,.62f)),u,.16f,.75f,.55f)+quti(r,birlik(v(.25f,1.f,.25f)),v(0,0,1),.75f,.3f,.5f);
  m+=quti(r,birlik(v(-1.f,.12f,.12f)),u,.14f,.8f,.5f)+quti(r,birlik(v(.7f,.55f,-.75f)),u,.5f,.34f,.6f)+quti(r,birlik(v(-.6f,.3f,-.9f)),u,.2f,.7f,.5f);
  m+=quti(r,birlik(v(.10f,.34f,1.f)),u,.95f,.17f,.42f)+quti(r,birlik(v(-.2f,-.42f,1.f)),u,.7f,.10f,.22f);
  return qis(m,0,1.25f);}
static void muhit(void){
  if(muh_bor)return;for(int b=0;b<EM;b++)for(int a=0;a<EM;a++){float x=(a+.5f)/EM*2-1,y=(b+.5f)/EM*2-1,z=1-fabsf(x)-fabsf(y);
    if(z<0){float t=x;x=(1-fabsf(y))*(t<0?-1:1);y=(1-fabsf(t))*(y<0?-1:1);}V r=birlik(v(x,z,y));float s=0;
    for(int i=0;i<4;i++)s+=studiya(birlik(v(r.x+((i&1)-.5f)*.02f,r.y+((i>>1)-.5f)*.02f,r.z)));muh[b*EM+a]=s*.25f;}
  muh_bor=1;}
static inline float mq(V r){float n=1/(fabsf(r.x)+fabsf(r.y)+fabsf(r.z)),x=r.x*n,y=r.z*n;if(r.y<0){float t=x;x=(1-fabsf(y))*(t<0?-1:1);y=(1-fabsf(t))*(y<0?-1:1);}
  return bil(muh,EM,EM,(x*.5f+.5f)*EM-.5f,(y*.5f+.5f)*EM-.5f);}

typedef struct {V o;float m[9];float mi[9];} Holat; /* dunyo <-> jism */
static inline V kop(const float*m,V a){return v(m[0]*a.x+m[1]*a.y+m[2]*a.z,m[3]*a.x+m[4]*a.y+m[5]*a.z,m[6]*a.x+m[7]*a.y+m[8]*a.z);}

static V sirt(const Jism*j,const Holat*H,V p,V d){ /* p,d jism fazosida; rang 0..1 */
  float s=1;V l=p;if(p.z<0){s=-1;l.x*=j->oy;l.z=-l.z;}
  float x=(l.x+j->W*.5f)*j->k,y=(j->H-l.y)*j->k;struct Zd G=zdol(j,x,y);float q=G.d,hz=G.z;
  int X=(int)qis(x+.5f,1,j->w-2),Y=(int)qis(y+.5f,1,j->h-2),i=Y*j->w+X;V n;float yon=0;
  if(q<2.0f&&l.z<hz-1.2f){ /* chetki devor */
    float e=1.5f*j->k,gx=bil(j->d2,j->w,j->h,x+e,y)-bil(j->d2,j->w,j->h,x-e,y),gy=bil(j->d2,j->w,j->h,x,y+e)-bil(j->d2,j->w,j->h,x,y-e);
    float c=l.z/18.f;n=birlik(v(-gx,gy,0));n=birlik(v(n.x,n.y,.16f*c));yon=1;
  }else{float a=0,b=0,fx=qis(x,0,j->w-1.01f),fy=qis(y,0,j->h-1.01f);int A=(int)fx,B=(int)fy;fx-=A;fy-=B;const struct Xos*p=j->xos+B*j->w+A;
    float k[4]={(1-fx)*(1-fy),fx*(1-fy),(1-fx)*fy,fx*fy};const struct Xos*P[4]={p,p+1,p+j->w,p+j->w+1};for(int i=0;i<4;i++){a+=P[i]->nx*k[i];b+=P[i]->ny*k[i];}a/=32000;b/=32000;n=v(a,-b,sqrtf(qis(1-a*a-b*b,.0004f,1)));}
  if(s<0){n.x*=j->oy;n.z=-n.z;}
  V N=birlik(kop(H->m,n)),D=kop(H->m,d);float c=dot(N,D);if(c>0){N=qosh(N,D,-c*1.02f);N=birlik(N);c=dot(N,D);}
  V R=qosh(D,N,-2*c);float env=mq(R),fr=qis(1+c,0,1);fr*=fr;fr*=fr;const struct Xos*xs=j->xos+i;
  const float*mt=j->mat+xs->id*3;float ao=yon?1:xs->ao/255.f;V o;
  if(mt[0]>1.5f){ /* qor: soyasi ko'kimtir, ichida mayda uchqunlar */
    float t=qis((.34f+.62f*qis(dot(N,v(-.45f,.62f,.64f)),0,1)+.16f*N.y)*(.55f+.45f*ao),0,1);t=1-(1-t)*(1-t);o=v(.46f+.54f*t,.61f+.39f*t,.85f+.15f*t);o=qosh(v(0,0,0),o,.62f+.40f*t);
    unsigned q=(unsigned)(int)(x/(1.3f*j->k))*73856093u^(unsigned)(int)(y/(1.3f*j->k))*19349663u^(unsigned)(int)(l.z/1.5f)*83492791u;q=(q^q>>13)*1274126177u;q^=q>>16;
    if((q&15)==0){float g=sinf((q>>4&255)*.0246f+R.x*9+R.y*7);if(g>.8f)o=qosh(o,v(1,1,1),(g-.8f)*2.2f);}
    return o;}
  if(yon)mt=j->mat; /* yon devor: hoshiya materiali */
  if(yon&&l.z<5.5f){float g=l.z>4.2f?.25f:1;const float*m2=j->mat+7*3;V al=v(m2[0],m2[1],m2[2]); /* o'rtadagi rangli yo'lak */
    float df=.35f+.75f*qis(dot(N,v(-.45f,.62f,.64f)),0,1);float r=(.05f+.6f*fr)*env*1.3f;return v((al.x*df+r)*g,(al.y*df+r)*g,(al.z*df+r)*g);}
  if(mt[0]>.5f){float w=qis(env*.93f+.02f,0,1)*(.55f+.45f*ao);const float*rp=j->ramp+((int)mt[1]*512+(int)(w*511))*3;o=v(rp[0],rp[1],rp[2]);
    float g=qis(env-1.f,0,.3f)*.8f;o=qosh(o,v(1,1,1),g);
  }else{const unsigned char*a=xs->alb;float df=(.40f+.72f*qis(dot(N,v(-.45f,.62f,.64f)),0,1)+.12f*N.y)*(.35f+.65f*ao),r=(.05f+.75f*fr)*env*mt[2]*(.4f+.6f*ao);
    if(env>.95f)r+=(env-.95f)*.5f*mt[2];o=v(a[0]/255.f*df+r,a[1]/255.f*df+r,a[2]/255.f*df+r);}
  if(!yon&&j->em){const unsigned char*e=xs->em;o=v(o.x+e[0]/255.f*1.05f,o.y+e[1]/255.f*1.05f,o.z+e[2]/255.f*1.05f);}
  return o;}

/* --- sahna: ko'p jism --- */
#define SX 150
#define SZ 110
#define SQ 11.f
#define ENG 64   /* eng ko'p jism */
#define KATK 40  /* bitta katakdagi eng ko'p jism */
typedef struct {const Jism*j;Holat h;float hol[8];float q0[4],q1[4],past;unsigned short*niq;} Buyum;
typedef struct {short n;short i[KATK];float t[KATK];} Katak;
typedef struct {int W,H,fon,n,bor;float kamera[5];Buyum b[ENG];float*R,*Z,*A0,*Ak,*S,*S0;const unsigned char*dv;int dw,dh;short*I;Katak*k0,*k1;unsigned char*ifl;} Sahna;

Sahna*sahna_och(int W,int H,int fon){muhit();Sahna*s=calloc(1,sizeof*s);s->W=W;s->H=H;s->fon=fon;int kw=W/8+1,kh=H/8+1;
  s->R=calloc(W*H*4,4);s->Z=calloc(W*H,4);s->I=calloc(W*H,2);s->A0=calloc((W/2+2)*(H/2+2)*4,4);s->Ak=calloc((W/2+2)*(H/2+2)*4,4);s->S=calloc(SX*SZ,4);s->S0=calloc(SX*SZ,4);
  s->k0=calloc(kw*kh,sizeof(Katak));s->k1=calloc(kw*kh,sizeof(Katak));s->ifl=malloc(kw*kh);return s;}
void sahna_qosh(Sahna*s,const Jism*j){if(s->n<ENG){s->b[s->n].j=j;s->b[s->n].niq=calloc(SX*SZ,2);s->n++;}}
/* orqa devor manzarasi: 1 nuqta = 2 birlik, o'rtasi x=0, pastki qatori y=0 */
void sahna_devor(Sahna*s,const unsigned char*t,int w,int h){s->dv=t;s->dw=w;s->dh=h;}
const float*sahna_uzoq(const Sahna*s){return s->Z;}
const short*sahna_kim(const Sahna*s){return s->I;} /* har pikselda qaysi jism ko'ringani, -1 bo'sh */
#define DEVOR -700.f
static V devor(const Sahna*s,float x,float y){x=qis(x*.5f+s->dw*.5f,0,s->dw-1.01f);y=qis(s->dh-1-y*.5f,0,s->dh-1.01f);int a=(int)x,b=(int)y;x-=a;y-=b;const unsigned char*p=s->dv+(b*s->dw+a)*3,*q=p+s->dw*3;float r[3];
  for(int i=0;i<3;i++)r[i]=((p[i]*(1-x)+p[i+3]*x)*(1-y)+(q[i]*(1-x)+q[i+3]*x)*y)/255.f;return v(r[0],r[1],r[2]);}
/* qish kechasi: orqada archa va chiroqlar, oldinda muzlagan maydon. Kamera yonga og'maydi, shuning uchun bitta qatorda masofa va so'nish bir xil: qator uchun bir marta hisoblanadi */
typedef struct {float t,y,z,pol,g,sz;} Qator;
static float eks[1026];
static Qator qator_och(V kam,float dy,float dz){
  Qator q={0};float t=(DEVOR-kam.z)/(dz<-1e-4f?dz:-1e-4f);q.t=t;q.y=kam.y+dy*t;if(q.y>=0||dy>-1e-4f)return q;
  q.y=0;q.t=-kam.y/dy;q.z=kam.z+dz*q.t;q.pol=silliq(DEVOR,-230,q.z);float b=(q.z-40)/430;q.g=.84f*expf(-b*b);q.sz=1-silliq(330,560,fabsf(q.z));return q;}
static inline V manzara(const Sahna*s,const Qator*q,float x){
  float k=q->pol;if(k<=0)return devor(s,x,q->y);float a=fabsf(x)*(1/2.5f);a=a>1023?1023:a;int i=(int)a;a-=i;float g=.16f+q->g*(eks[i]*(1-a)+eks[i+1]*a);V w=k<1?devor(s,x,0):v(0,0,0);
  return v(w.x*(1-k)+.40f*g*k,w.y*(1-k)+.55f*g*k,w.z*(1-k)+(.10f+.72f*g)*k);}
void sahna_yop(Sahna*s){for(int i=0;i<s->n;i++)free(s->b[i].niq);free(s->R);free(s->Z);free(s->I);free(s->A0);free(s->Ak);free(s->S);free(s->S0);free(s->k0);free(s->k1);free(s->ifl);free(s);}

static void kopm(const float*a,const float*b,float*o){for(int i=0;i<3;i++)for(int k=0;k<3;k++){o[i*3+k]=0;for(int l=0;l<3;l++)o[i*3+k]+=a[i*3+l]*b[l*3+k];}}
static V *yon_[2]; /* har pol katagidan chiqadigan 14 yo'nalish */
static const V*yonalish(int kam){if(yon_[kam])return yon_[kam];V*Q=yon_[kam]=malloc(sizeof(V)*14*SX*SZ);static const unsigned char BY[16]={0,8,2,10,12,4,14,6,3,11,1,9,15,7,13,5};
  for(int b=0;b<SZ;b++)for(int a=0;a<SX;a++){float f=BY[(kam?(b>>1&3)*4+(a>>1&3):(b&3)*4+(a&3))]/16.f*6.2832f,px=(a-SX*.5f+.5f)*SQ,pz=(b-SZ*.45f+.5f)*SQ;for(int i=0;i<14;i++){V d;
    if(i<8){float r=sqrtf((i+.5f)/8),t=i*2.4f+f;d=birlik(v(-650+520*r*cosf(t)-px*.3f,2300,760+520*r*sinf(t)-pz*.3f));}else{float r=sqrtf((i-7.5f)/6)*.93f,t=i*2.4f+f;d=v(r*cosf(t),sqrtf(1-r*r),r*sinf(t));}Q[(b*SX+a)*14+i]=d;}}
  return Q;}
/* bitta jism uchun: har pol katagida 14 nurdan qaysilari to'siladi */
static void niqob(Buyum*B,int kam){
  const Jism*j=B->j;const Holat*H=&B->h;memset(B->niq,0,SX*SZ*2);V m=kop(H->m,v(0,j->H*.5f,0));m=qosh(m,H->o,1);float r2=j->W*j->W*.25f+j->H*j->H*.25f+j->T*j->T;
  const V*Y=yonalish(kam);
  for(int b=0;b<SZ;b++)for(int a=0;a<SX;a++){if(kam&&((a|b)&1))continue;V p=v((a-SX*.5f+.5f)*SQ,.3f,(b-SZ*.45f+.5f)*SQ);
    V c=v(m.x-p.x,m.y-p.y,m.z-p.z),o=v(0,0,0);float cc=dot(c,c);unsigned short w=0;int bor=0;const V*y=Y+(b*SX+a)*14;
    for(int i=0;i<14;i++){float cd=dot(c,y[i]);if(cc-cd*cd>r2)continue;if(!bor){o=kop(H->mi,v(p.x-H->o.x,p.y-H->o.y,p.z-H->o.z));bor=1;}if(nur(j,o,kop(H->mi,y[i]),1,0,1e9f)>=0)w|=1<<i;}
    B->niq[b*SX+a]=w;}}
static void soya(Sahna*s,int kam){
  float*X=malloc(SX*SZ*4),*S=s->S;static float og[1<<14];static int ob=0;if(!ob){for(int i=0;i<1<<14;i++){float t=0;for(int k=0;k<14;k++)if(i>>k&1)t+=k<8?.072f:.07f;og[i]=t;}ob=1;}
  for(int i=0;i<SX*SZ;i++){unsigned w=0;for(int k=0;k<s->n;k++)w|=s->b[k].niq[i];X[i]=og[w];}
  if(kam)for(int b=0;b<SZ;b++)for(int a=0;a<SX;a++)if((a|b)&1){int a0=a&~1,b0=b&~1,a1=a0+2<SX&&a&1?a0+2:a0,b1=b0+2<SZ&&b&1?b0+2:b0;X[b*SX+a]=.25f*(X[b0*SX+a0]+X[b0*SX+a1]+X[b1*SX+a0]+X[b1*SX+a1]);}
  int R=kam?4:2;for(int g=0;g<4;g++){int gor=g&1;for(int b=0;b<SZ;b++)for(int a=0;a<SX;a++){float t=0;for(int k=-R;k<=R;k++){int c=gor?a:a+k,d=gor?b+k:b;c=c<0?0:c>=SX?SX-1:c;d=d<0?0:d>=SZ?SZ-1:d;t+=X[d*SX+c]*(abs(k)==R?.5f:1);}S[b*SX+a]=t/(2*R);}memcpy(X,S,SX*SZ*4);}
  free(X);}
static inline float polsoya(const float*S,V p){float x=p.x/SQ+SX*.5f-.5f,z=p.z/SQ+SZ*.45f-.5f;if(x<=1||z<=1||x>=SX-2||z>=SZ-2)return 0;
  return bil(S,SX,SZ,x,z)*(1-silliq(330,560,fabsf(p.z)))*(1-silliq(560,800,fabsf(p.x)));}

/* katakka tegishi mumkin bo'lgan jismlar, yaqinidan boshlab */
static void kataklar(Sahna*s,Katak*K,V kam,V old,V ong,V tepa,float f,int aks,const unsigned char*ifl){
  int kw=s->W/8+1,kh=s->H/8+1;for(int i=0;i<kw*kh;i++)if(ifl[i])K[i].n=0;
  for(int q=0;q<s->n;q++){Buyum*B=s->b+q;const float*c=aks?B->q1:B->q0;int x0=(int)(c[0]/8)-1,x1=(int)(c[2]/8)+1,y0=(int)(c[1]/8)-1,y1=(int)(c[3]/8)+1;if(c[2]<0||c[3]<0||(aks&&B->past>420))continue;
    x0=x0<0?0:x0;y0=y0<0?0:y0;x1=x1>=kw?kw-1:x1;y1=y1>=kh?kh-1:y1;V o=kop(B->h.mi,v(kam.x-B->h.o.x,kam.y-B->h.o.y,kam.z-B->h.o.z));
    for(int b=y0;b<=y1;b++)for(int a=x0;a<=x1;a++){Katak*k=K+b*kw+a;if(!ifl[b*kw+a]||k->n>=KATK)continue;float u=(a*8+4-s->W*.5f)/f,w=(s->H*.5f-b*8-4)/f;
      V d=birlik(v(old.x+ong.x*u+tepa.x*w,old.y+ong.y*u+tepa.y*w,old.z+ong.z*u+tepa.z*w));float uz=sqrtf(dot(o,o))+200,t=boshi(B->j,o,kop(B->h.mi,d),6.6f*(uz>3400?uz:3400)/f);if(t<0)continue;
      int i=k->n++;while(i>0&&k->t[i-1]>t){k->t[i]=k->t[i-1];k->i[i]=k->i[i-1];i--;}k->t[i]=t;k->i[i]=q;}}}
/* t0..t1: nurning yer ustidagi qismi, yer ostidagi jism ko'rinmaydi */
static int otish(const Sahna*s,const Katak*k,const V*ko,V d,float t0,float t1,V*rang,float*bal,float*Z,short*I){
  float eng=t1;int kim=-1;V dl,pl;for(int i=0;i<k->n&&k->t[i]<eng;i++){const Buyum*B=s->b+k->i[i];V e=kop(B->h.mi,d);float t=nur(B->j,ko[k->i[i]],e,0,k->t[i]>t0?k->t[i]:t0,eng);if(t>=0&&t<eng){eng=t;kim=k->i[i];dl=e;}}
  if(kim<0){if(Z){*Z=1e9f;*I=-1;}return 0;}pl=qosh(ko[kim],dl,eng);if(Z){*Z=eng;*I=kim;}*rang=sirt(s->b[kim].j,&s->b[kim].h,pl,dl);if(bal)*bal=kop(s->b[kim].h.m,pl).y+s->b[kim].h.o.y;return 1;}

/* yaqin piksellarda ko'ringan jismlar va masofalardan qisqa ro'yxat tuzadi */
static inline void qoshni(const Sahna*s,int i,Katak*k){int q=s->I[i];if(q<0)return;float z=s->Z[i]-9;for(int a=0;a<k->n;a++)if(k->i[a]==q){if(z<k->t[a])k->t[a]=z;return;}k->i[k->n]=q;k->t[k->n++]=z;}

/* hol: har jism uchun 6 son: x, tagining y si, z (o'rni), o'z burilishi, og'ish_x, og'ish_z.
   kamera: butun logotip burilishi, kamera_tik, masshtab, nishon_y. Qaytaradi: qayta chizilgan kataklar soni. */
int sahna_kadr(Sahna*s,const float*hol,const float*kamera,unsigned char*out,int qator){
  int W=s->W,H_=s->H,fon=s->fon,kw=W/8+1,kh=H_/8+1;float bur=kamera[0];int hammasi=!s->bor;for(int i=0;i<4;i++){if(fabsf(s->kamera[i]-kamera[i])>1e-6f)hammasi=1;s->kamera[i]=kamera[i];}
  s->bor=1;
  float D=2700,cp=cosf(kamera[1]),sp=sinf(kamera[1]);V old=v(0,-sp,-cp),ong=v(1,0,0),tepa=v(0,cp,-sp),kam=qosh(v(0,kamera[3],0),old,-D),kam2=v(kam.x,-kam.y,kam.z),old2=v(0,sp,-cp),tepa2=v(0,-cp,-sp);
  float f=kamera[2]*W*D/900.f,cB=cosf(bur),sB=sinf(bur);V ko[ENG],ko2[ENG];memset(s->ifl,hammasi,kw*kh);int kamq=W<800,qimir=0,AQ=kamq?2:3;if(!eks[0])for(int i=0;i<1026;i++){float a=i*2.5f/640;eks[i]=expf(-a*a);}
  for(int i=0;i<s->n;i++){Buyum*B=s->b+i;const float*p=hol+i*6;int yangi=hammasi;for(int k=0;k<6;k++){if(fabsf(B->hol[k]-p[k])>1e-5f)yangi=1;B->hol[k]=p[k];}
    if(!yangi)continue;float esk[2][4];memcpy(esk[0],B->q0,16);memcpy(esk[1],B->q1,16);const Jism*j=B->j;
    float ca=cosf(p[3]),sa=sinf(p[3]),cb=cosf(p[4]),sb=sinf(p[4]),cc=cosf(p[5]),sc=sinf(p[5]);
    float G[9]={cB,0,sB,0,1,0,-sB,0,cB},RY[9]={ca,0,sa,0,1,0,-sa,0,ca},RX[9]={1,0,0,0,cb,-sb,0,sb,cb},RZ[9]={cc,-sc,0,sc,cc,0,0,0,1},a[9],b[9];
    kopm(RX,RY,a);kopm(RZ,a,b);kopm(G,b,B->h.m);for(int x=0;x<3;x++)for(int y=0;y<3;y++)B->h.mi[x*3+y]=B->h.m[y*3+x];
    float yar=j->H*.5f;V m=kop(B->h.m,v(0,yar,0)),c=kop(G,v(p[0],p[1]+yar-j->pol,p[2]));B->h.o=v(c.x-m.x,c.y-m.y,c.z-m.z);
    B->past=1e9f;for(int r=0;r<2;r++){float*q=r?B->q1:B->q0;q[0]=q[1]=1e9f;q[2]=q[3]=-1e9f;for(int k=0;k<8;k++){V z=kop(B->h.m,v((k&1?.5f:-.5f)*j->W,k&2?j->H:0,k&4?j->T:-j->T));z=qosh(z,B->h.o,1);if(z.y<B->past&&!r)B->past=z.y;if(r)z.y=-z.y;
        z=v(z.x-kam.x,z.y-kam.y,z.z-kam.z);float Z=dot(z,old);if(Z<100)Z=100;float x=W*.5f+dot(z,ong)*f/Z,y=H_*.5f-dot(z,tepa)*f/Z;if(x<q[0])q[0]=x;if(y<q[1])q[1]=y;if(x>q[2])q[2]=x;if(y>q[3])q[3]=y;}}
    if(!hammasi)for(int e=0;e<4;e++){const float*q=e<2?esk[e]:e==2?B->q0:B->q1;float ch=e&1?12:3;if(q[2]<=q[0])continue;int x0=(int)floorf((q[0]-ch)/8),x1=(int)floorf((q[2]+ch)/8),y0=(int)floorf((q[1]-ch)/8),y1=(int)floorf((q[3]+ch)/8);
      for(int y=y0<0?0:y0;y<=y1&&y<kh;y++)for(int x=x0<0?0:x0;x<=x1&&x<kw;x++)s->ifl[y*kw+x]=1;}
    if(fon){if(p[1]>5e4f)memset(B->niq,0,SX*SZ*2);else niqob(B,1);}qimir=1;}
  if(!qimir&&!hammasi)return 0;
  for(int i=0;i<s->n;i++){Holat*h=&s->b[i].h;ko[i]=kop(h->mi,v(kam.x-h->o.x,kam.y-h->o.y,kam.z-h->o.z));ko2[i]=kop(h->mi,v(kam2.x-h->o.x,kam2.y-h->o.y,kam2.z-h->o.z));}
  if(fon){memcpy(s->S0,s->S,SX*SZ*4);soya(s,1);
    if(!hammasi)for(int b=0;b<kh;b++)for(int a=0;a<kw;a++)if(!s->ifl[b*kw+a]){int ch=0;for(int k=0;k<5&&!ch;k++){float u=(a*8+(k==4?4:(k&1)*8)-W*.5f)/f,w=(H_*.5f-b*8-(k==4?4:(k>>1)*8))/f;V d=v(old.x+u,old.y+tepa.y*w,old.z+tepa.z*w);
        if(d.y>-1e-4f)continue;V p=qosh(kam,d,-kam.y/d.y);if(fabsf(polsoya(s->S,p)-polsoya(s->S0,p))>.0025f)ch=1;}s->ifl[b*kw+a]=ch;}}
  const unsigned char*ifl=s->ifl;kataklar(s,s->k0,kam,old,ong,tepa,f,0,ifl);
  int AW=W/AQ+2,AH=H_/AQ+2;
  if(fon){kataklar(s,s->k1,kam2,old2,ong,tepa2,f,1,ifl); /* polda aks: ko'zgudagi kamera, past aniqlik */
    int bx0=1e6,by0=1e6,bx1=-1,by1=-1;
    for(int b=0;b<AH;b++)for(int a=0;a<AW;a++){int x=a*AQ<W?a*AQ:W-1,y=b*AQ<H_?b*AQ:H_-1,kk=(y>>3)*kw+(x>>3);if(!ifl[kk])continue;if(a<bx0)bx0=a;if(a>bx1)bx1=a;if(b<by0)by0=b;if(b>by1)by1=b;
      float*o=s->A0+(b*AW+a)*4;o[0]=o[1]=o[2]=o[3]=0;const Katak*K=s->k1+kk;if(!K->n)continue;float u=(a*AQ-W*.5f)/f,w=(H_*.5f-b*AQ)/f;V d=birlik(v(old2.x+u,old2.y+tepa2.y*w,old2.z+tepa2.z*w));if(d.y<1e-4f)continue;
      V A;float bal;if(!otish(s,K,ko2,d,kam.y/d.y-1,1e9f,&A,&bal,0,0)||bal<-1)continue;float k=.30f*expf(-qis(bal,0,1e6f)/170.f)*(1-silliq(300,420,bal));o[0]=A.x*k;o[1]=A.y*k;o[2]=A.z*k;o[3]=k;}
    int r=1,ch=2*r+1;bx0=bx0-ch<0?0:bx0-ch;by0=by0-ch<0?0:by0-ch;bx1=bx1+ch>=AW?AW-1:bx1+ch;by1=by1+ch>=AH?AH-1:by1+ch; /* yaltiroq pol: aks sal xira */
    if(bx1>=0){float*q=malloc(16*(AW>AH?AW:AH));for(int b=by0;b<=by1;b++)memcpy(s->Ak+(b*AW+bx0)*4,s->A0+(b*AW+bx0)*4,16*(bx1-bx0+1));
      for(int g=0;g<2;g++){for(int b=by0;b<=by1;b++){float*p=s->Ak+b*AW*4;memcpy(q+bx0*4,p+bx0*4,16*(bx1-bx0+1));for(int a=bx0+r;a<=bx1-r;a++)for(int i=0;i<4;i++){float t=0;for(int k=-r;k<=r;k++)t+=q[(a+k)*4+i];p[a*4+i]=t/(2*r+1);}}
        for(int a=bx0;a<=bx1;a++){for(int b=by0;b<=by1;b++)memcpy(q+b*4,s->Ak+(b*AW+a)*4,16);for(int b=by0+r;b<=by1-r;b++)for(int i=0;i<4;i++){float t=0;for(int k=-r;k<=r;k++)t+=q[(b+k)*4+i];s->Ak[(b*AW+a)*4+i]=t/(2*r+1);}}}free(q);}}
  float*R=s->R;int soni=0;
  static const float sil[4][2]={{-.27f,-.23f},{.27f,.23f},{.23f,-.27f},{-.23f,.27f}};Qator*QR=0;
  if(fon){QR=malloc(sizeof(Qator)*3*H_);for(int c=0;c<3;c++)for(int y=0;y<H_;y++){float w=(H_*.5f-y-.5f-(c?sil[c-1][1]:0))/f;QR[c*H_+y]=qator_och(kam,old.y+tepa.y*w,old.z+tepa.z*w);}}
  for(int bosq=0;bosq<3;bosq++) /* 0: har ikkinchi piksel, 1: orasi (silliq joyda o'rtacha), 2: qirralarni silliqlash va chiqarish */
   for(int kb=0;kb<kh;kb++)for(int ka=0;ka<kw;ka++){if(!ifl[kb*kw+ka])continue;const Katak*K=s->k0+kb*kw+ka;soni+=!bosq;
    for(int y=kb*8;y<kb*8+8&&y<H_;y++)for(int x=ka*8;x<ka*8+8&&x<W;x++){float*px=R+(y*W+x)*4;
      if(bosq<2&&(((x|y)&1)!=bosq))continue;
      if(bosq<2&&!K->n){s->Z[y*W+x]=1e9f;s->I[y*W+x]=-1;}
      if(bosq==1&&x<W-1&&y<H_-1){int x0=x&~1,y0=y&~1,x1=x0+2<W?x0+2:x0,y1=y0+2<H_?y0+2:y0;const float*A=R+(y0*W+x0)*4,*B=R+(y0*W+x1)*4,*E=R+(y1*W+x0)*4,*F=R+(y1*W+x1)*4;float mx=0;
        for(int i=0;i<4;i++){float a=A[i],b=B[i],c=E[i],d=F[i],lo=a<b?a:b,hi=a>b?a:b;if(c<lo)lo=c;if(d<lo)lo=d;if(c>hi)hi=c;if(d>hi)hi=d;if(hi-lo>mx)mx=hi-lo;}
        if(mx<.028f){s->Z[y*W+x]=s->Z[y0*W+x0];s->I[y*W+x]=s->I[y0*W+x0];float u=(x&1)*.5f,w=(y&1)*.5f;for(int i=0;i<4;i++)px[i]=(A[i]*(1-u)+B[i]*u)*(1-w)+(E[i]*(1-u)+F[i]*u)*w;continue;}}
      if(bosq==2){float mx=0;if(x>0&&y>0&&x<W-1&&y<H_-1){int n[4]={-4,4,-4*W,4*W};for(int i=0;i<4;i++){float q=fabsf(px[n[i]]-px[0])+fabsf(px[n[i]+1]-px[1])+fabsf(px[n[i]+2]-px[2])+fabsf(px[n[i]+3]-px[3]);if(q>mx)mx=q;}}
        if(mx<=.27f){unsigned char*o=out+y*qator+x*(fon?3:4);float nz=fon?(((x*12.9898f+y*78.233f)-floorf((x*.129898f+y*.78233f))*100.f)*.01f-.5f)*.8f:0;for(int i=0;i<3;i++)o[i]=(unsigned char)qis(px[i]*255+.5f+nz,0,255);if(!fon)o[3]=(unsigned char)(px[3]*255+.5f);continue;}
        if(kamq&&fon){unsigned char*o=out+y*qator+x*3;for(int i=0;i<3;i++)o[i]=(unsigned char)((px[i]*.44f+.14f*(px[i-4]+px[i+4]+px[i-4*W]+px[i+4*W]))*255+.5f);continue;}} /* kichik nusxada arzon silliqlash */
      Katak qk;const Katak*KK=K;if(bosq&&fon&&K->n){qk.n=0;KK=&qk;int i=y*W+x;
        if(bosq==1){int x0=x&~1,y0=y&~1,x1=x0+2<W?x0+2:x0,y1=y0+2<H_?y0+2:y0;qoshni(s,y0*W+x0,&qk);qoshni(s,y0*W+x1,&qk);qoshni(s,y1*W+x0,&qk);qoshni(s,y1*W+x1,&qk);}
        else{qoshni(s,i,&qk);if(x>0)qoshni(s,i-1,&qk);if(x<W-1)qoshni(s,i+1,&qk);if(y>0)qoshni(s,i-W,&qk);if(y<H_-1)qoshni(s,i+W,&qk);}
        for(int a=1;a<qk.n;a++)for(int b=a;b>0&&qk.t[b-1]>qk.t[b];b--){float t=qk.t[b];qk.t[b]=qk.t[b-1];qk.t[b-1]=t;short u=qk.i[b];qk.i[b]=qk.i[b-1];qk.i[b-1]=u;}}
      if(bosq==1&&!KK->n){s->Z[y*W+x]=1e9f;s->I[y*W+x]=-1;}
      float yig[4]={0,0,0,0};int N=bosq==2?4:1;if(bosq==2&&fon){int i=y*W+x,q=s->I[i];N=x>0&&y>0&&x<W-1&&y<H_-1&&s->I[i-1]==q&&s->I[i+1]==q&&s->I[i-W]==q&&s->I[i+W]==q?1:2;} /* jism chetida 2, ichidagi keskin joyda 1 qo'shimcha namuna */
      if(bosq==2&&fon)for(int i=0;i<4;i++)yig[i]=px[i];
      for(int c=0;c<N;c++){float u=(x+.5f+(bosq==2?sil[c][0]:0)-W*.5f)/f,w=(H_*.5f-y-.5f-(bosq==2?sil[c][1]:0))/f;
        V q;float al=1;int tegdi=0;if(KK->n){V d=birlik(v(old.x+ong.x*u+tepa.x*w,old.y+tepa.y*w,old.z+ong.z*u+tepa.z*w));float yer=fon&&d.y<-1e-4f?-kam.y/d.y+1.f:1e9f;tegdi=otish(s,KK,ko,d,0,yer,&q,0,bosq<2?s->Z+y*W+x:0,s->I+y*W+x);}
        if(tegdi){}
        else if(!fon){q=v(0,0,0);al=0;}
        else{const Qator*qt=QR+(bosq==2?c+1:0)*H_+y;float pol=qt->pol,X=kam.x+u*qt->t;q=manzara(s,qt,X);
          if(pol>0){float k=qt->sz>0?1-.80f*pol*polsoya(s->S,v(X,0,qt->z)):1;q=v(q.x*k,q.y*k,q.z*(k*.9f+.1f));
            float ax=(u*f+W*.5f)/AQ,ay=(H_*.5f-w*f)/AQ;ax=qis(ax,0,AW-1.01f);ay=qis(ay,0,AH-1.01f);int a=(int)ax,b=(int)ay;ax-=a;ay-=b;const float*p0=s->Ak+(b*AW+a)*4,*p1=p0+AW*4;float e[4];
            for(int i=0;i<4;i++)e[i]=(p0[i]*(1-ax)+p0[4+i]*ax)*(1-ay)+(p1[i]*(1-ax)+p1[4+i]*ax)*ay,e[i]*=pol;q=v(q.x*(1-e[3])+e[0],q.y*(1-e[3])+e[1],q.z*(1-e[3])+e[2]);}}
        yig[0]+=qis(q.x,0,1)*al;yig[1]+=qis(q.y,0,1)*al;yig[2]+=qis(q.z,0,1)*al;yig[3]+=al;}
      if(bosq<2){for(int i=0;i<4;i++)px[i]=yig[i];}
      else{unsigned char*o=out+y*qator+x*(fon?3:4);float A=fon?1:yig[3]/4;for(int i=0;i<3;i++)o[i]=(unsigned char)(qis(fon?yig[i]/(N+1):(A>0?yig[i]/yig[3]:0),0,1)*255+.5f);if(!fon)o[3]=(unsigned char)(A*255+.5f);}}}
  free(QR);return soni;}
