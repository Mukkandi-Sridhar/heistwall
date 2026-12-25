// Quick kill test for the leading idea. NOT the final benchmark. Units: one ordinary payment = 1 on average.
// One bank, minute steps, 14 days. Share p of honest value carries outside proof and passes freely.
// The rest, and all theft, must draw from one allowance. Theft starts Saturday 01:00 of week 2, lasts 48 h.
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <stdint.h>
static uint64_t s; static double U(){s^=s<<13;s^=s>>7;s^=s<<17;return (s>>11)/9007199254740992.0;}
static double N(){return sqrt(-2*log(U()+1e-300))*cos(6.283185307*U());}
static int P(double l){ if(l<=0)return 0; if(l>50){int k=(int)(l+sqrt(l)*N()+.5);return k<0?0:k;} double L=exp(-l),q=1;int k=0;do{k++;q*=U();}while(q>L);return k-1;}
static double prof(int m){int d=(m/1440)%7,h=(m/60)%24;double w=d>=5?.25:1;double v=(h>=9&&h<18)?1:(h>=6&&h<22)?.3:.03;return w*v;}
typedef struct{double a;int t;int bad;}Q;
int main(int c,char**v){
 int seeds=atoi(v[1]); int M=14*1440; double tot=0; for(int m=0;m<7*1440;m++)tot+=prof(m);
 double perweek=70000; // honest payments a week
 double ps[]={0,.5,.9,.99}, cs[]={1.2,2.0}, bs[]={1,4};
 Q*q=malloc(sizeof(Q)*4000000);
 printf("proven,headroom,burst_h,policy,loss_in_hours_of_normal_flow,loss_no_control,honest_unproven_delayed_gt1h,honest_all_delayed_gt1h,honest_quiet_week_delayed\n");
 for(int ip=0;ip<4;ip++)for(int ic=0;ic<2;ic++)for(int ib=0;ib<2;ib++)for(int pol=0;pol<2;pol++){
  double L=0,LN=0,d1=0,n1=0,all=0,dq=0,nq=0;
  for(int sd=1;sd<=seeds;sd++){ s=88172645463325252ull+sd*7919; for(int i=0;i<9;i++)U();
   double p=ps[ip]; double hr=perweek/(7*24); double hu=hr*(1-p); double cap=bs[ib]*hu+3; double tok=cap;
   long H=0,T=0; double loss=0; int t0=7*1440+5*1440+60,t1=t0+2880; if(t1>M)t1=M;
   for(int m=0;m<M;m++){ double l=perweek*prof(m)/tot; tok=fmin(cap,tok+cs[ic]*l*(1-p));
     int k=P(l*(1-p)); for(int i=0;i<k;i++){q[T++]=(Q){exp(N()-.5),m,0};}
     all+=P(l*p)+k;
     if(m>=t0&&m<t1){ int kk=pol?1:20; for(int i=0;i<kk;i++)q[T++]=(Q){1.0,m,1}; } // pol0 flood, pol1 patient trickle
     while(H<T&&(tok>=q[H].a||tok>=cap-1e-9)){ tok-=q[H].a; if(q[H].bad)loss+=q[H].a; else{ int quiet=q[H].t<7*1440; if(quiet){nq++;dq+=(m-q[H].t>60);} n1++; d1+=(m-q[H].t>60);} H++; }
   }
   for(long i=H;i<T;i++)if(!q[i].bad){n1++;d1++;}
   L+=loss/hr; LN+=(double)(t1-t0)*(pol?1:20)/hr;
  }
  printf("%.2f,%.1f,%.0f,%s,%.2f,%.1f,%.3f,%.4f,%.4f\n",ps[ip],cs[ic],bs[ib],pol?"trickle":"flood",L/seeds,LN/seeds,d1/n1,d1/all,dq/nq);
 }}
