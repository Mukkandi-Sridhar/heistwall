"""The second bound. One hostile bank; the thief gains only what reaches receivers they control (money sent to innocent people is covered by the first bound).
For one receiver M:  G = unvouched money M got,  H = what payments on their way to M hold,  L = what is left of M's limit,  Q = its refill so far.
Claim 1: G <= c + Q, for any amounts and any order of events.  Claim 2: with several receivers, the thief's gain is at most
V0 + min(shared allowance and its refill, sum over the thief's receivers of c + Q). Claim 2 uses the first bound (bound_z3.py) for the vouched part."""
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
# claim 2: gain = vouched part + unvouched part to the thief's receivers. drawn counts unvouched money to everybody. Sums over receivers are added one at a time, so one step shows any number.
gain,V0,vp,up,drawn,C,R,B,b,g=Reals("gain V0 vp up drawn C R B b g")
show("adding one more receiver",valid(Implies(And(up<=B,g<=b),up+g<=B+b)),True)
show("claim 2 follows",valid(Implies(And(gain==vp+up,vp<=V0,up<=drawn,drawn<=C+R,up<=B),gain<=V0+If(C+R<B,C+R,B))),True)
show("two hostile banks: the receivers' bound alone is NOT claimed",valid(Implies(And(gain==vp+up,vp<=V0+drawn,drawn<=C+R,up<=B),gain<=V0+B)),False)
print("ALL AS EXPECTED" if ok else "PROBLEM"); raise SystemExit(not ok)
