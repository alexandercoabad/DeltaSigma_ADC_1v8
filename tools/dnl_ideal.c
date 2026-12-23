// Ideal first-order loop + CIC2 (R=128, bit-exact triangular window) + ramp histogram. usage: dnl seed hits_per_code offset_mV dither_mV
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
static unsigned long long s; static double u(){ s^=s<<13; s^=s>>7; s^=s<<17; return (s>>11)*(1.0/9007199254740992.0);}
int main(int c,char**v){
  s=88172645463325252ULL^(unsigned long long)atoll(v[1])*2654435761ULL; for(int i=0;i<20;i++)u();
  int hpc=atoi(v[2]); double off=atof(v[3])/400.0, dith=atof(v[4])/400.0;
  const int R=128; int nout=1023*hpc; long N=(long)nout*R+2*R;
  static int hist[1024]; double y=2*u()-1; int *b=malloc(sizeof(int)*(N+1)); double lo=-0.975, hi=0.975;
  for(long n=0;n<N;n++){ double x=lo+(hi-lo)*(double)n/N; double dd=dith>0?dith*sin(2*M_PI*0.1875*n):0; int d=(y>off+dd)?1:-1; b[n]=(d>0); y=y+x-d; }
  // CIC2: w[n]=sum_{k=0}^{254} h[k] b[n-k], h = conv(box128,box128)
  static int h[255]; for(int i=0;i<R;i++)for(int j=0;j<R;j++)h[i+j]++;
  for(long n=254+R; n<N; n+=R){ long w=0; for(int k=0;k<255;k++) w+=(long)h[k]*b[n-k]; int code=w>>4; if(code>1023)code=1023; hist[code]++; }
  for(int k=0;k<1024;k++)printf("%d\n",hist[k]); return 0; }
