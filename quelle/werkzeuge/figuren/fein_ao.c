#include <math.h>
#include <stdlib.h>
/* Verdeckung je Punkt: Strahlen in die Halbkugel, Reichweite R, nah stärker */
typedef struct {float a[3],e1[3],e2[3];} T;
void ao(int nv,const float*P,const float*N,int nt,const int*I,int nr,const float*D,float R,float*out){
  T*t=malloc(sizeof(T)*nt); float(*bb)[6]=malloc(sizeof(float)*6*nt);
  for(int i=0;i<nt;i++){const float*a=P+3*I[3*i],*b=P+3*I[3*i+1],*c=P+3*I[3*i+2];for(int k=0;k<3;k++){t[i].a[k]=a[k];t[i].e1[k]=b[k]-a[k];t[i].e2[k]=c[k]-a[k];float lo=fminf(a[k],fminf(b[k],c[k])),hi=fmaxf(a[k],fmaxf(b[k],c[k]));bb[i][k]=lo;bb[i][k+3]=hi;}}
  int*cand=malloc(sizeof(int)*nt);
  for(int v=0;v<nv;v++){const float*n=N+3*v;float o[3];for(int k=0;k<3;k++)o[k]=P[3*v+k]+n[k]*0.004f;int nc=0;
    for(int i=0;i<nt;i++){int in=1;float mx=0;for(int k=0;k<3;k++){if(bb[i][k]>o[k]+R||bb[i][k+3]<o[k]-R){in=0;break;}}if(!in)continue;
      /* ganz unter der Tangentialebene: weg */ const float*a=t[i].a;float d0=(a[0]-o[0])*n[0]+(a[1]-o[1])*n[1]+(a[2]-o[2])*n[2],d1=d0+t[i].e1[0]*n[0]+t[i].e1[1]*n[1]+t[i].e1[2]*n[2],d2=d0+t[i].e2[0]*n[0]+t[i].e2[1]*n[1]+t[i].e2[2]*n[2];mx=fmaxf(d0,fmaxf(d1,d2));if(mx<=0)continue;cand[nc++]=i;}
    float s=0,w=0;for(int r=0;r<nr;r++){const float*d=D+3*r;float c=d[0]*n[0]+d[1]*n[1]+d[2]*n[2];if(c<=0.02f)continue;w+=c;float best=R;
      for(int q=0;q<nc;q++){T*x=&t[cand[q]];float p[3]={d[1]*x->e2[2]-d[2]*x->e2[1],d[2]*x->e2[0]-d[0]*x->e2[2],d[0]*x->e2[1]-d[1]*x->e2[0]};float de=x->e1[0]*p[0]+x->e1[1]*p[1]+x->e1[2]*p[2];if(fabsf(de)<1e-12f)continue;float f=1/de;float s0[3]={o[0]-x->a[0],o[1]-x->a[1],o[2]-x->a[2]};float u=f*(s0[0]*p[0]+s0[1]*p[1]+s0[2]*p[2]);if(u<0||u>1)continue;float qv[3]={s0[1]*x->e1[2]-s0[2]*x->e1[1],s0[2]*x->e1[0]-s0[0]*x->e1[2],s0[0]*x->e1[1]-s0[1]*x->e1[0]};float vv=f*(d[0]*qv[0]+d[1]*qv[1]+d[2]*qv[2]);if(vv<0||u+vv>1)continue;float h=f*(x->e2[0]*qv[0]+x->e2[1]*qv[1]+x->e2[2]*qv[2]);if(h>1e-4f&&h<best)best=h;}
      s+=c*(1-powf(1-best/R,1.5f));}
    out[v]=w>0?s/w:1;}
  free(t);free(bb);free(cand);}
