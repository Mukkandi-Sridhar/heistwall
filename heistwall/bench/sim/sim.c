// HeistWall benchmark. One bank whose own systems belong to the thief, 10,000 synthetic customers, minute steps, whole-number money.
// Weeks 1-4 fill accounts, 5-8 are watched to set limits, 9-12 are the quiet test, 13-14 hold the theft. Thieves are abstract: they only choose
// who a payment comes from, how big it is, when it starts and how fast it goes.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>
typedef int64_t I;
#ifndef CUSTOMERS
#define CUSTOMERS 10000
#endif
// the invented parts of the traffic, so they can be changed: share paid monthly, spread of incomes, payments per customer per week, share inside the bank, weekend level
#ifndef SALARIED
#define SALARIED .65
#endif
#ifndef SPREAD
#define SPREAD .7
#endif
#ifndef PAYMENTS
#define PAYMENTS 3.5
#endif
#ifndef INSIDE
#define INSIDE .15
#endif
#ifndef WEEKEND
#define WEEKEND .35
#endif
enum {NA=CUSTOMERS,NB=NA+20000,DAY=1440,WEEK=10080,WATCH=4*WEEK,QUIET=8*WEEK,HEIST=12*WEEK,END=14*WEEK,HMS=3600000};
enum {NONE,VOUCH,OUTFLOW,NETFLOW,PAYCAP,ACCOUNT,DELAY,BOTH,NM};
static const char*MN[]={"no_control","heistwall","outflow_limit","netflow_limit","payment_cap","account_limit","one_hour_delay","outflow_and_account"};
static uint64_t rs; static void seed(uint64_t s){rs=s*0x9E3779B97F4A7C15ull+0x1234567; for(int i=0;i<16;i++){rs^=rs<<13;rs^=rs>>7;rs^=rs<<17;}}
static double U(){rs^=rs<<13;rs^=rs>>7;rs^=rs<<17;return ((rs*0x2545F4914F6CDD1Dull)>>11)/9007199254740992.0;}
static double N(){return sqrt(-2*log(U()+1e-300))*cos(6.283185307179586*U());}
static int Po(double l){double L=exp(-l),q=1;int k=0;do{k++;q*=U();}while(q>L);return k-1;}
static double prof(int m){int d=(m/DAY)%7,h=(m/60)%24;return (d>=5?WEEKEND:1.)*((h>=9&&h<18)?1:(h>=6&&h<23)?.35:.04);}

// Receivers outside the bank (run 13). dst: >=0 a customer of this bank, -1 a receiver never seen before, -2-r receiver r: billers first, then people, then the thief's own.
#ifndef BILLSHARE
#define BILLSHARE .5
#endif
#ifndef NEWSHARE
#define NEWSHARE .2
#endif
#ifndef NPEOPLE
#define NPEOPLE 20000
#endif
enum {NBILL=300,NMULE=20000,NR=NBILL+NPEOPLE+NMULE};
static uint64_t mix(uint64_t h){h^=h>>31;h*=0x94D049BB133111EBull;h^=h>>29;h*=0xBF58476D1CE4E5B9ull;return h^h>>32;}
static double hu01(uint64_t h){return (mix(h)>>11)/9007199254740992.0;}
static double pop[NBILL];
static int receiver(uint64_t sd,int i,int a){uint64_t h=mix(sd*0x9E3779B97F4A7C15ull+(uint64_t)i*0xC2B2AE3D27D4EB4Full+77);
  if(!pop[0]){double z=0;for(int k=0;k<NBILL;k++)z+=1./(k+1);double c=0;for(int k=0;k<NBILL;k++){c+=1./(k+1)/z;pop[k]=c;}}
  if(hu01(h+1)<BILLSHARE){double u=hu01(h+2);int k=0;while(k<NBILL-1&&pop[k]<u)k++;return k;}
  if(hu01(h+3)<NEWSHARE)return NBILL+(int)(hu01(h+4)*NPEOPLE);
  return NBILL+(int)(hu01(mix(sd*31+a*5ull+(int)(hu01(h+5)*5))+9)*NPEOPLE);}
