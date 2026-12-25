"""Second round, after the repairs: python bench/run2.py. Reads the rivals' numbers from results/bench_main.csv.gz (same test seeds, 2001-2030).
The thief may now open as many fake accounts as they like. Parts: main table, stricter tuning, 1.5 crossing, combined rival, parts removed, cost of repairs, size."""
import collections,csv,gzip,itertools,json,os,pathlib,subprocess,sys,tempfile,time
from concurrent.futures import ThreadPoolExecutor
import numpy as np
sys.path.insert(0,str(pathlib.Path(__file__).parent)); from run import ci,COL,fl,ID,ROOT,TUNE,TEST,GRID,FEW
ID["outflow_and_account"]=7; T0=time.time(); OUT=ROOT/"results/bench_repaired.json"; res=json.load(open(OUT)) if OUT.exists() and "main" not in sys.argv else {}
def build(n=10000,extra=()):
    b=tempfile.mktemp(); subprocess.run(["gcc","-O3","-march=native","-w",f"-DCUSTOMERS={n}",*extra,"-o",b,str(ROOT/"bench/sim/sim.c"),"-lm"],check=True); return b
B=build()
def go(seeds,x,cfgs,b=None,**env):
    e={**os.environ,"FAKES":"20000",**{k:str(v) for k,v in env.items()}}
    def one(s):
        r=subprocess.run([b or B,str(s),str(x),str(x)]+["0"]*5,input="".join(f"{ID[m]} {h} {bh} {l} {a}\n" for m,h,bh,l,a in cfgs),text=True,capture_output=True,env=e,check=True)
        return [dict(zip(COL,q.split(","))) for q in r.stdout.splitlines()]
    with ThreadPoolExecutor(2) as p: return [r for rs in p.map(one,seeds) for r in rs]
def worst(R):
    D=collections.defaultdict(list)
    for r in R: D[int(r["attack"])].append(r)
    k=max(D,key=lambda a:np.mean([fl(r["loss"]) for r in D[a]])); one=next(iter(D.values()))
    return {"worst_attack":k,"loss":ci([fl(r["loss"]) for r in D[k]]),"_l":[fl(r["loss"]) for r in sorted(D[k],key=lambda r:int(r["seed"]))],"share":float(np.mean([fl(r["share"]) for r in one])),
      "quiet_late":ci([fl(r["quiet_late"]) for r in one]),"quiet_late_unvouched":ci([fl(r["quiet_late_unvouched"]) for r in one]),"violations":sum(int(r["violation"]) for r in R),"runs":len(R),"worst_vouched_late":max(fl(r["vouched_late"] or 0) for r in R)}
def ratio(a,b):
    x,y=np.array(a),np.array(b); i=np.random.default_rng(1).integers(0,len(x),(10000,len(x))); z=x[i].mean(1)/y[i].mean(1); return [float(x.mean()/y.mean()),float(np.percentile(z,2.5)),float(np.percentile(z,97.5))]
def tune(m,x,target,grid,try_=FEW,**env):
    k="quiet_late_unvouched" if m=="heistwall" else "quiet_late"; L=collections.defaultdict(list); key=lambda r:(fl(r["headroom"]),fl(r["burst"]),fl(r["large"]))
    for r in go(TUNE,x,[(m,*g,-2) for g in grid],**env): L[key(r)].append(fl(r[k]))
    ok=[g for g in grid if max(L[tuple(map(float,g))])<=target]
    if not ok: return None
    W=collections.defaultdict(lambda:collections.defaultdict(list))
    for r in go(TUNE,x,[(m,*g,a) for g in ok for a in try_],**env): W[key(r)][r["attack"]].append(fl(r["loss"]))
    return min(ok,key=lambda g:max(np.mean(v) for v in W[tuple(map(float,g))].values()))
def say(part,k,v):
    res.setdefault(part,{})[k]={a:b for a,b in v.items() if a!="_l"}; print(round(time.time()-T0),part,k,{a:(np.round(b,4).tolist() if isinstance(b,(list,tuple)) else b) for a,b in v.items() if a in("setting","share","loss","ratio","quiet_late","quiet_late_unvouched","worst_attack","violations")},flush=True); json.dump(res,open(OUT,"w"),indent=1)
S=json.load(open(ROOT/"results/bench_main.json"))["settings"]; old=collections.defaultdict(lambda:collections.defaultdict(list))
for r in csv.DictReader(gzip.open(ROOT/"results/bench_main.csv.gz","rt")):
    if r["method"] in("outflow_limit","netflow_limit"): old[r["target"],r["method"]][int(r["attack"])].append((int(r["seed"]),fl(r["loss"])))
