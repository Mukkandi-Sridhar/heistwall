"""The second bound. One hostile bank; the thief gains only what reaches receivers they control (money sent to innocent people is covered by the first bound).
For one receiver M:  G = unvouched money M got,  H = what payments on their way to M hold,  L = what is left of M's limit,  Q = its refill so far.
Claim 1: G <= c + Q, for any amounts and any order of events.  Claim 2: with several receivers, the thief's gain is at most
V0 + min(shared allowance and its refill, sum over the thief's receivers of c + Q). The step in between, also proved here: with one hostile bank,
vouched money that left S, minus money that came in, never passes V0. With several hostile banks this fails, because an unvouched payment to a guarded bank becomes vouched there."""
from z3 import *
G,H,L,Q,c,G2,H2,L2,Q2,c2,x,u,dt=Reals("G H L Q c G2 H2 L2 Q2 c2 x u dt")
inv=lambda G,H,L,Q,c: And(G>=0,H>=0,L>=0,L<=c,Q>=0,G+H+L<=c+Q)
same=lambda *p: And(*[a==b for a,b in p]); keep=c2==c
T={
"time passes":And(dt>=0,Q2==Q+dt,L2>=L,L2<=L+dt,L2<=c,G2==G,H2==H,keep),
"a payment takes its share and joins a lane":And(x>0,x<=L,L2==L-x,H2==H+x,G2==G,Q2==Q,keep),
"it leaves, using some and giving back the rest":And(x>0,x<=H,u>=0,u<=x,H2==H-x,G2==G+u,L2<=L+x-u,L2>=L,L2<=c,Q2==Q,keep),
"it expires or asks again":And(x>0,x<=H,H2==H-x,G2==G,L2<=L+x,L2>=L,L2<=c,Q2==Q,keep),
"the approver lowers the limit":And(c2>=0,c2<=c,L2==If(L+c2-c>0,L+c2-c,0),G2==G,H2==H,Q2==Q+(c-c2)),    # the bound keeps counting the old size
"the approver raises the limit":And(c2>=c,L2==L+c2-c,G2==G,H2==H,Q2==Q),
}
BAD={
"BROKEN: payments do not hold their share while they wait":And(x>0,x<=L,L2==L,H2==H+x,G2==G,Q2==Q,keep),
"BROKEN: a payment leaves with more than it held":And(x>0,x<=H,u>x,H2==H-x,G2==G+u,L2==L,Q2==Q,keep),
"BROKEN: used money is given back":And(x>0,x<=H,u>0,u<=x,H2==H-x,G2==G+u,L2==If(L+x<=c,L+x,c),Q2==Q,keep),
"BROKEN: a new limit starts full":And(c2==c,L2==c,G2==G,H2==H,Q2==Q),
}
def valid(f):
    s=Solver(); s.add(Not(f)); return s.check()==unsat
ok=True
def show(n,r,want):
    global ok; ok&=r==want; print("PASS" if r==want else "FAIL",n)
I,I2=inv(G,H,L,Q,c),inv(G2,H2,L2,Q2,c2)
show("start state",valid(Implies(And(G==0,H==0,Q==0,c>=0,L==c),I)),True)
for n,t in T.items():
    show(n,valid(Implies(And(I,t),I2)),True); s=Solver(); s.add(I,t); show(n+" (can happen)",s.check()==sat,True)
show("claim 1 follows",valid(Implies(I,G<=c+Q)),True)
for n,t in BAD.items(): show(n+" is caught",valid(Implies(And(I,t),I2)),False)
# the vouched part. V vouched balance of S, W on its way, O vouched money that left S to outside, N money that came in (as inn in bound_z3.py), S0 the start. Unvouched payments touch none of these.
V,W,O,N,S0,V2,W2,O2,N2,y,v=Reals("V W O N S0 V2 W2 O2 N2 y v"); J=lambda V,W,O,N: And(V>=0,W>=0,V+W+O-N<=S0); J1,J2=J(V,W,O,N),J(V2,W2,O2,N2)
P={
"signed exit":And(y>=0,y<=V,V2==V-y,O2==O+y,W2==W,N2==N),
"unvouched exit":And(V2==V,W2==W,O2==O,N2==N),
"money arrives":And(y>0,V2==V+y,N2==N+y,W2==W,O2==O),
"money arrives but does not count yet":And(y>0,W2==W+y,N2==N+y,V2==V,O2==O),
"it starts to count":And(y>0,y<=W,W2==W-y,V2==V+y,O2==O,N2==N),
"it is taken back before it counts":And(y>0,y<=W,W2==W-y,N2==N-y,V2==V,O2==O),
"an honest customer signs a payment to the thief":And(y>=0,V2==V+y,N2==N+y,W2==W,O2==O),
"money goes out of date or the key is replaced":And(V2>=0,V2<=V,W2>=0,W2<=W,O2==O,N2==N),
}
show("vouched part: start state",valid(Implies(And(V==S0,S0>=0,W==0,O==0,N==0),J1)),True)
for n,t in P.items(): show("vouched part: "+n,valid(Implies(And(J1,t),J2)),True)
show("vouched part follows",valid(Implies(J1,O-N<=S0)),True)
show("several hostile banks: an unvouched payment to the thief at another guarded bank breaks this",valid(Implies(And(J1,y>0,V2==V+y,W2==W,O2==O,N2==N),J2)),False)
# A variant that is NOT in the library: money keeps only its vouched part when it reaches another guarded bank. K = all unvouched money that hostile banks let go, D = their allowance used.
K,D,K2,D2,w=Reals("K D K2 D2 w"); X1,X2=And(J1,K>=0,K<=D),And(J2,K2>=0,K2<=D2)
Y={"signed payment to the thief at another hostile bank":And(v>=0,v<=V,w>=0,V2==V-v+v,W2==W,O2==O,N2==N,K2==K,D2==D+w),
"unvouched payment to the thief at another hostile bank":And(w>0,V2==V,W2==W,O2==O,N2==N,K2==K,D2==D+w),
"signed exit to an honest bank":And(v>=0,v<=V,w>=0,V2==V-v,O2==O+v,W2==W,N2==N,K2==K+w,D2==D+w),
"unvouched exit to an honest bank":And(w>0,V2==V,O2==O,W2==W,N2==N,K2==K+w,D2==D+w)}
for n,t in Y.items(): show("variant, several hostile banks: "+n,valid(Implies(And(X1,t),X2)),True)
# claim 2: gain = vouched part + unvouched part to the thief's receivers. drawn counts unvouched money to everybody. Sums over receivers are added one at a time, so one step shows any number.
gain,V0,vp,up,drawn,C,R,B,b,g=Reals("gain V0 vp up drawn C R B b g")
show("adding one more receiver",valid(Implies(And(up<=B,g<=b),up+g<=B+b)),True)
show("claim 2 follows",valid(Implies(And(J1,S0==V0,vp<=O-N,gain==vp+up,up<=drawn,drawn<=C+R,up<=B),gain<=V0+If(C+R<B,C+R,B))),True)
show("two hostile banks: the receivers' bound alone is NOT claimed",valid(Implies(And(gain==vp+up,vp<=V0+drawn,drawn<=C+R,up<=B),gain<=V0+B)),False)
print("ALL AS EXPECTED" if ok else "PROBLEM"); raise SystemExit(not ok)
