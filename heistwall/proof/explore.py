"""Exhaustive search of a tiny world with the real per-account rules. Two hostile banks, one honest bank.
Accounts: m1 (mule, bank 1), h1 (honest victim, bank 1), m2 (mule, bank 2), o (outside, honest bank; the thief owns this one).
The thief picks every action. It can sign for m1, m2, o, never for h1. It can also send unsigned from any hostile-bank account."""
import sys
from collections import deque
BANK={"m1":1,"h1":1,"m2":2,"o":0}; A=list(BANK); KEYS={"m1","m2","o"}; C=1; MAXT=1; V0={"m1":1,"h1":2,"m2":0,"o":1}
def run(bug=None,depth=7):
    s0=(tuple(V0[a] for a in A),(C,C),0,V0['o'],(0,0),0)  # vouched, tokens, clock, cash thief really holds at o, drawn, net money moved hostile->honest
    seen={s0};q=deque([(s0,0)]);worst=0
    while q:
        (V,tok,t,oc,dr,net),d=q.popleft()
        bound=V0["m1"]+V0["m2"]+2*C+t*2; worst=max(worst,net)
        if net>bound: return ("VIOLATION",net,bound,d,len(seen))
        if d==depth: continue
        nx=[]
        if t<MAXT: nx.append((V,tuple(min(C,k+1) for k in tok),t+1,oc,dr,net))
        for i,a in enumerate(A):
            for j,b in enumerate(A):
                if a==b: continue
                for x in (1,2):
                    for signed in (True,False):
                        if signed and a not in KEYS: continue
                        if a=="o":
                            if not signed or oc<x: continue
                            W=list(V); W[j]+=x; nx.append((tuple(W),tok,t,oc-x,dr,net-x)); continue
                        v=min(x,V[i]) if (signed or bug=="unsigned_counts") else 0; u=x-v; W=list(V); k=BANK[a]-1
                        if BANK[a]==BANK[b]:
                            if bug!="no_debit": W[i]-=v
                            W[j]+= x if bug=="inside_mints" else v
                            nx.append((tuple(W),tok,t,oc,dr,net)); continue
                        if u>tok[k]: continue
                        if bug!="no_debit": W[i]-=v
                        T=list(tok);T[k]-=u;D=list(dr);D[k]+=u
                        if b=="o": nx.append((tuple(W),tuple(T),t,oc+x,tuple(D),net+x))
                        else: W[j]+=x; nx.append((tuple(W),tuple(T),t,oc,tuple(D),net))
        for s in nx:
            if max(s[0])<=12 and s not in seen: seen.add(s);q.append((s,d+1))
    return ("no violation",worst,bound,depth,len(seen))
ok=True
r=run(); print("correct rules:",r); ok&=r[0]=="no violation"
for b in ("no_debit","inside_mints","unsigned_counts"):
    r=run(b); print("broken:",b,r); ok&=r[0]=="VIOLATION"
C,MAXT=2,2; V0={"m1":2,"h1":3,"m2":1,"o":2}
a=run(depth=9); b=run(depth=40); print("bigger world:",a,"| searched to the end:",b, "complete" if b[4]==run(depth=41)[4] else "NOT complete"); ok&=b[0]=="no violation"
sys.exit(not ok)
