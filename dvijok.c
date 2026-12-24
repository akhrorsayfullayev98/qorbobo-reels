// Yozgi manzara -> qish. stdin: qatlam rangi (rgb24), 3-fayl: shaffofligi (gray). stdout: tayyor kadrlar.
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define W 1080
#define H 1920
#define SH 1600 /* manzara balandligi, pastini qor yopadi */
#define N (W*SH)
static float *ld(const char*d,const char*n){char p[512];snprintf(p,512,"%s/%s.f32",d,n);float*a=malloc(N*4);FILE*f=fopen(p,"rb");if(!f||fread(a,4,N,f)!=N){fprintf(stderr,"%s yo'q\n",p);exit(2);}fclose(f);return a;}
static inline float cl(float x){return x<0?0:x>1?1:x;}
static inline float ss(float a,float b,float x){float t=cl((x-a)/(b-a));return t*t*(3-2*t);}
static inline float mx(float a,float b,float k){return a+(b-a)*k;}
static float hs(int i,int k){float x=sinf(i*12.9898f+k*78.233f)*43758.547f;return x-floorf(x);}
// muz qirg'oqdan markazga o'sadi: v = 0 qirg'oq, 1 eng oxirida muzlaydigan joy
static inline float frozen(float v,float fz){return fz<=0?0:1-ss(fz*1.12f-.07f,fz*1.12f-.01f,v);}
// perspektivali to'lqin: uzoqda mayda va sekin, yaqinda yirik
static inline void wave(float x,float q,float t,float*hx,float*hy){
 float u=30*logf(1+q*14),s=.35f+1.65f*q,k=.034f/(.30f+q*1.0f);
 float a=sinf(u*1.55f+t*2.0f+1.4f*sinf(x*k*.42f+t*.35f)),b=sinf(u*2.7f-t*1.55f+x*k*.50f+1.1f*sinf(x*k*.23f-t*.27f)),c=sinf(u*4.6f+t*3.1f-x*k*.85f+sinf(x*k*1.3f+t*.5f)),e=sinf(u*.62f+t*1.05f+x*k*.17f);
 // mayda to'lqin rasmni "taroq" qilib buzmasin: siljish to'lqin uzunligiga mos
 float f=.84f/(1+q*14);
 #define LIM(A,K) fminf(s*(A),.15f/(f*(K)))
 *hx=LIM(2.1f,1.55f)*a+LIM(1.5f,2.7f)*b+LIM(.6f,4.6f)*c+LIM(1.8f,.62f)*e;*hy=LIM(.75f,1.55f)*a+LIM(.6f,2.7f)*b+LIM(.35f,4.6f)*c;}