def rival(q,m):
    A=old[q,m]; k=max(A,key=lambda a:np.mean([x[1] for x in A[a]])); return [x[1] for x in sorted(A[k])]
G=[g for g in GRID["heistwall"] if g[2] in(8,12,20)]; part=sys.argv[1:] or ["main","combined","without","cost","size"]
if "main" in part:
    extra={"0.35":.6,"0.4":.64,"0.45":.68}
    for q,x in list(S.items())+list(extra.items()):
        c=tune("heistwall",x,.01,G); v=worst(go(TEST,x,[("heistwall",*c,-1)])); v["setting"]=c
        o=rival("0.5","outflow_limit"); v["against_outflow"]=ratio(o,v["_l"]); v["ratio"]=v["against_outflow"]
        if q in S:
            n=rival(q,"netflow_limit"); v["against_net"]=ratio(n,v["_l"])
            if np.mean(n)<np.mean(o): v["ratio"]=v["against_net"]
        say("main",q,v)
    for q in("0.5","0.75","0.9"):
        c=tune("heistwall",S[q],.003,G)
        if c: v=worst(go(TEST,S[q],[("heistwall",*c,-1)])); v["setting"]=c; v["ratio"]=ratio(rival("0.5","outflow_limit"),v["_l"]); say("stricter_tuning",q,v)
        else: print("stricter",q,"nothing qualifies")
if "combined" in part:
    g=list(itertools.product((1,1.05,1.1,1.25,1.5),(1,1.5,2,4,8),(8,10,12,20))); c=tune("outflow_and_account",0.,.01,g)
    if c is None: c=tune("outflow_and_account",0.,.015,g); print("combined: nothing under 1 percent; best under 1.5",flush=True)
    if c: v=worst(go(TEST,0.,[("outflow_and_account",*c,-1)])); v["setting"]=c; say("combined","any",v)
if "without" in part:   # each line takes one idea out
    c=res["main"]["0.5"]["setting"]
    for n,e in (("nothing removed",{}),("no funding check: any signature is enough",{"WITHOUT":1}),("no signature check: any funded account is enough",{"WITHOUT":2}),("one lane",{"WITHOUT":3,"TURNS":0}),("no turns",{"TURNS":0})):
        R=go(TEST,S["0.5"],[("heistwall",*c,a) for a in (1,3,7,37,38,40,42)],**e); v=worst(R); fl_=[r for r in R if r["attack"]=="3" and r["signed_unfunded_late"]]; v["signed_unfunded_late_in_unsigned_flood"]=float(np.mean([fl(r["signed_unfunded_late"]) for r in fl_])); say("without",n,v); print("   signed unfunded late",v["signed_unfunded_late_in_unsigned_flood"])
if "cost" in part:
    M=json.load(open(OUT))["main"]
    for q in("0.5","0.9"):
        for n,e in [("no repairs",{})]+[(f"vouched money lasts {d} days",{"LIFE":d}) for d in(45,30,21,15)]+[(f"{100*k:g}% replace a key without the old one each month",{"KEYCHANGE":k}) for k in(.01,.05,.2)]:
            R=go(TEST,S[q],[("heistwall",*M[q]["setting"],-2)],**e); say("cost",f"{q} {n}",{"share":ci([fl(r["share"]) for r in R]),"quiet_late":ci([fl(r["quiet_late"]) for r in R]),"quiet_late_unvouched":ci([fl(r["quiet_late_unvouched"]) for r in R])})
if "size" in part:
    M=json.load(open(OUT))["main"]
    for n in(1000,3000,10000,30000):
        b=build(n)
        for q in("0.5","0.9"): v=worst(go(range(2001,2011) if n>10000 else TEST,S[q],[("heistwall",*M[q]["setting"],a) for a in(37,38,40,42,43)],b=b)); say("size",f"{n} customers, {q}",v)
if "small" in part:      # a small bank tuned for itself, both methods
    big_bank=B; B=build(1000)
    for q in("0.5","0.9"):
        wide=list(itertools.product((1.05,1.25,1.5,2),(2,4,8,16),(12,20,30)))
        c=tune("outflow_limit",S[q],.01,wide); o=worst(go(TEST,S[q],[("outflow_limit",*c,a) for a in FEW])) if c else None
        if o: o["setting"]=c; say("small",f"1000 customers, {q}, plain limit",o)
        c=tune("heistwall",S[q],.01,wide)
        if c: v=worst(go(TEST,S[q],[("heistwall",*c,a) for a in(3,7,37,38,40,42,43)])); v["setting"]=c; v["ratio"]=ratio(o["_l"],v["_l"]) if o else []; say("small",f"1000 customers, {q}, HeistWall",v)
        else: print("HeistWall: nothing qualifies",q)
    B=big_bank
