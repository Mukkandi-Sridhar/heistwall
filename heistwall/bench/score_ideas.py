"""Scores 1-5 are our judgement: new, practical, hard, testable tonight, simple core others can extend.
An idea whose written attack is fatal is out whatever it scores."""
import json, numpy as np
I={ # name: scores, fatal?
"1 Vouched-free, unvouched-metered exits":([4,4,4,5,5],0),
"2 Exit only what was seen arriving":([2,2,3,5,4],1),
"3 Every payment needs a customer key":([1,2,2,4,3],0),
"4 Two-party stamp on every source of money":([3,2,4,4,4],0),
"5 Age money before it may leave":([3,3,3,5,3],1),
"6 Random call-back to the payer, chosen by the rail":([3,3,3,4,3],0),
"7 Receiving banks share a live 'who sent me this' tally":([3,3,3,4,3],0),
"8 Second core ledger, independently built, votes":([2,1,4,3,3],0),
"9 Decoy accounts that no honest payment touches":([2,4,2,3,2],1),
"10 Provider needs k of n banks to sign for each other":([2,2,3,4,3],0),
"11 Smallest-cut isolation instead of cutting a whole bank":([3,3,4,4,4],0),
"12 Agent must show which user request caused each action":([2,3,3,2,4],0),
"13 Per-record access must match a customer event (partner APIs)":([3,4,3,4,4],0),
"14 Language model reads payments and flags odd ones":([1,3,1,2,1],1),
"15 One-hour delay plus alert to the payer":([1,5,1,4,1],0)}
X=np.array([v[0] for v in I.values()],float);F=np.array([v[1] for v in I.values()])
r=np.random.default_rng(4);n=200000;W=r.dirichlet(np.ones(5),n);S=np.empty(n,int)
for a in range(0,n,2000):
    s=np.clip(X+r.integers(-1,2,X.shape),1,5); q=W[a:a+2000]@s.T; q[:,F==1]=-9; S[a:a+2000]=q.argmax(1)
o={k:{"scores":v[0],"mean":float(np.mean(v[0])),"out":bool(v[1]),"first_when_shaken":round(float((S==i).mean()),3)} for i,(k,v) in enumerate(I.items())}
json.dump(o,open("results/idea_scores.json","w"),indent=1)
for k,v in sorted(o.items(),key=lambda t:-t[1]["first_when_shaken"]): print(k,v["mean"],"OUT" if v["out"] else "",v["first_when_shaken"])
