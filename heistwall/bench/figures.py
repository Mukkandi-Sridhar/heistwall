"""Draws every figure in the paper from the files in results/. python bench/figures.py"""
import json, pathlib
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, numpy as np
R=pathlib.Path(__file__).resolve().parent.parent; F=R/"paper/figures"; D=json.load(open(R/"results/bench_repaired.json")); M0=json.load(open(R/"results/bench_main.json"))["points"]
plt.rcParams.update({"font.size":8,"axes.labelsize":8,"xtick.labelsize":7,"ytick.labelsize":7,"axes.spines.top":False,"axes.spines.right":False,"pdf.fonttype":42,"axes.linewidth":.6,"lines.linewidth":1.4,"legend.frameon":False,"legend.fontsize":7.5})
OURS,PLAIN,NET,GREY="#0B5FA5","#555555","#B3541E","#6B6B6B"; W=3.35; figs={}
def err(L): L=np.array(L); return L[:,0],np.abs(L[:,1:].T-L[:,0])
def fig_share():
    f,ax=plt.subplots(figsize=(W,2.6)); q=sorted(D["main"],key=float); x=[100*D["main"][k]["share"] for k in q]; y,e=err([D["main"][k]["loss"] for k in q])
    k=sorted(M0,key=float); nx=[100*M0[i]["heistwall"]["share"][0]+.6 for i in k]; n,ne=err([M0[i]["netflow_limit"]["loss"] for i in k]); p=M0["0"]["outflow_limit"]["loss"][0]
    ax.errorbar(nx,n,yerr=ne,color=NET,marker="s",ms=3.5,ls=":",capsize=2,lw=1.1,label="net limit"); ax.plot([0,100],[p,p],color=PLAIN,ls="--",label="limit on all outflow")
    ax.errorbar(x,y,yerr=e,color=OURS,marker="o",ms=4,capsize=2,label="HeistWall"); xx=np.linspace(0,100,50); ax.plot(xx,p*(1-xx/100),color=OURS,lw=.8,ls=(0,(1,2)),label="plain limit × unvouched share")
    ax.legend(loc="lower center",bbox_to_anchor=(.42,1.0),ncols=2,handlelength=2.2,columnspacing=1)
    ax.set(xlabel="Payments someone outside can vouch for (% of value)",ylabel="Lost in a two-day theft\n(hours of normal flow)",ylim=(0,136),xlim=(-3,103)); return f
def fig_time():
    f,ax=plt.subplots(figsize=(W-.45,2.2)); d=[1,2,3,4,7,10,13]
    for k,c,m,t,ls in(("plain",PLAIN,"s","limit on\nall outflow","--"),("0.5",OURS,"o","HeistWall,\n50% vouched","-"),("0.9",OURS,"^","HeistWall,\n90% vouched","-")):
        y,e=err([D["time"][f"{k} {i}"]["loss"] for i in d]); ax.errorbar(d,y,yerr=e,color=c,marker=m,ms=4,ls=ls,capsize=2); ax.text(13.5,y[-1],t,color=c,va="center",fontsize=7.5)
    ax.set(xlabel="Days before anyone notices",ylabel="Lost (hours of normal flow)",ylim=(0,315),xticks=[1,2,4,7,10,13]); return f
def fig_parts():
    f,ax=plt.subplots(figsize=(W,1.9)); A=D["without"]; names=[("nothing removed","full design"),("one lane","one lane"),("no turns","no turns"),("no signature check: any funded account is enough","no signature check"),("no funding check: any signature is enough","no funding check")]
    y,e=err([A[n]["loss"] for n,_ in names]); p=np.arange(len(names))[::-1]; ax.errorbar(y,p,xerr=e,fmt="o",color=OURS,ms=5,capsize=2); ax.set_yticks(p,[b for _,b in names]); ax.set_xscale("log"); ax.set_xlim(17,1500); ax.set_xticks([20,50,100,200,500,1000],["20","50","100","200","500","1000"]); ax.minorticks_off()
    ax.axvline(M0["0"]["outflow_limit"]["loss"][0],color=PLAIN,ls="--",lw=1); ax.text(57,p[0]-.5,"limit on all outflow",color=PLAIN,va="center"); ax.grid(axis="y",lw=.3,color="#DDD"); ax.set_axisbelow(True); ax.set_xlabel("Lost in a two-day theft (hours of normal flow, log scale)"); ax.set_ylim(-.6,4.6); return f
def fig_waits():
    f,ax=plt.subplots(figsize=(W,2.0)); kinds=["vouched over 1 minute","signed, not funded","unsigned"]; lab=["vouched\n(over 1 minute)","signed,\nnot funded","unsigned"]
    for j,(n,m,o,c) in enumerate((("thief uses one lane","o",.12,"white"),("thief uses both lanes","o",-.12,OURS))):
        y,e=err([D["waits"]["0.5 "+n][k] for k in kinds]); p=np.arange(3)[::-1]+o; ax.errorbar(100*y,p,xerr=100*e,fmt=m,color=OURS,mfc=c,ms=5,capsize=2,label=n)
    a=100*D["waits"]["plain limit"]["all honest"][0]; ax.axvline(a,color=PLAIN,ls="--",lw=1); ax.text(a-2.5,2.0,"plain limit,\nall customers",color=PLAIN,ha="right",va="center"); ax.set_yticks([2,1,0],lab); ax.set(xlim=(-4,104),ylim=(-.5,2.5),xlabel="Honest payments more than 1 hour late (%)"); ax.legend(loc="lower center",bbox_to_anchor=(.4,1.0),ncols=2,handletextpad=.2,columnspacing=1); return f