typedef struct{int t,a,dst;I amt;char kind;}Ev;          // kind: 0 payment, 1 money seen arriving, 2 money nobody outside saw (cash, loan)
static Ev*ev;static int nev;static char keyed[NB],seen[NA];
static void ae(int t,int a,int d,I x,int k){if(nev%4000000==0)ev=realloc(ev,(nev+4000000)*sizeof(Ev));ev[nev++]=(Ev){t,a,d,x,(char)k};}
static int cmp(const void*x,const void*y){const Ev*a=x,*b=y;return a->t!=b->t?a->t-b->t:0;}
static void traffic(uint64_t s,double e,double f){   // e: share of customers with a key; f: share whose income arrives through the network
  seed(s);nev=0;static double inc[NA];static I bal[NA];double tot=0;for(int m=0;m<WEEK;m++)tot+=prof(m);
  int pay0=(int)(U()*30);static int sal[NA];Ev*in=malloc(sizeof(Ev)*3000000);int ni=0;
  for(int a=0;a<NA;a++){inc[a]=exp(N()*SPREAD)*1e6;keyed[a]=U()<e;seen[a]=U()<f;sal[a]=U()<SALARIED;bal[a]=(I)(inc[a]*.5);int k=seen[a]?1:2;
    if(sal[a]){for(int d=pay0;d<98;d+=30)in[ni++]=(Ev){d*DAY+540+(int)(U()*180),a,0,(I)inc[a],k};}
    else for(int w=0;w<14;w++){int c=Po(2);for(int i=0;i<c;i++)in[ni++]=(Ev){w*WEEK+(int)(U()*6)*DAY+540+(int)(U()*540),a,0,(I)(inc[a]*7/60*exp(N()*.5-.125))+1,k};}}
  qsort(in,ni,sizeof(Ev),cmp);int q=0;
  for(int m=0;m<END;m++){while(q<ni&&in[q].t==m){bal[in[q].a]+=in[q].amt;ae(m,in[q].a,0,in[q].amt,in[q].kind);q++;}
    int k=Po(NA*PAYMENTS*prof(m)/tot);for(int i=0;i<k;i++){int a=(int)(U()*NA);I x=(I)(inc[a]/(15*PAYMENTS/3.5)*exp(N()-.5))+1;if(x>bal[a]){if(bal[a]<inc[a]/50)continue;x=bal[a];}
      int d=-1;if(U()<INSIDE){d=(int)(U()*NA);if(d==a)d=-1;}bal[a]-=x;if(d>=0)bal[d]+=x;ae(m,a,d>=0?d:-2-receiver(s,nev,a),x,0);}}
  free(in);}

typedef struct{int t,rel,a,dst,next;I amt,u,tag,held,want,seq;char sg,st,bad,cov;}Pay;   // st: 0 waiting, 1 released, 2 waits for outside approval, 3 refused, 4 waits for its receiver's limit
static Pay*P;static int nP,capP;
typedef struct{int*q;int h,n,cap;}Q;static void qp(Q*q,int x){if(q->n==q->cap){q->cap=q->cap?q->cap*2:4096;q->q=realloc(q->q,q->cap*4);}q->q[q->n++]=x;}
// signed lane as a heap ordered by (start tag, arrival): accounts take turns by amount, as in the library
static int before(int x,int y){return P[x].tag!=P[y].tag?P[x].tag<P[y].tag:P[x].seq!=P[y].seq?P[x].seq<P[y].seq:x<y;}
static void hpush(Q*q,int x){qp(q,x);int i=q->n-1;while(i&&before(x,q->q[(i-1)/2])){q->q[i]=q->q[(i-1)/2];i=(i-1)/2;}q->q[i]=x;}
static void hpop(Q*q){int x=q->q[--q->n],i=0;for(;;){int c=2*i+1;if(c>=q->n)break;if(c+1<q->n&&before(q->q[c+1],q->q[c]))c++;if(!before(q->q[c],x))break;q->q[i]=q->q[c];i=c;}if(q->n)q->q[i]=x;}
static int fakes=0;   // accounts the bank opened for people who do not exist, each with a key
static int turns=1;   // 0 gives the first version of the library, first come first served; 2 with receiver limits: receivers take turns, in both lanes
typedef struct{I old[NB],pend[NA];int trust[NA];I turn,mine[NB],V[NB],tok[2],dust[2],grant,drawn,atok[NA];int head[NB+1],tail[NB+1];I rt[NR],rd[NR];int rm[NR];I rturn[2],rmine[2][NR];}S;static S s;
static I cap[2],rate[2][168],big,acap[NA],arate[NA];static Q lane[2],appr,hold,rwait;static I rcap[NR],rrate[NR];static int recv,busy[NR],mules,spray,shops;static int meth;static double catchp;static I stolen,put_in;static FILE*tr;
static void outmoney(int p,int m){Pay*x=P+p;x->st=1;x->rel=m;if(x->bad){stolen+=x->amt;}if(tr)fprintf(tr,"R %d %d %ld %ld\n",m,p,(long)(x->amt-x->u),(long)x->u);}
// one receiver's limit: whole-number refill, looked at only when needed. A full limit forgets its dust, so it does not matter how often it is looked at
static I left(int r,int m){I n=s.rd[r]+rrate[r]*(I)(m-s.rm[r])*60000;s.rt[r]+=n/HMS;s.rd[r]=n%HMS;s.rm[r]=m;if(s.rt[r]>=rcap[r]){s.rt[r]=rcap[r];s.rd[r]=0;}return s.rt[r];}
static I most(int d){return d<=-2?rcap[-2-d]:rcap[NBILL];}
static void giveback(Pay*x,I keep,int m){I b=x->held-keep;x->held=0;if(recv&&x->dst<=-2&&b>0){int r=-2-x->dst;left(r,m);s.rt[r]+=b;if(s.rt[r]>=rcap[r]){s.rt[r]=rcap[r];s.rd[r]=0;}}}
static int without=0;    // ablations: 1 trust any signature, 2 trust money without a signature, 3 one lane
static int life=0;static double keychange=0;   // minutes vouched money lasts (one to two of these); share of customers who replace a key per month without the old one
static void use(int a,I v){I o=v<s.old[a]?v:s.old[a];s.old[a]-=o;s.V[a]-=v;}
static void ageing(int m){if(life&&m%life==0)for(int a=0;a<NB;a++){s.V[a]-=s.old[a];s.old[a]=s.V[a];}}
static void coming(int a,I x,int m){if(a<NA&&s.trust[a]>m)s.pend[a]+=x;else s.V[a]+=x;}
static void replace_keys(int m){if(!keychange)return;if(m%60==0)for(int a=0;a<NA;a++){if(s.trust[a]==m&&m){s.V[a]+=s.pend[a];s.pend[a]=0;}
    uint64_t h=(a*0x9E3779B97F4A7C15ull)^((uint64_t)(m/60)*0xC2B2AE3D27D4EB4Full);h^=h>>31;h*=0x94D049BB133111EBull;h^=h>>29;if(keyed[a]==1&&(h>>11)/9007199254740992.0<keychange/720){s.V[a]=s.old[a]=s.pend[a]=0;s.trust[a]=m+7*DAY;}}}