int main(int c,char**v){
 const char*d=v[1];int nf=atoi(v[2]);FILE*ma=fopen(v[3],"rb");int one=c>4?atoi(v[4]):-1;
 float*R=ld(d,"r"),*G=ld(d,"g"),*B=ld(d,"b"),*sky=ld(d,"sky"),*wat=ld(d,"wat"),*gr=ld(d,"ground"),*warm=ld(d,"warm"),*far=ld(d,"far"),*Lb=ld(d,"lb"),*on=ld(d,"onset"),*fn=ld(d,"fine"),*up=ld(d,"up"),*dep=ld(d,"dep"),*ice=ld(d,"ice"),*ir=ld(d,"ir"),*ig=ld(d,"ig"),*ib=ld(d,"ib"),*wa=malloc(N*4);
 for(int i=0;i<N;i++)wa[i]=wat[i]*(1-sky[i]);
 float*S=malloc(N*12),*fl=malloc(W*H*4);unsigned char*O=malloc(W*H*3),*C=malloc(W*H*3),*A=malloc(W*H);
 for(int n=0;n<nf;n++){
  if(fread(C,1,W*H*3,stdin)!=W*H*3||fread(A,1,W*H,ma)!=W*H)return 3;
  if(one>=0&&n!=one)continue;
  float t=n/30.f,g=cl((t-1.5f)/38.f);g=g*g*(3-2*g)*.2f+g*.8f;float cg=ss(-.03f,.85f,g);float fz=ss(30.f,44.5f,t);fz=.5f*fz+.5f*cl((t-30.f)/14.5f);
  #pragma omp parallel for schedule(static,16)
  for(int i=0;i<N;i++){float r=R[i],gg=G[i],b=B[i],L=.299f*r+.587f*gg+.114f*b,lb=Lb[i],s=sky[i],w=wat[i]*(1-s),l=cl(1-s-w),vy=(i/W)/1100.f;float x=0,y=0,z=0;
   if(s>0){float tr=mx(.52f,.86f,cl(vy*1.6f)),tg=mx(.64f,.90f,cl(vy*1.6f)),tb=mx(.75f,.94f,cl(vy*1.6f)),dd=(L-lb)*.75f+(lb-.62f)*.16f,k=.86f*cg;x+=s*mx(r,tr+dd,k);y+=s*mx(gg,tg+dd,k);z+=s*mx(b,tb+dd,k);}
   if(l>0){float q=ss(0,1,(g-(on[i]*1.05f-.14f))/.47f),o=warm[i],f=far[i];float k=cg*mx(.92f,.34f,o);
    float lr=mx(r,L*.90f+.015f,k),lg=mx(gg,L*.985f+.02f,k),lz=mx(b,L*1.10f+.035f,k);
    float hi=L/(lb+.05f),th=mx(2.4f,.92f,q)+(fn[i]-.5f)*.35f*(1-.5f*q);float a=ss(th-.16f,th+.30f,hi)*ss(.10f,.24f,L)*.95f*q;
    float ff=cl(ss(mx(.80f,.42f,q),mx(.95f,.62f,q),L+(L-lb)*1.5f+(fn[i]-.5f)*.12f)+.22f)*q;a=mx(a,ff,f);a*=1-.80f*o;
    float lit=cl(L*1.35f+.16f+(L-lb)*.6f);
    lr=mx(lr,mx(.50f,.93f,lit),a);lg=mx(lg,mx(.605f,.955f,lit),a);lz=mx(lz,mx(.755f,.985f,lit),a);
    float gd=cl(gr[i]+up[i]);if(gd>0){float nz=.75f*fn[i]+.25f*cl(1-L*1.4f),cv=ss(nz-.12f,nz+.16f,q*1.3f-.13f)*gd,dt=L-lb;cv*=1-ss(-.05f,-.26f,dt)*.5f*(1-up[i]);float v2=cl(.88f+dt*.70f+(lb-.4f)*.25f);v2*=v2;
     lr=mx(lr,mx(.52f,.945f,v2),cv);lg=mx(lg,mx(.63f,.965f,v2),cv);lz=mx(lz,mx(.80f,.99f,v2),cv);}
    float hz=cg*(f*.22f+.06f);lr=mx(lr,.80f,hz);lg=mx(lg,.86f,hz);lz=mx(lz,.92f,hz);x+=l*lr;y+=l*lg;z+=l*lz;}
   if(w>0){float k=cg*.90f,m=ss(.25f,1,g)*(.10f+.25f*lb);x+=w*(mx(r,L*.80f+.03f,k)+m*.8f*.5f);y+=w*(mx(gg,L*.98f+.05f,k)+m*.95f*.5f);z+=w*(mx(b,L*1.14f+.085f,k)+m*1.05f*.5f);
    float ic=frozen(ice[i],fz);if(ic>0){float rim=(1-ic)*ic*.35f;x=mx(x,w*(ir[i]+rim)+(x-0)*(1-w),ic);y=mx(y,w*(ig[i]+rim)+y*(1-w),ic);z=mx(z,w*(ib[i]+rim)+z*(1-w),ic);}}
   S[3*i]=x;S[3*i+1]=y;S[3*i+2]=z;}
  memset(fl,0,W*H*4);float am=ss(.8f,16,t);int NF=900;
  for(int i=0;i<NF*am;i++){float z=hs(i,1);z*=z;float r=1.1f+z*3.6f,sp=70+z*210+hs(i,2)*30,a=(.35f+.5f*hs(i,3))*cl(NF*am-i),y=hs(i,5)+t*sp/(H+40);y=(y-floorf(y))*(H+40)-20;float x=hs(i,6)+t*(12+22*z)/(W+80);x=(x-floorf(x))*(W+80)-40+(8+18*z)*sinf(t*(.5f+hs(i,4))+i);int q=r*2+2;
   for(int yy=(int)y-q;yy<=(int)y+q;yy++)if(yy>=0&&yy<H)for(int xx=(int)x-q;xx<=(int)x+q;xx++)if(xx>=0&&xx<W){float e=(xx-x)*(xx-x)+(yy-y)*(yy-y),p=a*expf(-e/(r*r*.9f)),*k=fl+yy*W+xx;*k+=p-*k*p;}}
  float zo=1/(1+.07f*ss(0,1,n/(float)nf)); // sekin yaqinlashish
  #pragma omp parallel for schedule(static,16)
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){int i=y*W+x;float c3[3]={.8f,.85f,.9f};int al=A[i];float glint=0;
   if(al<255){float sx=(x-540)*zo+540,sy=(y-700)*zo+700;if(sy<SH-1.01f){int ix=sx,iy=sy;if(ix>W-2)ix=W-2;float fx=sx-ix,fy=sy-iy;int j0=iy*W+ix;if(wa[j0]>.02f){float q=dep[j0],m=wa[j0]*(1-frozen(ice[j0],fz)),hx,hy;wave(sx,q,t,&hx,&hy);sx+=m*hx;sy+=m*hy;if(sx<0)sx=0;ix=sx;iy=sy;if(ix>W-2)ix=W-2;if(iy>SH-2)iy=SH-2;if(wa[iy*W+ix]<.5f&&wa[j0]>.9f){iy=(int)((y-700)*zo+700);sy=iy;}fx=sx-ix;fy=sy-iy;glint=m*hy;}float*p=S+3*(iy*W+ix);for(int k=0;k<3;k++)c3[k]=mx(mx(p[k],p[k+3],fx),mx(p[k+3*W],p[k+3*W+3],fx),fy);}
    if(glint!=0){float gl=glint*(.016f+.030f*(c3[0]+c3[1]+c3[2])/3);for(int k=0;k<3;k++)c3[k]+=gl;}
    float q=fl[i];c3[0]=mx(c3[0],.97f,q);c3[1]=mx(c3[1],.985f,q);c3[2]=mx(c3[2],1,q);}
   float di=((x*7+y*13+n*5)&15)/16.f;for(int k=0;k<3;k++){float u=cl(c3[k])*(255-al)+C[3*i+k]+di;O[3*i+k]=u>255?255:(int)u;}}
  fwrite(O,1,W*H*3,stdout);}
 return 0;}