if "few" in part:        # a thief who only has 50 accounts, as in most real cases, and does not touch other customers
    c=res["combined"]["any"]["setting"]; own=[0,1,4,5,8,9]
    say("few_accounts","outflow_and_account",worst(go(TEST,S["0.5"],[("outflow_and_account",*c,a) for a in own])))
    for q in("0.5","0.9"): say("few_accounts",f"HeistWall {q}",worst(go(TEST,S[q],[("heistwall",*res["main"][q]["setting"],a) for a in own],FAKES=0)))
if "again" in part:      # settings and worst strategies frozen from the main run, 30 seeds nobody has used
    for q in("0","0.25","0.5","0.75","0.9"):
        a=worst(go(range(5001,5031),S[q],[("heistwall",*res["main"][q]["setting"],res["main"][q]["worst_attack"])])); o=worst(go(range(5001,5031),S[q],[("outflow_limit",1,1.5,10,5)])); a["ratio"]=ratio(o["_l"],a["_l"]); say("again",q,a)
if "traffic" in part:    # change one invented number at a time, tune both methods again, compare
    g=list(itertools.product((1,1.05,1.1,1.25,1.5),(2,4),(12,20))); few=[7,38,40,42]; big_bank=B
    for n,d in (("as in the main run",()),("nobody paid monthly",("-DSALARIED=0.",)),("everybody paid monthly",("-DSALARIED=1.",)),("equal incomes",("-DSPREAD=.2",)),("very unequal incomes",("-DSPREAD=1.2",)),
                ("half as many payments",("-DPAYMENTS=1.75",)),("three times as many payments",("-DPAYMENTS=10.5",)),("no payments inside the bank",("-DINSIDE=0.",)),("40 percent inside the bank",("-DINSIDE=.4",)),("weekends as busy as weekdays",("-DWEEKEND=1.",))):
        B=build(10000,d); c=tune("outflow_limit",0.,.01,g,[5,7]); o=worst(go(range(2001,2011),0.,[("outflow_limit",*c,a) for a in(5,7)])) if c else None
        for q in("0.5","0.9"):
            c2=tune("heistwall",S[q],.01,g,few)
            if not c or not c2: say("traffic",f"{n}, {q}",{"setting":[c,c2],"note":"nothing met the service target"}); continue
            v=worst(go(range(2001,2011),S[q],[("heistwall",*c2,a) for a in few])); v["setting"]=[c,c2]; v["ratio"]=ratio(o["_l"],v["_l"]); v["plain_limit"]=o["loss"]; say("traffic",f"{n}, {q}",v)
    B=big_bank
if "time" in part:       # the thief starts Monday 10 AM and nobody notices for d days
    for d in(1,2,3,4,7,10,13):
        o=worst(go(TEST,S["0.5"],[("outflow_limit",1,1.5,10,5)],DUR=1440*d)); say("time",f"plain {d}",o)
        for q in("0.5","0.9"): v=worst(go(TEST,S[q],[("heistwall",*res["main"][q]["setting"],42)],DUR=1440*d)); v["ratio"]=ratio(o["_l"],v["_l"]); say("time",f"{q} {d}",v)
if "waits" in part:      # honest payments more than an hour late while the thief floods, by kind of evidence
    m=lambda R,k:ci([fl(r[k]) for r in R])
    for n,a in(("thief uses one lane",3),("thief uses both lanes",42)):
        for q in("0.5","0.9"):
            R=go(TEST,S[q],[("heistwall",*res["main"][q]["setting"],a)]); say("waits",f"{q} {n}",{"vouched over 1 minute":m(R,"vouched_late"),"signed, not funded":m(R,"signed_unfunded_late"),"unsigned":m(R,"unsigned_late"),"all honest":m(R,"attack_late")})
        R=go(TEST,S["0.5"],[("outflow_limit",1,1.5,10,5)]); say("waits",f"plain limit",{"all honest":m(R,"attack_late")})
if "guarantee" in part:  # the promise itself, C + R over the same two days, to set beside bench/floor.py
    for q in S: R=go(TEST,S[q],[("heistwall",*res["main"][q]["setting"],42)]); say("guarantee",q,{"loss":ci([fl(r["loss"]) for r in R]),"bound":ci([fl(r["bound"]) for r in R])})