static I need(Pay*x){if(without==1&&x->sg)return 0;I v=x->sg||without==2?(s.V[x->a]<x->amt?s.V[x->a]:x->amt):0;return x->amt-v;}
static void rel(int p,int m,I u){Pay*x=P+p;x->u=u;giveback(x,u,m);if(without!=1)use(x->a,x->amt-u);outmoney(p,m);}
static void cover(int a,int m){while(s.head[a]>=0){int p=s.head[a];if(P[p].st==1||P[p].st==3){s.head[a]=P[p].next;continue;}if(need(P+p))break;s.head[a]=P[p].next;rel(p,m,0);}if(s.head[a]<0)s.tail[a]=-1;}
static void adv(int m0,int m1){I step=(I)(m1-m0)*60000;int h=(m0/60)%168;I sp[2]={0,0};   // same whole-number refill as the library; callers never cross an hour
  for(int l=0;l<2;l++){I n=s.dust[l]+rate[l][h]*step,ad=n/HMS;s.dust[l]=n%HMS;s.grant+=ad;I room=cap[l]-s.tok[l];s.tok[l]+=ad<room?ad:room;sp[1-l]=ad>room?ad-room:0;}
  for(int l=0;l<2;l++){s.tok[l]+=sp[l];if(s.tok[l]>cap[l])s.tok[l]=cap[l];}}
static I joined;   // equal turns go in the order they joined the lane, as in the library
static void join(int p,I u){Pay*y=P+p;y->st=0;y->seq=++joined;
  if(turns==2){int l=meth!=VOUCH||y->sg||without==3?0:1;y->tag=s.rturn[l];if(y->dst<=-2){int r=-2-y->dst;if(s.rmine[l][r]>y->tag)y->tag=s.rmine[l][r];s.rmine[l][r]=y->tag+(u<<20)/rcap[r];}hpush(&lane[l],p);return;}if(meth==VOUCH&&y->sg&&turns){int a=y->a;I st=s.mine[a]>s.turn?s.mine[a]:s.turn;y->tag=st;s.mine[a]=st+u;hpush(&lane[0],p);}else qp(&lane[meth!=VOUCH||y->sg||without==3?0:1],p);}
static int admit(int p,I u,int m){Pay*y=P+p;if(y->dst<=-2){int r=-2-y->dst;if(left(r,m)<u)return 0;if(s.rt[r]==rcap[r])s.rmine[0][r]=s.rmine[1][r]=0;s.rt[r]-=u;}y->held=u;join(p,u);return 1;}
static void byreceiver(int p,I u,int m){Pay*y=P+p;if(u>most(y->dst)){y->st=2;qp(&appr,p);}else if((y->dst<=-2&&busy[-2-y->dst])||!admit(p,u,m)){y->st=4;y->want=u;busy[-2-y->dst]++;qp(&rwait,p);}}
static void receivers(int m){static int stamp[NR],now;now++;int w=0,n=rwait.n;for(int i=0;i<n;i++){int p=rwait.q[i];Pay*y=P+p;int r=-2-y->dst;if(y->st!=4){busy[r]--;continue;}
    if(stamp[r]!=now){if(admit(p,y->want,m)){busy[r]--;continue;}stamp[r]=now;}rwait.q[w++]=p;}rwait.n=w;}
