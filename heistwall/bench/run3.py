"""Run 13: a limit per receiver. The tests were fixed in research/13-receivers-plan.md before this file was first run.

    python bench/run3.py main            tuning on seeds 1001-1005, then seeds 6001-6030
    python bench/run3.py after ...       everything decided after seeing `main`; marked as such in the results
"""
import collections,itertools,json,os,subprocess,sys,tempfile,time
from concurrent.futures import ThreadPoolExecutor
import numpy as np, pathlib
sys.path.insert(0,str(pathlib.Path(__file__).parent)); from run import ci,COL,fl,ID,ROOT,TUNE
OUT=ROOT/"results/receivers.json"; res=json.load(open(OUT)) if OUT.exists() else {}; T0=time.time()
S=json.load(open(ROOT/"results/bench_main.json"))["settings"]; TEST=range(6001,6031)
def build(*extra):
    b=tempfile.mktemp(); subprocess.run(["gcc","-O3","-march=native","-w",*extra,"-o",b,str(ROOT/"bench/sim/sim.c"),"-lm"],check=True); return b
B=build(); WORK=max(1,(os.cpu_count() or 2)-1)
KEY=lambda r:(fl(r["headroom"]),fl(r["burst"]),fl(r["large"]),r["c"],r["r"])
def go(seeds,x,cfgs,b=None,**env):      # cfg: method, headroom, burst, large, person's limit, weekly refill, attack
    e={**os.environ,"FAKES":"20000","MULES":"0",**{k:str(v) for k,v in env.items()}}
    def one(s):
        q=subprocess.run([b or B,str(s),str(x),str(x)]+["0"]*5,input="".join(f"{ID[m]} {h} {bh} {l} {a} {c} {r}\n" for m,h,bh,l,c,r,a in cfgs),text=True,capture_output=True,env=e,check=True).stdout.splitlines()
        rows=[dict(zip(COL,l.split(","))) for l in q]; per=len(rows)//len(cfgs)
        for i,row in enumerate(rows): row["c"],row["r"]=map(float,cfgs[i//per][4:6])
        return rows
    with ThreadPoolExecutor(WORK) as p: return [r for rs in p.map(one,seeds) for r in rs]
def worst(R):
    D=collections.defaultdict(list)
    for r in R: D[int(r["attack"])].append(r)
    k=max(D,key=lambda a:np.mean([fl(r["loss"]) for r in D[a]])); one=D[k]; m=lambda n:float(np.mean([fl(r[n]) for r in one])) if one[0][n]!="" else None
    o={"worst_attack":k,"loss":ci([fl(r["loss"]) for r in one]),"_l":[fl(r["loss"]) for r in sorted(one,key=lambda r:int(r["seed"]))],"bound":m("bound"),"violations":sum(int(r["violation"]) for r in R),"runs":len(R),"share":m("share"),"quiet_late":ci([fl(r["quiet_late"]) for r in one]),"quiet_late_unvouched":ci([fl(r["quiet_late_unvouched"]) for r in one])}
    if 42 in D: o["both_lanes_flood"]={n:ci([fl(r[n]) for r in D[42]]) for n in("attack_late","vouched_late","signed_unfunded_late","unsigned_late")}
    return o
def ratio(a,b):
    x,y=np.array(a),np.array(b); i=np.random.default_rng(1).integers(0,len(x),(10000,len(x))); z=x[i].mean(1)/y[i].mean(1); return [float(x.mean()/y.mean()),float(np.percentile(z,2.5)),float(np.percentile(z,97.5))]
FEW=[1,3,5,7,17,37,38,40,42]
def tune(m,x,grid,target=.01,b=None):
    k="quiet_late_unvouched" if m=="heistwall" else "quiet_late"; L=collections.defaultdict(list)
    for r in go(TUNE,x,[(m,*g,-2) for g in grid],b): L[KEY(r)].append(fl(r[k]))
    f=lambda g:tuple(map(float,g)); ok=[g for g in grid if max(L[f(g)])<=target]; print(m,len(ok),"of",len(grid),"settings meet the target; best",min(max(v) for v in L.values()),round(time.time()-T0),"s",flush=True)
    if not ok: return None
    score=collections.defaultdict(float)
    for M in(127,0):
        W=collections.defaultdict(lambda:collections.defaultdict(list))
        for r in go(TUNE,x,[(m,*g,a) for g in ok for a in FEW],b,MULES=M): W[KEY(r)][r["attack"]].append(fl(r["loss"]))
        for g in ok: score[g]+=max(np.mean(v) for v in W[f(g)].values())/2
    return min(ok,key=score.get)
def say(part,k,v):
    res.setdefault(part,{})[k]={a:b for a,b in v.items() if a!="_l"}; print(round(time.time()-T0),part,k,{a:(np.round(b,4).tolist() if isinstance(b,(list,tuple)) else {n:round(z[0] if isinstance(z,list) or isinstance(z,tuple) else z,4) for n,z in b.items()} if isinstance(b,dict) else b) for a,b in v.items() if a!="_l"},flush=True); json.dump(res,open(OUT,"w"),indent=1)
GRID={"heistwall":[(*g,c,r) for g in itertools.product((1,1.05,1.1,1.25),(1,2,4),(12,20)) for c in(6,8,12,16) for r in(2,4,8)],
      "outflow_limit":[(*g,c,r) for g in itertools.product((1,1.05,1.1,1.25),(1,1.5,2,4),(10,12,20)) for c in(6,8,12,16) for r in(2,4,8)]}
OLD={"0.5":(1,2,12,0,0),"0.9":(1.1,1,12,0,0)}; COUNT=(10,50,127,300,1000,3000,0)
if "main" in sys.argv:
    rival=tune("outflow_limit",0.,GRID["outflow_limit"]); print("rival",rival,flush=True)
    for q in("0.5","0.9"):
        c=tune("heistwall",S[q],GRID["heistwall"]); print("heistwall",q,c,flush=True); assert c and rival
        for M in COUNT:
            n="unlimited" if M==0 else str(M)
            new,old,rv,rv0=(worst(go(TEST,S[q],[(m,*g,-1)],MULES=M)) for m,g in(("heistwall",c),("heistwall",OLD[q]),("outflow_limit",rival),("outflow_limit",(1,1.5,10,0,0))))
            new.update(setting=c,against_old=ratio(old["_l"],new["_l"]),against_rival=ratio(rv["_l"],new["_l"]),against_plain=ratio(rv0["_l"],new["_l"])); rv["setting"]=rival
            say("main",f"{q} {n} receivers: HeistWall",new); say("main",f"{q} {n} receivers: rival with the same rule",rv); say("main",f"{q} {n} receivers: HeistWall without the rule",old); say("main",f"{q} {n} receivers: plain limit",rv0)
def waits(R):      # over all strategies, the one that hurts honest customers without evidence most
    D=collections.defaultdict(list)
    for r in R: D[int(r["attack"])].append(r)
    g=lambda k,n:float(np.mean([fl(r[n] or 0) for r in D[k]])); f=lambda k:max(g(k,"signed_unfunded_late"),g(k,"unsigned_late"))
    k=max(D,key=f); a=max(D,key=lambda k:g(k,"attack_late")); return {"strategy":k,"signed_unfunded_late":g(k,"signed_unfunded_late"),"unsigned_late":g(k,"unsigned_late"),"worst_all_honest_late":g(a,"attack_late"),"vouched_late":max(g(j,"vouched_late") for j in D)}
if "turns" in sys.argv:      # run 14
    NEW=range(7001,7031); V=tuple(res["main"]["0.5 127 receivers: HeistWall"]["setting"]); RV=tuple(res["main"]["0.5 127 receivers: rival with the same rule"]["setting"]); V9=tuple(res["main"]["0.9 127 receivers: HeistWall"]["setting"])
    for M in(127,300,0):
        n="unlimited" if M==0 else str(M); base={}
        for name,q,m,g,t in(("HeistWall, run 13","0.5","heistwall",V,1),("HeistWall, receivers take turns","0.5","heistwall",V,2),("HeistWall, receivers take turns","0.9","heistwall",V9,2),("rival, run 13","0.5","outflow_limit",RV,1),("rival, receivers take turns","0.5","outflow_limit",RV,2)):
            R=go(NEW,S[q],[(m,*g,-1)],MULES=M,TURNS=t); w=worst(R); w["waits"]=waits(R); w["setting"]=g
            if t==1: base[m]=w
            elif q=="0.5": w["against_run_13"]=ratio(base[m]["_l"],w["_l"])
            say("turns",f"{q} {n} receivers: {name}",w)
if "same_target" in sys.argv:      # run 14, F5: both held to 1 percent of all payments
    NEW=range(7001,7031); quiet="quiet_late"
    def tune_all(m,x,grid):
        L=collections.defaultdict(list); f=lambda g:tuple(map(float,g))
        for r in go(TUNE,x,[(m,*g,-2) for g in grid],TURNS=2): L[KEY(r)].append(fl(r["quiet_late"]))
        ok=[g for g in grid if max(L[f(g)])<=.01]; print(m,len(ok),"of",len(grid),flush=True); sc=collections.defaultdict(float)
        for M in(127,0):
            W=collections.defaultdict(lambda:collections.defaultdict(list))
            for r in go(TUNE,x,[(m,*g,a) for g in ok for a in FEW],MULES=M,TURNS=2): W[KEY(r)][r["attack"]].append(fl(r["loss"]))
            for g in ok: sc[g]+=max(np.mean(v) for v in W[f(g)].values())/2
        return min(ok,key=sc.get)
    lanes={"heistwall":((1,1.05,1.1),(1,2,4),(12,20)),"outflow_limit":((1,1.05,1.1),(1,1.5,2),(10,12,20))}
    G2={m:[(*g,c,r) for g in itertools.product(*a) for c in(4,5,6,8,12) for r in(2,4,8)] for m,a in lanes.items()}
    rv=tune_all("outflow_limit",0.,G2["outflow_limit"]); print("rival",rv,flush=True)
    for q in("0.5","0.9"):
        c=tune_all("heistwall",S[q],G2["heistwall"])
        for M in(127,300,1000,0):
            n="unlimited" if M==0 else str(M); a,b=(go(NEW,S[q],[(m,*g,-1)],MULES=M,TURNS=2) for m,g in(("heistwall",c),("outflow_limit",rv))); x,y=worst(a),worst(b)
            x["waits"],y["waits"]=waits(a),waits(b); x["setting"],y["setting"]=c,rv; x["against_rival"]=ratio(y["_l"],x["_l"]); say("same_target",f"{q} {n} receivers: HeistWall",x); say("same_target",f"{q} {n} receivers: rival",y)
if "service" in sys.argv:      # run 15
    NEW=range(8001,8031); V=(1.5,8,12,12,4); T=tuple(res["main"]["0.5 127 receivers: HeistWall"]["setting"]); pl=(1,1.5,10,0,0)
    for M in(127,0):
        n="unlimited" if M==0 else str(M); base=None
        for name,m,g in(("plain limit","outflow_limit",pl),("HeistWall, run 13 setting","heistwall",T),("HeistWall, service setting","heistwall",V)):
            R=go(NEW,S["0.5"],[(m,*g,-1)],MULES=M); w=worst(R); w["waits"]=waits(R); w["setting"]=g
            D=collections.defaultdict(list)
            for r in R: D[r["attack"]].append(r)
            w["each_lane_worst"]={k:max(float(np.mean([fl(r[k] or 0) for r in x])) for x in D.values()) for k in("signed_unfunded_late","unsigned_late","vouched_late","attack_late")}
            if base: w["against_plain"]=ratio(base["_l"],w["_l"])
            else: base=w
            say("service",f"0.5 {n} receivers: {name}",w)
if "attacks" in sys.argv:      # what gets round the receiver limit. Setting of run 13, and the service setting
    NEW=range(8001,8031)
    for name,V in(("run 13 setting",tuple(res["main"]["0.5 127 receivers: HeistWall"]["setting"])),("service setting",(1.5,8,12,12,4))):
        for n,e in [(f"buys from the {k} most popular approved billers",{"SHOPS":k}) for k in(10,50,300)]+[("sends to innocent people to cause delay",{"SPRAY":1})]:
            R=go(NEW,S["0.5"],[("heistwall",*V,a) for a in FEW],**e); w=worst(R); w["waits"]=waits(R); say("attacks",f"{name}: thief {n}",w)
    V=tuple(res["main"]["0.5 127 receivers: HeistWall"]["setting"]); W=(1.5,8,12,12,4)
    for n,d in (("as in the main run",()),("20 percent bills",("-DBILLSHARE=.2",)),("80 percent bills",("-DBILLSHARE=.8",)),("no new receivers",("-DNEWSHARE=0.",)),("60 percent new receivers",("-DNEWSHARE=.6",)),("a third as many people receive",("-DNPEOPLE=7000",))):
        b=build(*d)
        for nm,g in(("run 13 setting",V),("service setting",W)): w=worst(go(NEW,S["0.5"],[("heistwall",*g,a) for a in(1,37,38,40)],b,MULES=127)); say("traffic",f"{nm}: {n}",w)
if "frozen" in sys.argv:      # run 15, H5: settings of run 14, rules of the library
    for q in("0.5","0.9"):
        for M in(10,50,127,300,1000,3000,0):
            n="unlimited" if M==0 else str(M); T=res["same_target"]; c,rv=(tuple(T[f"{q} 127 receivers: {w}"]["setting"]) for w in("HeistWall","rival"))
            a,b,o,p=(go(range(8001,8031),S[q],[(m,*g,-1)],MULES=M) for m,g in(("heistwall",c),("outflow_limit",rv),("heistwall",OLD[q]),("outflow_limit",(1,1.5,10,0,0)))); x,y,z,w=map(worst,(a,b,o,p))
            for u,R in((x,a),(y,b),(z,o),(w,p)): u["waits"]=waits(R)
            x["setting"],y["setting"]=c,rv; x["against_rival"]=ratio(y["_l"],x["_l"]); x["against_old"]=ratio(z["_l"],x["_l"]); x["against_plain"]=ratio(w["_l"],x["_l"])
            for k,u in(("HeistWall",x),("rival with the same rule",y),("HeistWall without the rule",z),("plain limit",w)): say("frozen",f"{q} {n} receivers: {k}",u)