def fig_traffic():
    T=D["traffic"]; n=[k[:-5] for k in T if k.endswith("0.5")]; f,ax=plt.subplots(figsize=(W-1.15,2.7)); p=np.arange(len(n))[::-1]
    for q,m,c in(("0.5","o",OURS),("0.9","^",OURS)):
        ok=[i for i,k in enumerate(n) if T[f"{k}, {q}"].get("ratio")]; y,e=err([T[f"{n[i]}, {q}"]["ratio"] for i in ok]); ax.errorbar(y,p[ok],xerr=e,fmt=m,color=c,ms=4.5,capsize=2,mfc="white" if q=="0.5" else c,label=f"about {int(float(q)*100)}% vouched")
    ax.axvline(1,color=PLAIN,lw=1,ls="--"); ax.set_yticks(p,[{"three times as many payments":"3× as many payments","weekends as busy as weekdays":"weekends like weekdays","no payments inside the bank":"none inside the bank","40 percent inside the bank":"40% inside the bank"}.get(k,k) for k in n]); ax.set_xlim(0,None); ax.set_xlabel("Plain limit's loss / HeistWall's loss"); ax.grid(axis="y",lw=.3,color="#DDD"); ax.set_axisbelow(True); ax.legend(loc="lower center",bbox_to_anchor=(.3,1.0),ncols=2,handletextpad=.2,columnspacing=1); return f
def fig_receivers():
    T=json.load(open(R/"results/receivers.json"))["frozen"]; f,ax=plt.subplots(figsize=(W,2.5)); M=["10","50","127","300","1000","3000","unlimited"]; x=np.arange(len(M))
    for k,c,m,ls,l in(("plain limit",PLAIN,"s","--","limit on all outflow"),("rival with the same rule",NET,"D",":","the same, with a limit per receiver"),("HeistWall without the rule",OURS,"o",(0,(1,1.5)),"HeistWall"),("HeistWall",OURS,"o","-","HeistWall with a limit per receiver")):
        y,e=err([T[f"0.5 {i} receivers: {k}"]["loss"] for i in M]); ax.errorbar(x,y,yerr=e,color=c,marker=m,ms=4,ls=ls,capsize=2,label=l,mfc="white" if k=="HeistWall without the rule" else c)
    ax.axvline(2,color="#CCC",lw=.8,zorder=0); ax.text(2.07,.36,"as reported\nin Bhavnagar",color=GREY,fontsize=7,va="bottom"); ax.set_yscale("log"); ax.set_yticks([.5,1,2,5,10,20,50],["0.5","1","2","5","10","20","50"]); ax.minorticks_off(); ax.set_ylim(.33,80); ax.set_xticks(x,[*M[:4],"1,000","3,000","no limit"])
    ax.set(xlabel="Receiving accounts the thief has",ylabel="Lost in a two-day theft\n(hours of normal flow, log scale)"); ax.legend(loc="lower center",bbox_to_anchor=(.42,1.0),ncols=2,handlelength=2.2,columnspacing=1,fontsize=6.8); return f
def fig_keys():
    K=json.load(open(R/"results/real_keys.json")); k=K["keys"]; x=[int(i) for i in k]; f,ax=plt.subplots(figsize=(W,2.2))
    ax.axhline(37,color=PLAIN,lw=1,ls="--"); ax.text(1,37.8,"evidence starts to pay (37%)",color=PLAIN,fontsize=7)
    ax.plot([0]+x,[0]+[100*k[str(i)]["invited"] for i in x],color=OURS,marker="o",ms=4,label="best accounts invited first"); ax.plot([0]+x,[0]+[100*k[str(i)]["chance"] for i in x],color=NET,marker="s",ms=3.5,ls=":",label="accounts chosen by chance")
    ax.set(xlabel="Accounts that hold a key (%)",ylabel="Could be vouched for\n(% of value sent)",xlim=(0,102),ylim=(0,43)); ax.legend(loc="lower right",fontsize=7); return f
if __name__=="__main__":
    F.mkdir(parents=True,exist_ok=True)
    for n,g in (("share",fig_share),("time",fig_time),("parts",fig_parts),("waits",fig_waits),("traffic",fig_traffic),("receivers",fig_receivers),("keys",fig_keys)):
        try: f=g(); f.savefig(F/f"{n}.pdf",bbox_inches="tight",pad_inches=.02); figs[n]=f
        except (KeyError,FileNotFoundError) as x: print(n,"waits for",x)