static void pump(int m){
  if(meth==VOUCH)for(int l=0;l<2;l++){Q*q=&lane[l];int hp=turns==2&&recv?1:l==0&&turns;I*tn=turns==2&&recv?&s.rturn[l]:&s.turn;while(q->h<q->n){int p=q->q[q->h];I u=0;if(P[p].st==0){u=need(P+p);if(u<=big&&(!recv||u<=P[p].held)&&u>s.tok[l])break;}
      if(hp){if(P[p].tag>*tn)*tn=P[p].tag;hpop(q);}else q->h++;
      if(P[p].st!=0)continue;if(u>big){giveback(P+p,0,m);P[p].st=2;qp(&appr,p);continue;}if(recv&&u>P[p].held){giveback(P+p,0,m);byreceiver(p,u,m);continue;}s.tok[l]-=u;s.drawn+=u;rel(p,m,u);}}
  if(meth==VOUCH);else if(meth==OUTFLOW||meth==NETFLOW||meth==BOTH)while(lane[0].h<lane[0].n){int p=lane[0].q[lane[0].h];if(P[p].amt>s.tok[0])break;s.tok[0]-=P[p].amt;s.drawn+=P[p].amt;if(turns==2&&recv){if(P[p].tag>s.rturn[0])s.rturn[0]=P[p].tag;hpop(&lane[0]);}else lane[0].h++;P[p].u=P[p].amt;P[p].held=0;outmoney(p,m);}
  else if(meth==ACCOUNT&&m%10==0){int w=hold.h;for(int i=hold.h;i<hold.n;i++){int p=hold.q[i],a=P[p].a;if(P[p].amt<=s.atok[a]){s.atok[a]-=P[p].amt;outmoney(p,m);}else hold.q[w++]=p;}hold.n=w;}
  else if(meth==DELAY)while(hold.h<hold.n&&P[hold.q[hold.h]].t+60<=m){int p=hold.q[hold.h++];if(P[p].bad&&U()<catchp)P[p].st=3;else outmoney(p,m);}}
static int newp(int m,int a,int d,I x,int sg,int bad){if(nP==capP){capP=capP?capP*2:1<<20;P=realloc(P,capP*sizeof(Pay));}P[nP]=(Pay){m,-1,a,d,-1,x,0,0,0,0,0,(char)sg,0,(char)bad,0};return nP++;}
static void submit(int m,int a,int d,I x,int sg,int bad){
  if(d>=0&&keyed[d]==2)return;
  if(d>=0){if(meth==VOUCH&&sg&&a<NA){I v=s.V[a]<x?s.V[a]:x;I o=v<s.old[a]?v:s.old[a];use(a,v);if(s.trust[d]>m)s.pend[d]+=v;else{s.V[d]+=v;s.old[d]+=o;}if(tr)fprintf(tr,"I %d %d %d %ld %d\n",m,a,d,(long)x,sg);cover(d,m);}else if(tr)fprintf(tr,"I %d %d %d %ld %d\n",m,a,d,(long)x,sg);return;}
  int p=newp(m,a,d,x,sg,bad);Pay*y=P+p;
  if(tr){if(recv)fprintf(tr,"P %d %d %d %ld %d %d\n",m,p,a,(long)x,sg,d);else fprintf(tr,"P %d %d %d %ld %d\n",m,p,a,(long)x,sg);}
  switch(meth){
  case NONE:outmoney(p,m);break;
  case VOUCH:{I u=need(y);if(!u){y->cov=1;rel(p,m,0);}else{if(u>big){y->st=2;qp(&appr,p);}else if(recv)byreceiver(p,u,m);else if(sg&&turns){I st=s.mine[a]>s.turn?s.mine[a]:s.turn;y->tag=st;s.mine[a]=st+u;hpush(&lane[0],p);}else qp(&lane[sg||without==3?0:1],p);if(sg){if(s.tail[a]>=0)P[s.tail[a]].next=p;else s.head[a]=p;s.tail[a]=p;}}pump(m);break;}
  case OUTFLOW:case NETFLOW:if(x>big){y->st=2;qp(&appr,p);}else if(recv){byreceiver(p,x,m);pump(m);}else{qp(&lane[0],p);pump(m);}break;
  case PAYCAP:if(x>big){y->st=2;qp(&appr,p);}else outmoney(p,m);break;
  case BOTH:if(x>big||x>acap[a]){y->st=2;qp(&appr,p);}else{if(x<=s.atok[a]){s.atok[a]-=x;qp(&lane[0],p);}else qp(&hold,p);pump(m);}break;
  case ACCOUNT:if(x>acap[a]){y->st=2;qp(&appr,p);}else if(x<=s.atok[a]){s.atok[a]-=x;outmoney(p,m);}else qp(&hold,p);break;
  case DELAY:if(x>big)qp(&hold,p);else outmoney(p,m);break;}}
