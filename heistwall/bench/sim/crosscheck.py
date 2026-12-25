"""Replays the fast simulator's traffic through the real Python library and compares every release: minute, vouched part, unvouched part.
Signature checking is stubbed here (it is tested elsewhere) so that hundreds of thousands of payments can be replayed."""
import os, subprocess, sys, tempfile
sys.path[:0]=["src","tests"]
import heistwall.gate as G
from heistwall import Allowance, Gate, KeyChange, Order, receiver_message, sign
from helpers import APPROVER, pub
real=G.verify
G.verify=lambda k,s,m: s==b"ok" or (s not in (None,b"ok") and real(k,s,m))
SIM=sys.argv[1]; total=0
for sd,e,f,cfg in ((11,.7,.7,"1 1.5 4 15 0"),(12,.95,.95,"1 1.1 2 15 13"),(16,.6,.6,"1 1.1 2 5 10"),(13,.3,.6,"1 1.2 1 8 36"),(14,0,0,"1 2 6 15 2"),(15,.8,.5,"1 1.1 1 15 13"),(17,.7,.7,"1 1 2 12 40"),
                    (21,.7,.7,"1 1 2 12 17 8 4"),(22,.95,.95,"1 1.1 1 12 40 6 2"),(23,.4,.4,"1 1.25 2 20 3 12 8"),(24,.7,.7,"1 1 1 12 42 3 1")):   # the last four use receiver limits:
    tf=tempfile.mktemp(); subprocess.run([SIM,str(sd),str(e),str(f),"0","0","0","0","0",tf],input=cfg+"\n",text=True,check=True,stdout=subprocess.DEVNULL,env={**os.environ,"MULES":"127" if sd!=23 else "0","FAKES":"0" if sd<21 else "300"})
    V={};refill={};limits={};g=None;orders={};want={};now=0;released=0;M=60000;far=10**12
    for line in open(tf):
        x=line.split();k=x[0]
        if k=="C": cap=(int(x[1]),int(x[2]));large=int(x[3]);continue
        if k in("r0","r1"): refill[k]=[int(z) for z in x[1:]];continue
        if k=="V": V[("H","a"+x[1])]=(int(x[2]),int(x[3]));continue
        if k=="B": limits[int(x[1])]=(int(x[2]),int(x[3]));continue
        if g is None:
            start=(8*10080-1)*M
            g=Gate({"H":Allowance(cap,(refill["r0"],refill["r1"]),now=start)},{"H":large},pub(APPROVER),now=start,longest_validity=far*2,key_wait=0,vouched_life=None,open_unsigned=far,open_per_account=far,open_signed=far,receiver_limit={"H":limits[-2-300]} if limits else None)
            for r,l in limits.items():                                   # billers, approved before the start
                if r>-2-300: g.set_receiver("H","OUT",f"r{r}",*l,sign(APPROVER,receiver_message("H","OUT",f"r{r}",*l,0)))
            for a,(key,v) in V.items(): g.vouched[a]=v
        m=int(x[1]); 
        while now<m: now=max(now+1,8*10080); g.tick(now*M)
        if k=="F": g.arrive("H","a"+x[2],int(x[3]),f"f{total}{len(want)}{line}",now=m*M)
        elif k=="P": o=Order("H","a"+x[3],"OUT","z" if len(x)<7 else "new"+x[2] if x[6]=="-1" else "r"+x[6],int(x[4]),x[2],far); orders[x[2]]=(o,g.submit(o,b"ok" if x[5]=="1" else None))
        elif k=="I": g.submit(Order("H","a"+x[2],"H","a"+x[3],int(x[4]),f"i{len(g.log)}",far),b"ok" if x[5]=="1" else None)
        elif k=="A": o=orders[x[2]][0]; assert g.approve(o.digest(),sign(APPROVER,o.approval_message()))
        elif k=="N": o=orders[x[2]][0]; assert g.refuse(o.digest(),sign(APPROVER,o.refusal_message()))
        elif k=="R": want[x[2]]=(m,int(x[3]),int(x[4]))
    got={p:(d.decided//M,d.vouched,d.unvouched) for p,(o,d) in orders.items() if d.status.value=="released"}
    bad=[p for p in set(got)|set(want) if got.get(p)!=want.get(p)]
    total+=len(want); print(f"seed {sd}: {len(orders)} payments, {len(want)} releases, {len(bad)} differences"); os.remove(tf)
    if bad: 
        for p in sorted(bad,key=int)[:3]: print(p,"python",got.get(p),"fast",want.get(p))
        sys.exit(1)
print("identical on",total,"releases")
