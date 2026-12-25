"""T6: one thread, real signature checks. Time inside each call only. python bench/speed.py [accounts]"""
import json, os, platform, random, sys, tempfile, time
sys.path[:0]=["src","tests"]
from helpers import APPROVER, flat, key, pub
from heistwall import Allowance, Gate, Journal, KeyChange, Order, sign
DAY=86_400_000; K=[key(i+1) for i in range(200)]; P=[pub(k) for k in K]; N=20000; out={"python":platform.python_version(),"payments":N,"signed_share":.8}
def build(): return Gate({"A":Allowance((10**9,10**9),(flat(10**8),flat(10**8)))},{"A":10**8},pub(APPROVER))       # repairs on, default settings
def run(name,n,journal,sync=False):
    r=random.Random(5); d=tempfile.mkdtemp(); g=Journal(d+"/j",build,new=True,sync=False) if journal else build()
    for i in range(n): g.register_key(KeyChange("A",f"a{i}",P[i%200],0),None)
    g.tick(8*DAY)
    for i in range(n): g.arrive("A",f"a{i}",10**7,f"r{i}")
    if journal: g._sync=sync
    jobs=[]
    for i in range(N):
        a=r.randrange(n); o=Order("A",f"a{a}","B",f"b{r.randrange(n)}",r.randint(1,10**6),str(i),14*DAY); jobs.append((o,sign(K[a%200],o.message()) if r.random()<.8 else None))
    T=[]
    for i,(o,s) in enumerate(jobs): t=time.perf_counter(); g.submit(o,s,8*DAY+i*50); T.append(time.perf_counter()-t)
    T.sort(); x={"accounts":n,"median_ms":round(T[N//2]*1e3,3),"p99_ms":round(T[int(N*.99)]*1e3,3),"max_ms":round(T[-1]*1e3,2),"per_second":round(N/sum(T))}
    if journal and not sync: t=time.perf_counter(); h=g.log_head; g._file.flush(); g2=Journal(d+"/j",build); x["restart_seconds"]=round(time.perf_counter()-t,1); x["same_state_after_restart"]=g2.log_head==h; x["journal_mb"]=round(os.path.getsize(d+"/j")/1e6,1); x["inputs"]=2*n+1+N
    out[name]=x; print(name,x)
run("memory only",100000,False); run("memory only, small",1000,False); run("journal, no disk sync",100000,True); run("journal, every payment synced to disk",100000,True,True)
json.dump(out,open("results/speed_repaired.json","w"),indent=1)