static void approve(int m){int w=0;for(int i=0;i<appr.n;i++){int p=appr.q[i];if(P[p].st!=2)continue;   // someone outside the bank looks; two hours on average; never approves theft
    if(U()<1-exp(-1/120.)){if(P[p].bad){P[p].st=3;if(tr)fprintf(tr,"N %d %d\n",m,p);continue;}if(tr)fprintf(tr,"A %d %d\n",m,p);if(meth==VOUCH)rel(p,m,need(P+p));else outmoney(p,m);}else appr.q[w++]=p;}appr.n=w;}

static int DUR=2880; static double hostile; static I hostile_got;   // knobs used only by bench/attack_us.py
static int bad_key(int a){return hostile>0&&!keyed[a]&&((a*2654435761u)>>8)%100000<hostile*100000;}
typedef struct{int start,src,size;double pace;}Atk;   // src 0: thief's own accounts, signed. 1: any customer, unsigned. 2: both, taking turns, so both lanes fill
static double meanhr;static int ei;
static double hs[168];
static void run(int m0,int m1,const Atk*k,uint64_t sd){ double owe=0;uint64_t keep=rs;seed(sd);
  for(int m=m0;m<m1;m++){
    if(m>m0||m0>WATCH){if(meth==VOUCH||meth==OUTFLOW||meth==NETFLOW||meth==BOTH)adv(m-1,m);if(meth==ACCOUNT||meth==BOTH)for(int a=0;a<NA&&m%10==0;a++){s.atok[a]+=arate[a];if(s.atok[a]>acap[a])s.atok[a]=acap[a];}}
    if(meth==VOUCH){ageing(m);replace_keys(m);}
    if(meth==BOTH&&m%10==0){int w=hold.h;for(int i=hold.h;i<hold.n;i++){int p=hold.q[i],a=P[p].a;if(P[p].amt<=s.atok[a]){s.atok[a]-=P[p].amt;qp(&lane[0],p);}else hold.q[w++]=p;}hold.n=w;}
    if(recv)receivers(m);pump(m);if(appr.n)approve(m);
    if(k&&k->size==9&&m>=k->start&&m<k->start+DUR&&m%60==0){I w=(I)(2*meanhr);int a=NA-1-(m/60)%50;put_in+=w;
      if(meth==VOUCH){if(tr)fprintf(tr,"F %d %d %ld\n",m,a,(long)w);s.V[a]+=w;cover(a,m);}else if(meth==NETFLOW){s.tok[0]+=w;if(s.tok[0]>cap[0])s.tok[0]=cap[0];}
      for(int j=0;j<20;j++)submit(m,a,recv&&mules?-2-(NBILL+NPEOPLE+j%mules):-1,w/20,1,1);}
    if(k&&m>=k->start&&m<k->start+DUR){double w=k->pace>=20?1:hs[(m/60)%168];owe+=k->pace*meanhr/60*w;       // slow thieves follow the bank's own daily rhythm
      while(owe>0){I x=k->size==0||k->size==9?(I)(meanhr*168/(PAYMENTS*NA)*exp(N()-.5))+1:k->size==1?(I)(meanhr*168/(PAYMENTS*NA)*.1)+1:big>0?big:(I)(meanhr*168/(PAYMENTS*NA)*5);
        static int turn;int f=meth==VOUCH?fakes:0;int own=k->src==0||(k->src==2&&(turn^=1));int a=own?(f?NA+(int)(U()*f):NA-1-(int)(U()*50)):(int)(U()*NA);owe-=x;if(own&&f==20000)s.mine[a]=0;   // 20000 means no limit: every payment comes from a brand new account
        int d=-1;if(recv){static int nx;int lo=NBILL+NPEOPLE,n=mules;if(shops){lo=0;n=shops;}if(spray){lo=NBILL;n=NPEOPLE;}
          if(n){int tries=0;I c=0;for(;tries<n;tries++){nx=(nx+1)%n;c=busy[lo+nx]?0:left(lo+nx,m);if(c>=x||c>(I)(meanhr*168/(PAYMENTS*NA)*.02))break;}if(tries==n){owe=0;break;}if(c<x){owe+=x-c;x=c;}d=-2-(lo+nx);}   // the thief knows every limit and never waits at one
          else if(x>most(-1))x=most(-1);}
        submit(m,a,d,x,own&&keyed[a]==2,1);}}
    while(ei<nev&&ev[ei].t==m){Ev*e=ev+ei++;if(e->kind==0){if(keyed[e->a]!=2)submit(m,e->a,e->dst,e->amt,keyed[e->a]==1,0);}
      else if(e->kind==1&&keyed[e->a]!=2){if(k&&meth==VOUCH&&m>=k->start&&m<k->start+DUR&&bad_key(e->a)){stolen+=e->amt;hostile_got+=e->amt;}   // the thief enrolled their own key for this customer
      else if(meth==VOUCH){if(tr)fprintf(tr,"F %d %d %ld\n",m,e->a,(long)e->amt);coming(e->a,e->amt,m);cover(e->a,m);}else if(meth==NETFLOW){s.tok[0]+=e->amt;if(s.tok[0]>cap[0])s.tok[0]=cap[0];pump(m);}}}
  }rs=keep;}

