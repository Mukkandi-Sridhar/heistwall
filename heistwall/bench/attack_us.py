"""Attacks on HeistWall itself, simulator part. Settings are the tuned ones from results/bench_main.json, seeds 3001-3030 were used nowhere else."""
import json,os,pathlib,subprocess,sys,tempfile
from concurrent.futures import ThreadPoolExecutor
import numpy as np
sys.path.insert(0,str(pathlib.Path(__file__).parent)); from run import ci,COL,fl,ID
R=pathlib.Path(__file__).resolve().parent.parent; S=json.load(open(R/"results/bench_main.json")); SEEDS=range(3001,3031)
b=tempfile.mktemp(); subprocess.run(["gcc","-O3","-march=native","-w","-o",b,str(R/"bench/sim/sim.c"),"-lm"],check=True)
def go(q,m,attack,env={"TURNS":0},e=None,f=None,scale=1):
    x=S["settings"][q]; h,bh,l=S["chosen"][q][m]; en={**os.environ,"EXTRA":"1","TURNS":"0",**{k:str(v) for k,v in env.items()}}
    def one(s):
        r=subprocess.run([b,str(s),str(x if e is None else e),str(x if f is None else f)]+["0"]*5,input=f"{ID[m]} {h*scale} {bh} {l} {attack}\n",text=True,capture_output=True,env=en,check=True)
        d=dict(zip(COL,r.stdout.strip().split(","))); d.update(zip(["_s","_a","hostile","vtotal","clear"],r.stderr.strip().split(","))); return d
    with ThreadPoolExecutor(2) as p: return list(p.map(one,SEEDS))
def c(rows,k): return [round(z,3) for z in ci([fl(r[k]) for r in rows])]
out={}
def say(name,key,val): out.setdefault(name,{})[key]=val; print(name,key,val,flush=True)
for h in (0,.01,.1,1): 
    r=go("0.5","heistwall",40,{"HOSTILE":h},e=.5,f=.712); say("hostile_enrolment",f"{h}",{"loss":c(r,"loss"),"bound":c(r,"bound"),"from_enrolment":c(r,"hostile"),"worst_seed":max(fl(x["loss"]) for x in r)})
for d in (1,2,4,7,13):
    for q in ("0.5","0.9"):
        for m in ("heistwall","outflow_limit"): r=go(q,m,41,{"DUR":d*1440}); say("longer_theft",f"{q} {m} {d}d",{"loss":c(r,"loss"),"violations":sum(int(x["violation"] or 0) for x in r)})
for q in ("0.5","0.9"):
    for m in ("heistwall","outflow_limit"):
        for a in (1,2): r=go(q,m,40,{"AFTER":a}); say("after_the_theft",f"{q} {m} {'stolen payments cancelled' if a==1 else 'left in the queue'}",{"hours_until_last_honest_payment_leaves":c(r,"clear"),"all_honest_late":c(r,"attack_late"),"signed_unfunded_late":c(r,"signed_unfunded_late")if m=="heistwall" else None})
for w in (0,4,14,52): r=go("0.5","heistwall",40,scale=1.05**w); say("trained_refill",f"{w} weeks",c(r,"loss"))
r=go("0.9","heistwall",40); say("vouched_money_held",'0.9',c(r,"vtotal"))
import itertools
for q in ("0.5","0.9"):
    for t,n in ((0,0),(1,0),(1,500),(1,5000),(1,20000)):
        rs={a:go(q,"heistwall",a,{"TURNS":t,"FAKES":n}) for a in (37,38,40,42,43,7,8)}; w=max(rs,key=lambda a:c(rs[a],"loss")[0])
        say("taking_turns",f"{q} {'turns' if t else 'first come first served'}, {'no fake accounts' if not n else 'a new fake account for every payment' if n==20000 else str(n)+' fake accounts'}",
            {"worst_attack":w,"loss":c(rs[w],"loss"),"signed_unfunded_late_flood":c(rs[38],"signed_unfunded_late"),"violations":sum(int(x["violation"]) for r in rs.values() for x in r)})
json.dump(out,open(R/"results/attack_us_sim.json","w"),indent=1)
