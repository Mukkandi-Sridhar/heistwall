"""Loss of every thief strategy against the plain limit and the repaired gate: python bench/strategies.py. Writes results/strategies.csv and paper/figures/strategies.png"""
import collections, csv, gzip, json, os, pathlib, subprocess, tempfile
from concurrent.futures import ThreadPoolExecutor
import numpy as np
R=pathlib.Path(__file__).resolve().parent.parent; B=json.load(open(R/"results/bench_repaired.json"))["main"]; S=json.load(open(R/"results/bench_main.json"))["settings"]
b=tempfile.mktemp(); subprocess.run(["gcc","-O3","-march=native","-w","-o",b,str(R/"bench/sim/sim.c"),"-lm"],check=True)
def go(j):
    q,seed=j; c=B[q]["setting"]; r=subprocess.run([b,str(seed),str(S[q]),str(S[q])]+["0"]*5,input=f"1 {c[0]} {c[1]} {c[2]} -1\n",text=True,capture_output=True,check=True,env={**os.environ,"FAKES":"20000"})
    return [(q,int(x.split(",")[7]),float(x.split(",")[11])) for x in r.stdout.splitlines()]
L=collections.defaultdict(list)
with ThreadPoolExecutor(2) as p:
    for rows in p.map(go,[(q,s) for q in("0.5","0.9") for s in range(2001,2031)]):
        for q,a,l in rows: L[q,a].append(l)
for r in csv.DictReader(gzip.open(R/"results/bench_main.csv.gz","rt")):
    if r["method"]=="outflow_limit" and r["target"]=="0": L["plain",int(r["attack"])].append(float(r["loss"]))
P=("flood","normal pace","quarter pace"); Z=("ordinary","tiny","just under limit"); D=("Sat 1 AM","Mon 10 AM")
def name(i):
    if i==36: return D[0],"own accounts","moves own money in circles","flood"
    if i>36: i-=37; return D[i%2],"both",Z[(i//2)%3],P[i//6]
    return D[i%2],("own accounts","any customer")[(i//2)%2],Z[(i//4)%3],P[(i//12)%3]
rows=[[i]+[round(float(np.mean(L[k,i])),1) for k in("plain","0.5","0.9")]+list(name(i)) for i in range(55)]
with open(R/"results/strategies.csv","w",newline="") as f: w=csv.writer(f,lineterminator="\n"); w.writerow("attack plain hw50 hw90 start from size pace".split()); w.writerows(rows)
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams.update({"font.size":8,"axes.spines.top":False,"axes.spines.right":False,"legend.frameon":False}); K=[(p,f) for p in P for f in("both","any customer","own accounts")]; y=np.arange(9)[::-1]
f,ax=plt.subplots(figsize=(6.2,3.5)); N={"both":"both kinds","any customer":"other customers, unsigned","own accounts":"own accounts, signed"}
for c,m,col,fc,l in ((1,"s","#555555","#555555","plain limit"),(2,"o","#0B5FA5","white","HeistWall, 50% vouched"),(3,"^","#0B5FA5","#0B5FA5","HeistWall, 90% vouched")):
    ax.plot([max(r[c] for r in rows if r[4]==D[1] and r[5]==u and r[7]==p) for p,u in K],y,m,color=col,mfc=fc,ms=6,label=l,ls="none")
ax.set_yticks(y,[f"{p}: {N[u]}" for p,u in K]); ax.set_xlim(0,56); ax.set_ylim(-.6,8.6); ax.grid(axis="y",lw=.4,color="#DDD"); ax.set_axisbelow(True)
for h in(2.5,5.5): ax.axhline(h,color="#999",lw=.6)
ax.set_xlabel("Lost in a two-day theft starting Monday (hours of normal flow)"); ax.legend(loc="lower center",bbox_to_anchor=(.3,1),ncols=3,handletextpad=.2); f.savefig(R/"paper/figures/strategies.png",dpi=300,bbox_inches="tight")