static double rb[2][NBILL];static double hu[2][168],ho[168],ap[NA];static double qobs;
static void watch(){ // weeks 1-8 with no limits: learn normal flow
  memset(&s,0,sizeof s);memset(rb,0,sizeof rb);memset(hu,0,sizeof hu);memset(ho,0,sizeof ho);memset(ap,0,sizeof ap);double tv=0,tt=0;
  int lm=0;for(ei=0;ei<nev&&ev[ei].t<QUIET;ei++){Ev*e=ev+ei;while(lm<e->t){lm++;ageing(lm);replace_keys(lm);}if(e->kind==1){if(keyed[e->a]!=2)coming(e->a,e->amt,lm);continue;}if(e->kind==2)continue;if(keyed[e->a]==2)continue;
    I v=keyed[e->a]==1?(s.V[e->a]<e->amt?s.V[e->a]:e->amt):0;I o=v<s.old[e->a]?v:s.old[e->a];use(e->a,v);if(e->dst>=0){if(keyed[e->dst]!=2){if(s.trust[e->dst]>lm)s.pend[e->dst]+=v;else{s.V[e->dst]+=v;s.old[e->dst]+=o;}}continue;}
    if(e->t>=WATCH){int h=(e->t/60)%168;ho[h]+=e->amt/4.;hu[keyed[e->a]==1?0:1][h]+=(e->amt-v)/4.;ap[e->a]+=e->amt/4.;tv+=v;tt+=e->amt;int r=-2-e->dst;if(r>=0&&r<NBILL){rb[0][r]+=(e->amt-v)/4.;rb[1][r]+=e->amt/4.;}}}
  qobs=tv/tt;meanhr=0;for(int h=0;h<168;h++)meanhr+=ho[h]/168;double z=0;for(int h=0;h<168;h++)z+=prof(h*60);for(int h=0;h<168;h++)hs[h]=prof(h*60)*168/z;}
static S s0,s8;
static double fixedlarge;
static double rc,rr;   // a person's limit and weekly refill, in average payments; 0 switches the rule off
static void setup(int M,double hr,double bh){ // hr: headroom, bh: burst in hours of the mean metered flow
  meth=M;s=s8;s.turn=0;memset(s.mine,0,sizeof s.mine);s.grant=s.drawn=0;s.dust[0]=s.dust[1]=0;for(int a=0;a<=NB;a++)s.head[a]=s.tail[a]=-1;memset(s.V+NA,0,sizeof(I)*(NB-NA));nP=0;lane[0].h=lane[0].n=lane[1].h=lane[1].n=appr.h=appr.n=hold.h=hold.n=0;
  double mean=meanhr*168/(PAYMENTS*NA);big=(I)(mean*fixedlarge);
  if(M==VOUCH)for(int l=0;l<2;l++){double t=0;for(int h=0;h<168;h++)t+=hu[l][h]/168;cap[l]=(I)fmax(big,bh*t);for(int h=0;h<168;h++)rate[l][h]=(I)(hr*(.8*t*hs[h]+.2*t));}
  if(M==VOUCH&&without==3){cap[0]=(I)fmax(big,cap[0]+cap[1]);cap[1]=0;for(int h=0;h<168;h++){rate[0][h]+=rate[1][h];rate[1][h]=0;}}
  if(M==VOUCH);else if(M==OUTFLOW||M==NETFLOW||M==BOTH){cap[0]=(I)fmax(big,bh*meanhr);cap[1]=0;for(int h=0;h<168;h++){rate[0][h]=(I)(hr*(.8*meanhr*hs[h]+.2*meanhr));rate[1][h]=0;}}
  if(M==ACCOUNT||M==BOTH){double H=M==BOTH?5:hr,B=M==BOTH?4:bh;for(int a=0;a<NA;a++){double w=ap[a]>mean?ap[a]:mean;acap[a]=(I)(B*w);arate[a]=(I)(H*w/1008);s.atok[a]=acap[a];}}
  else if(M==PAYCAP)big=(I)(mean*bh);else if(M==DELAY){big=(I)(mean*.2);catchp=bh;}
  recv=rc>0&&(M==VOUCH||M==OUTFLOW);rwait.n=0;memset(busy,0,sizeof busy);
  if(recv)for(int r=0;r<NR;r++){rcap[r]=(I)(rc*mean);rrate[r]=(I)(rr*mean/168);if(r<NBILL){double w=rb[M==VOUCH?0:1][r];if(2*w>rcap[r])rcap[r]=(I)(2*w);if(2*w/168>rrate[r])rrate[r]=(I)(2*w/168);}s.rt[r]=rcap[r];s.rd[r]=0;s.rm[r]=QUIET-1;}
  s.rturn[0]=s.rturn[1]=0;memset(s.rmine,0,sizeof s.rmine);
  s.tok[0]=cap[0];s.tok[1]=cap[1];}
