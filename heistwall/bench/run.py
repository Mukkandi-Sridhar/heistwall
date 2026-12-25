"""The whole benchmark in one command:   python bench/run.py          (about 20-40 minutes on two cores)
                                        python bench/run.py --smoke  (about a minute, tuning seeds only, never quote its numbers)

1. find customer settings that give each wanted vouched share   2. tune every method on tuning seeds to the same service level
3. run every thief against every method on fresh seeds          4. score the tests fixed in research/05-design.md
"""
import argparse, csv, itertools, json, os, pathlib, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
import numpy as np
ROOT=pathlib.Path(__file__).resolve().parent.parent; OUT=ROOT/"results"
COL="seed e f method headroom burst large attack share quiet_late quiet_late_unvouched loss bound violation attack_late vouched_late signed_unfunded_late unsigned_late".split()
ID={"no_control":0,"heistwall":1,"outflow_limit":2,"netflow_limit":3,"payment_cap":4,"account_limit":5,"one_hour_delay":6}
TUNE=range(1001,1006); TEST=range(2001,2031); FEW=[0,1,3,5,9,13,25,33,36,37,38,40,42,43]
GRID={"heistwall":list(itertools.product((1,1.05,1.1,1.25,1.5,2),(.5,1,2,4,8),(8,12,20,30))),
 "outflow_limit":list(itertools.product((1,1.05,1.1,1.25,1.5,2),(.5,1,1.5,2,4,8),(8,10,12,20,30))),
 "netflow_limit":list(itertools.product((0,.05,.1,.2,.4,.6,.7,.8,1),(1,2,4,24,72,168),(8,12,20,30))),
 "payment_cap":[(1,b,15) for b in (3,4,5,6,8,10,12,15,20,30)],
 "account_limit":list(itertools.product((1,1.5,2,3,5),(1,2,3,4,6,10),(15,))),
 "one_hour_delay":[(1,.5,15)],"no_control":[(1,1,15)]}
def sim(binary,seed,e,f,cfgs):
    text="".join(f"{ID[m]} {h} {b} {l} {a}\n" for m,h,b,l,a in cfgs)
    r=subprocess.run([binary,str(seed),str(e),str(f)]+["0"]*5,input=text,text=True,capture_output=True,check=True,env={**os.environ,"TURNS":"0"})   # the first design: first come, first served, no fake accounts
    return [dict(zip(COL,x.split(","))) for x in r.stdout.splitlines()]
def many(jobs):
    with ThreadPoolExecutor(2) as p: return [r for rs in p.map(lambda j:sim(*j),jobs) for r in rs]
def fl(x): return float(x) if x!="" else np.nan
def ci(x,n=10000,seed=0):
    x=np.asarray(x,float); r=np.random.default_rng(seed); m=x[r.integers(0,len(x),(n,len(x)))].mean(1); return float(x.mean()),*map(float,np.percentile(m,[2.5,97.5]))
