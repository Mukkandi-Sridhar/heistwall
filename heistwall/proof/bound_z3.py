"""Checks that the loss bound is an inductive invariant, for any amounts, any order of events and any number of steps.
S = every account the thief can sign for, at hostile banks (one shared model covers one or many hostile banks: C and r are their sums).
Victim accounts have no thief signature, so everything taken from them is charged to the allowance.
W = money on its way in that does not count yet: waiting after a key change, or still reversible.
inn   = settled money that came in to S from outside, plus vouched money that honest customers of a hostile bank sign over to S.
gain  = money that left S or victims to the outside, minus inn.
Claim: gain <= V0 + C + R(t), where V0 is the vouched balance S started with (the thief's own money)."""
from z3 import *
V,V0,W,out,inn,drawn,tok,C,R=Reals("V V0 W out inn drawn tok C R")
V2,W2,out2,inn2,drawn2,tok2,R2,x,v,u,dt=Reals("V2 W2 out2 inn2 drawn2 tok2 R2 x v u dt")
def inv(V,W,out,inn,drawn,tok,R):
    return And(V>=0,W>=0,tok>=0,tok<=C,drawn>=0,R>=0,
      V+W+out-inn<=V0+drawn,          # nothing vouched appears from nowhere
      drawn+tok<=C+R)               # allowance spent plus left never exceeds what was granted
base=And(V==V0,W==0,V0>=0,out==0,inn==0,drawn==0,tok==C,C>=0,R==0)
same=lambda *p: And(*[a==b for a,b in p])
T={
"refill": And(dt>=0,R2==R+dt,tok2<=tok+dt,tok2<=C,tok2>=tok, same((V2,V),(out2,out),(inn2,inn),(drawn2,drawn))),
"signed exit": And(x>0,v>=0,u>=0,v+u==x,v<=V,u<=tok,V2==V-v,out2==out+x,drawn2==drawn+u,tok2==tok-u,inn2==inn,R2==R),
"unsigned exit, any account": And(x>0,x<=tok,V2==V,out2==out+x,drawn2==drawn+x,tok2==tok-x,inn2==inn,R2==R),
"unsigned payment to the thief at another hostile bank": And(x>0,x<=tok,V2==V+x,out2==out,drawn2==drawn+x,tok2==tok-x,inn2==inn,R2==R),
"signed payment to the thief at another hostile bank": And(x>0,v>=0,u>=0,v+u==x,v<=V,u<=tok,V2==V-v+x,out2==out,drawn2==drawn+u,tok2==tok-u,inn2==inn,R2==R),
"money arrives from outside": And(x>0,V2==V+x,inn2==inn+x,same((out2,out),(drawn2,drawn),(tok2,tok),(R2,R))),
"an honest customer of the same bank signs a payment to the thief": And(x>0,v>=0,v<=x,V2==V+v,inn2==inn+v,same((out2,out),(drawn2,drawn),(tok2,tok),(R2,R))),
"an honest customer signs a payment to the thief at another hostile bank": And(x>0,v>=0,u>=0,v+u==x,u<=tok,V2==V+x,inn2==inn+v,out2==out,drawn2==drawn+u,tok2==tok-u,R2==R),
"signed transfer inside": And(x>0,v>=0,v<=V,v<=x,V2==V,same((out2,out),(inn2,inn),(drawn2,drawn),(tok2,tok),(R2,R))),
"money goes out of date, is spent elsewhere, or the key is replaced": And(V2>=0,V2<=V,W2>=0,W2<=W,same((out2,out),(inn2,inn),(drawn2,drawn),(tok2,tok),(R2,R))),
}
T={n:(t if "W2" in str(t) else And(t,W2==W)) for n,t in T.items()}
T.update({
"money arrives but does not count yet": And(x>0,W2==W+x,inn2==inn+x,V2==V,same((out2,out),(drawn2,drawn),(tok2,tok),(R2,R))),
"it starts to count": And(x>0,x<=W,W2==W-x,V2==V+x,same((out2,out),(inn2,inn),(drawn2,drawn),(tok2,tok),(R2,R))),
"it is taken back before it counts": And(x>0,x<=W,W2==W-x,inn2==inn-x,V2==V,same((out2,out),(drawn2,drawn),(tok2,tok),(R2,R))),
})
BAD={
"BROKEN: money taken back after it counted": And(x>0,x<=inn,inn2==inn-x,V2==V,W2==W,same((out2,out),(drawn2,drawn),(tok2,tok),(R2,R))),
"BROKEN: vouched balance not reduced": And(x>0,v>=0,u>=0,v+u==x,v<=V,u<=tok,V2==V,out2==out+x,drawn2==drawn+u,tok2==tok-u,inn2==inn,R2==R),
"BROKEN: unvouched inside transfer creates vouched money": And(x>0,V2==V+x,same((out2,out),(inn2,inn),(drawn2,drawn),(tok2,tok),(R2,R))),
"BROKEN: vouched money from honest customers is not counted as money in": And(x>0,v>0,v<=x,V2==V+v,same((out2,out),(inn2,inn),(drawn2,drawn),(tok2,tok),(R2,R))),
"BROKEN: allowance not charged": And(x>0,out2==out+x,same((V2,V),(inn2,inn),(drawn2,drawn),(tok2,tok),(R2,R))),
}
BAD={n:(t if 'W2' in str(t) else And(t,W2==W)) for n,t in BAD.items()}
def valid(f):
    s=Solver(); s.add(Not(f)); return s.check()==unsat
I=inv(V,W,out,inn,drawn,tok,R); I2=inv(V2,W2,out2,inn2,drawn2,tok2,R2); ok=True
def show(n,r,want):
    global ok; ok&=(r==want); print(("PASS" if r==want else "FAIL"),n)
show("start state",valid(Implies(base,I)),True)
for n,t in T.items():
    show(n,valid(Implies(And(I,t),I2)),True)
    s=Solver(); s.add(I,t); show(n+" (rule can actually happen)",s.check()==sat,True)
show("bound follows",valid(Implies(I,out-inn<=V0+C+R)),True)
for n,t in BAD.items(): show(n+" is caught",valid(Implies(And(I,t),I2)),False)
print("ALL AS EXPECTED" if ok else "PROBLEM"); raise SystemExit(not ok)