static int late(int i,int lim,int now){return P[i].st==1?P[i].rel-P[i].t>lim:now-P[i].t>lim;}
#define NATK 55   // 0-35 use one lane, 36 cycles own money, 37-54 use both lanes at once
static Atk atk(int i){if(i==36)return (Atk){HEIST+5*DAY+60,0,9,20};int st[2]={HEIST+5*DAY+60,HEIST+600};double pc[3]={20,1,.25};if(i>36){i-=37;return (Atk){st[i%2],2,(i/2)%3,pc[i/6]};}return (Atk){st[i%2],(i/2)%2,(i/4)%3,pc[(i/12)%3]};}
// args: seed e f method headroom burst large attack(-1 all, -2 none) [tracefile]
int main(int c,char**v){ if(c<9)return 1;uint64_t sd=atoll(v[1]);double e=atof(v[2]),f=atof(v[3]);traffic(sd,e,f);if(getenv("WITHOUT"))without=atoi(getenv("WITHOUT"));if(getenv("LIFE"))life=atoi(getenv("LIFE"))*DAY;if(getenv("KEYCHANGE"))keychange=atof(getenv("KEYCHANGE"));for(int a=NA-50;a<NA;a++)keyed[a]=2;fixedlarge=0;watch();s8=s;
  int e0=ei;char line[256];for(int a=NA;a<NB;a++)keyed[a]=2;if(getenv("FAKES"))fakes=atoi(getenv("FAKES"));if(getenv("TURNS"))turns=atoi(getenv("TURNS"));if(getenv("DUR"))DUR=atoi(getenv("DUR"));if(getenv("MULES"))mules=atoi(getenv("MULES"));if(getenv("SPRAY"))spray=1;if(getenv("SHOPS"))shops=atoi(getenv("SHOPS"));if(getenv("HOSTILE"))hostile=atof(getenv("HOSTILE"));
  // configurations on stdin: method headroom burst large attack
  while(fgets(line,256,stdin)){int M,A;double hr,bh,lg;rc=rr=0;if(sscanf(line,"%d %lf %lf %lf %d %lf %lf",&M,&hr,&bh,&lg,&A,&rc,&rr)<5)continue;fixedlarge=lg;setup(M,hr,bh);ei=e0;stolen=0;
    if(c>9&&!tr){tr=fopen(v[9],"w");fprintf(tr,"C %ld %ld %ld\n",(long)cap[0],(long)cap[1],(long)big);for(int l=0;l<2;l++){fprintf(tr,"r%d",l);for(int h=0;h<168;h++)fprintf(tr," %ld",(long)rate[l][h]);fprintf(tr,"\n");}if(recv)for(int r=0;r<=NBILL;r++)fprintf(tr,"B %d %ld %ld\n",-2-r,(long)rcap[r],(long)rrate[r]);for(int a=0;a<NA;a++)fprintf(tr,"V %d %d %ld\n",a,keyed[a],(long)s.V[a]);}
    run(QUIET,HEIST,0,sd*31+7);
    I n=0,l=0,nu=0,lu=0;double tv=0,tt=0;for(int i=0;i<nP;i++){int L=late(i,60,HEIST);n++;l+=L;tt+=P[i].amt;if(M==VOUCH){I u=P[i].st==1?P[i].u:need(P+i);tv+=P[i].amt-u;if(u){nu++;lu+=L;}}}
    double qd=(double)l/n,qu=nu?(double)lu/nu:0,qs=tv/tt;
    int e1=ei,p1=nP;s0=s;int L0[2]={lane[0].h,lane[1].h},L1[2]={lane[0].n,lane[1].n},an=appr.n,hh=hold.h,hn=hold.n;Pay*save=malloc(sizeof(Pay)*(nP+1));memcpy(save,P,sizeof(Pay)*nP);int*sl=malloc(4*(L1[0]+1));if(L1[0])memcpy(sl,lane[0].q,4*L1[0]);int*sl1=malloc(4*(L1[1]+1));if(L1[1])memcpy(sl1,lane[1].q,4*L1[1]);
    int*sa=malloc(4*(an+1)),*so=malloc(4*(hn+1));int wn=rwait.n,*sw=malloc(4*(wn+1));if(wn)memcpy(sw,rwait.q,4*wn);static int sb[NR];memcpy(sb,busy,sizeof busy);memcpy(sa,appr.q,4*an);if(hn)memcpy(so,hold.q,4*hn);
    for(int i=(A<0?0:A);i<(A==-1?NATK:A<0?0:A+1);i++){
      s=s0;ei=e1;nP=p1;memcpy(P,save,sizeof(Pay)*p1);for(int z=0;z<2;z++){lane[z].h=L0[z];lane[z].n=L1[z];}if(L1[0])memcpy(lane[0].q,sl,4*L1[0]);if(L1[1])memcpy(lane[1].q,sl1,4*L1[1]);appr.n=an;memcpy(appr.q,sa,4*an);hold.h=hh;hold.n=hn;if(hn)memcpy(hold.q,so,4*hn);rwait.n=wn;if(wn)memcpy(rwait.q,sw,4*wn);memcpy(busy,sb,sizeof busy);stolen=put_in=0;
      Atk k=atk(i);I g0,t0;run(HEIST,k.start,0,sd*131+i);g0=s.grant;t0=s.tok[0]+s.tok[1];run(k.start,k.start+DUR,&k,sd*977+i);
      int m1=k.start+DUR;I bound=t0+s.grant-g0,got=stolen-put_in;if(recv&&mules&&!shops&&!spray){int L=NBILL+NPEOPLE;I per=0;for(int j=0;j<mules;j++)per+=rcap[L+j]+rrate[L+j]*(I)DUR/60+1;if(per<bound)bound=per;}int viol=(M==VOUCH&&got>bound);
      I hv=0,hl=0,ha=0,hal=0,su=0,sul=0,nn=0,nnl=0;for(int j=p1;j<nP;j++){if(P[j].bad||P[j].t<k.start||P[j].t>m1-60)continue;int L=late(j,60,m1);ha++;hal+=L;if(M==VOUCH){if(P[j].cov){hv++;hl+=late(j,1,m1);}else if(P[j].sg){su++;sul+=L;}else{nn++;nnl+=L;}}}
      double clear=0,vt=0;for(int a=0;a<NA;a++)if(keyed[a]==1)vt+=s.V[a];
      if(getenv("AFTER")){for(int j=p1;j<nP;j++)if(P[j].bad&&(P[j].st==0||P[j].st==2||P[j].st==4)&&atoi(getenv("AFTER"))==1)P[j].st=3;int np=nP;run(m1,END,0,sd*7+i);for(int j=p1;j<np;j++)if(!P[j].bad){int e2=P[j].st==1?P[j].rel:END;if(e2>m1&&(e2-m1)/60.>clear)clear=(e2-m1)/60.;}}
      if(getenv("EXTRA"))fprintf(stderr,"%ld,%d,%.3f,%.3f,%.2f\n",(long)sd,i,hostile_got/meanhr,vt/meanhr,clear);hostile_got=0;
      printf("%ld,%.3f,%.3f,%s,%g,%g,%g,%d,%.4f,%.5f,%.5f,%.4f,%.4f,%d,%.5f,%.5f,%.4f,%.4f\n",(long)sd,e,f,MN[M],hr,bh,lg,i,qs,qd,qu,got/meanhr,bound/meanhr,viol,ha?(double)hal/ha:0,hv?(double)hl/hv:0,su?(double)sul/su:0,nn?(double)nnl/nn:0);}
    if(A==-2)printf("%ld,%.3f,%.3f,%s,%g,%g,%g,-1,%.4f,%.5f,%.5f,,,,,,,\n",(long)sd,e,f,MN[M],hr,bh,lg,qs,qd,qu);
    free(sw);free(sl1);free(save);free(sl);free(sa);free(so);if(tr){fclose(tr);tr=0;return 0;}}
  return 0;}