def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--smoke",action="store_true"); a=ap.parse_args(); t0=time.time()
    b=tempfile.mktemp(); subprocess.run(["gcc","-O3","-march=native","-o",b,str(ROOT/"bench/sim/sim.c"),"-lm"],check=True)
    shares=[.5] if a.smoke else [0,.1,.25,.5,.75,.9,.97]; tune=list(TUNE)[:2] if a.smoke else list(TUNE); test=[1006,1007] if a.smoke else list(TEST)
    pts={}
    for q in shares:      # customers with keys and customers with visible income are set equal; bisect to the wanted share
        lo,hi=0.,1.
        for _ in range(0 if q==0 else 9):
            mid=(lo+hi)/2; s=np.mean([fl(r["share"]) for r in many([(b,s,mid,mid,[("no_control",1,1,15,-2)]) if 0 else (b,s,mid,mid,[("heistwall",3,8,15,-2)]) for s in tune[:2]])]); lo,hi=(mid,hi) if s<q else (lo,mid)
        pts[q]=round((lo+hi)/2,3) if q else 0.
    print("settings",pts,round(time.time()-t0),"s",flush=True)
    chosen={}
    for q,e in pts.items():
        chosen[q]={}
        for m,g in GRID.items():
            if m not in("heistwall","netflow_limit") and q!=shares[0]: chosen[q][m]=chosen[shares[0]][m]; continue
            if a.smoke: g=g[::3]
            R=many([(b,s,e,e,[(m,*x,-2) for x in g]) for s in tune]); key="quiet_late_unvouched" if m=="heistwall" else "quiet_late"; L={}
            for r in R: L.setdefault((fl(r["headroom"]),fl(r["burst"]),fl(r["large"])),[]).append(fl(r[key]))
            ok=[x for x in g if max(L[tuple(map(float,x))])<=.01]
            if not ok: chosen[q][m]=None; continue
            if len(ok)==1: chosen[q][m]=ok[0]; continue
            R=many([(b,s,e,e,[(m,*x,k) for x in ok for k in FEW]) for s in tune]); W={}
            for r in R: W.setdefault((fl(r["headroom"]),fl(r["burst"]),fl(r["large"])),{}).setdefault(r["attack"],[]).append(fl(r["loss"]))
            chosen[q][m]=min(ok,key=lambda x:max(np.mean(v) for v in W[tuple(map(float,x))].values()))
        print("tuned",q,chosen[q],round(time.time()-t0),"s",flush=True)
    rows=[]
    for q,e in pts.items():
        same=q!=shares[0]   # the other five methods never look at keys or arrivals, so their results do not change with the share
        R=many([(b,s,e,e,[(m,*c,-1) for m,c in chosen[q].items() if c and not(same and m not in("heistwall","netflow_limit"))]) for s in test])
        if same: R+=[dict(r) for r in first]
        else: first=[dict(r) for r in R if r["method"] not in("heistwall","netflow_limit")]
        for r in R: r["target"]=q
        rows+=R; print("tested",q,round(time.time()-t0),"s",flush=True)
    tag="smoke" if a.smoke else "main"
    with open(OUT/f"bench_{tag}.csv","w",newline="") as fh: w=csv.DictWriter(fh,["target"]+COL); w.writeheader(); w.writerows(rows)
    S={"settings":pts,"chosen":{str(q):v for q,v in chosen.items()},"points":{}}
    for q in pts:
        D={m:{} for m in GRID}
        for r in rows:
            if r["target"]==q: D[r["method"]].setdefault(int(r["attack"]),[]).append(r)
        P={}
        for m,A in D.items():
            if not A: P[m]=None; continue
            worst=max(A,key=lambda k:np.mean([fl(r["loss"]) for r in A[k]])); x=sorted(A[worst],key=lambda r:int(r["seed"])); any_=next(iter(A.values()))
            P[m]={"worst_attack":worst,"loss":ci([fl(r["loss"]) for r in x]),"_l":[fl(r["loss"]) for r in x],"quiet_late":ci([fl(r["quiet_late"]) for r in any_])}
        v=P["heistwall"]; allv=[r for A in D["heistwall"].values() for r in A]
        if v:
            v["share"]=ci([fl(r["share"]) for r in next(iter(D["heistwall"].values()))]); v["violations"]=sum(int(r["violation"]) for r in allv); v["runs"]=len(allv)
            v["quiet_late_unvouched"]=ci([fl(r["quiet_late_unvouched"]) for r in next(iter(D["heistwall"].values()))])
            fast=[r for r in allv if int(r["attack"])<12 or 36<=int(r["attack"])<43]; uns=[r for r in fast if (int(r["attack"])//2)%2==1 and int(r["attack"])<12]
            v["worst_vouched_late"]=max(fl(r["vouched_late"]) for r in fast)
            v["signed_unfunded_late_unsigned_flood"]=float(np.mean([fl(r["signed_unfunded_late"]) for r in uns])); v["signed_unfunded_late_both_lanes_flood"]=float(np.mean([fl(r["signed_unfunded_late"]) for r in fast if int(r["attack"])>36])); v["unsigned_late_flood"]=float(np.mean([fl(r["unsigned_late"]) for r in uns]))
            riv={m:p for m,p in P.items() if p and m not in("heistwall","no_control")}; best=min(riv,key=lambda m:riv[m]["loss"][0]); r=np.random.default_rng(1)
            x,y=np.array(riv[best]["_l"]),np.array(v["_l"]); i=r.integers(0,len(x),(10000,len(x))); z=x[i].mean(1)/y[i].mean(1)
            P["advantage"]={"best_rival":best,"ratio":float(x.mean()/y.mean()),"low":float(np.percentile(z,2.5)),"high":float(np.percentile(z,97.5))}
        for p in P.values():
            if p: p.pop("_l",None)
        S["points"][str(q)]=P
    json.dump(S,open(OUT/f"bench_{tag}.json","w"),indent=1); print("done in",round(time.time()-t0),"s")
    for q,P in S["points"].items(): print(q,{m:round(p["loss"][0],2) for m,p in P.items() if p and "loss" in p},P.get("advantage"))
if __name__=="__main__": main()
