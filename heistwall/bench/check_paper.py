"""Recomputes the numbers printed in paper/main.tex and paper/short.tex from results/ and says which are not in the text. python bench/check_paper.py"""
import json, pathlib, re, sys
R=pathlib.Path(__file__).resolve().parent.parent; t=(R/"paper/main.tex").read_text(); t=re.sub(r"\s+"," ",t); J=lambda n: json.load(open(R/"results"/n))
B,M,S,L,A,F=J("bench_repaired.json"),J("bench_main.json"),J("speed_repaired.json"),J("attack_us_library.json"),J("attack_us_sim.json"),J("floor.json"); old=J("superseded/run8_one_lane_thief.json")
bad=0
def need(what,text):
    global bad; ok=text in t; bad+=not ok; print("ok     " if ok else "MISSING",what,"->",text)
f=lambda x,d=1:f"{x:.{d}f}"; pc=lambda x,d=2:f"{100*x:.{d}f}\\%"
for q,v in B["main"].items():
    if q in("0.35","0.4","0.45"): continue
    g=v["ratio"]; d=1 if q=="0.97" else 2
    need("table 3 row "+q,f"{round(float(q)*100)}\\% & {f(v['loss'][0])} & {f(g[0],d)} [{f(g[1],d)}, {f(g[2],d)}] & {pc(v['quiet_late_unvouched'][0])}")
o=["0","0.25","0.5","0.75","0.9","0.97"]
need("floor row"," & ".join(f(F[q]["floor"]) for q in o)); need("promise row"," & ".join(f(F[q]["guaranteed"]) for q in o)); need("measured row"," & ".join(f(F[q]["measured"]) for q in o))
W=B["without"]; need("no funding",f(W["no funding check: any signature is enough"]["loss"][0],0)+" hours"); need("no signature",str(round(W["no signature check: any funded account is enough"]["loss"][0],-1))[:-2]+" hours")
T=B["time"]; need("13 days",f"{T['0.5 13']['loss'][0]:.0f} hours at 50 percent vouched and {T['0.9 13']['loss'][0]:.0f} at 90 percent, against {T['plain 13']['loss'][0]:.0f}")
C=B["few_accounts"]; need("few accounts",f"loses {f(C['outflow_and_account']['loss'][0])} hours"); need("few ours",f"loses {f(C['HeistWall 0.5']['loss'][0])} at 50 percent vouched and {f(C['HeistWall 0.9']['loss'][0])}")
need("joined",f"loses {f(B['combined']['any']['loss'][0])} hours"); s=B["small"]; need("small bank",f"{f(s['1000 customers, 0.5, HeistWall']['ratio'][0],2)} at 50 percent vouched and {f(s['1000 customers, 0.9, HeistWall']['ratio'][0])}"); need("small late",f"{100*s['1000 customers, 0.9, HeistWall']['quiet_late_unvouched'][0]:.1f} percent late")
need("copied settings",f"{100*B['size']['1000 customers, 0.5']['quiet_late_unvouched'][0]:.0f} percent of unvouched payments late")
G=B["again"]; need("again",f"{f(G['0.5']['ratio'][0],2)}, {f(G['0.75']['ratio'][0],2)} and {f(G['0.9']['ratio'][0],2)}")
r5=[v["ratio"][0] for k,v in B["traffic"].items() if k.endswith("0.5")]; r9=[v["ratio"][0] for k,v in B["traffic"].items() if k.endswith("0.9")]
need("traffic",f"between {min(r5):.2f} and {max(r5):.2f} at 50 percent and between {min(r9):.1f} and {max(r9):.1f} at 90"); need("traffic count",{9:"nine",10:"ten"}[len(r5)-1])
c=B["stricter_tuning"]["0.9"]; need("stricter",f"{100*c['quiet_late_unvouched'][0]:.2f} percent and the gain to {c['ratio'][0]:.1f}")
w=B["waits"]; need("waits",f"{100*w['plain limit']['all honest'][0]:.0f} percent of honest payments"); need("waits ours",f"{100*w['0.5 thief uses both lanes']['all honest'][0]:.0f} percent at 50 percent vouched and {100*w['0.9 thief uses both lanes']['all honest'][0]:.0f} percent at 90")
a,b=S["memory only"],S["journal, every payment synced to disk"]; need("speed",f"{a['median_ms']:.2f} ms at the median and {a['p99_ms']:.2f}"); need("speed disk",f"{b['median_ms']:.2f} and {b['p99_ms']:.2f} ms, or {b['per_second']:,}"); need("slowest",f"{b['max_ms']:.1f} ms"); n=S["journal, no disk sync"]; need("restart",f"{n['inputs']:,} inputs in {n['restart_seconds']}")
need("old gains",f"{old['points']['0.5']['advantage']['ratio']:.2f} and {old['points']['0.9']['advantage']['ratio']:.2f}"); need("account limit",f"{M['points']['0']['account_limit']['loss'][0]:.0f}")
k=A["taking_turns"]; need("turns",f"from {f(k['0.5 first come first served, no fake accounts']['loss'][0])} to {f(k['0.5 turns, no fake accounts']['loss'][0])}"); need("fakes",f(k["0.5 turns, 500 fake accounts"]["loss"][0])); need("held",f"{round(A['vouched_money_held']['0.9'][0],-1):.0f} hours of vouched"); h=A["hostile_enrolment"]["1"]; need("enrolment",f"{f(h['loss'][0])} hours on average, {h['worst_seed']:.0f}"); need("queue",f"{A['after_the_theft']['0.5 heistwall stolen payments cancelled']['hours_until_last_honest_payment_leaves'][0]:.0f} hours to clear")
x=(R/"results/crosscheck.txt").read_text().split(); x_rel=x[-2]; need("cross-check",f"{int(x[-2]):,} releases"); b=(R/"results/break_it.txt").read_text().split("\n")[-2].split(); need("deliberate breaks",f"in {b[2]} places and the tests noticed all {b[0]}")
v=J("speed_second_machine.json")["memory only"]; need("second machine",f"{v['median_ms']:.2f} ms at the median and {v['p99_ms']:.2f} ms at the 99th")
Q=J("receivers.json"); Z=Q["frozen"]; z=lambda q,m,k="HeistWall":Z[f"{q} {m} receivers: {k}"]
for m in("10","50","127","300","1000","3000","unlimited"): need("receivers "+m," & ".join(f(x["loss"][0]) for x in(z("0.5",m,"plain limit"),z("0.5",m,"rival with the same rule"),z("0.5",m,"HeistWall without the rule"),z("0.5",m),z("0.9",m))))
for q in("0.5","0.9"): x=z(q,"127")["against_rival"]; need("receivers ratio "+q,f"{x[0]:.2f} [{x[1]:.2f}, {x[2]:.2f}]")
c=J("real_czech.json"); need("czech",f"Of {c['payments counted']:,} payments to other banks, worth {c['money sent']/1e6:.0f} million crowns, {100*c['funded share']:.1f} percent"); need("czech 1998",f"1998 alone ({100*c['funded share, 1998 only']:.1f} percent)"); need("czech accounts",f"Only {c['accounts ever paid from another bank']:,} of {c['accounts with transfers']:,} accounts"); need("czech cash",f"{100*c['cash, part of all money in']:.0f} percent of the money that came in was cash"); need("czech rail",f"only {100*c['transfers to other banks, part of all money out']:.0f} percent of the money that went out"); need("czech abstract",f"at most {100*c['funded share']:.1f} percent of the money")
need("receivers limits",f"{z('0.5','127')['setting'][3]:g} average payments per receiver at 50 percent vouched and {z('0.9','127')['setting'][3]:g} at 90, against {z('0.5','127','rival with the same rule')['setting'][3]:g} for the rival")
need("receivers quiet",f"{100*z('0.5','127')['quiet_late_unvouched'][0]:.1f} percent of \\emph{{their}} payments late in quiet weeks at 50 percent vouched and {100*z('0.9','127')['quiet_late_unvouched'][0]:.1f} at 90")
y=Q["attacks"]; need("billers",f"takes {f(y['run 13 setting: thief buys from the 10 most popular approved billers']['loss'][0])} hours through the ten most popular and {f(y['run 13 setting: thief buys from the 300 most popular approved billers']['loss'][0])}")
y=Q["service"]; need("service",f"from {f(y['0.5 unlimited receivers: HeistWall, run 13 setting']['loss'][0])} to {f(y['0.5 unlimited receivers: HeistWall, service setting']['loss'][0])}")
rv=sum(v["violations"] for p in Q.values() for v in p.values()); print("bound violations in all receiver runs:",rv,"of",f"{sum(v['runs'] for p in Q.values() for v in p.values()):,}"); bad+=rv
need("mass expiry",f"{L['mass_expiry']['one_tick_ms']:.0f} ms"); need("bound of",f"bound of {h['bound'][0]:.0f}")
import csv
st=[r for r in csv.DictReader(open(R/"results/strategies.csv")) if r["pace"]=="quarter pace"]; need("slow thief",f"loses {max(float(r['plain']) for r in st):.1f} hours"); need("slow thief ours",f"{max(float(r['hw50']) for r in st):.1f} at 50 percent vouched, since")
viol=sum(v.get("violations",0) for p in("main","stricter_tuning","small","size","again","traffic","time","few_accounts") for v in B[p].values() if isinstance(v,dict)); print("bound violations in all repaired runs:",viol); bad+=viol
k=J("real_keys.json"); kk=k["keys"]["30"]; e=100*k["share if everyone has a key"]
keys=[("keys invited",f"gives {100*kk['invited']:.1f} percent, against {100*kk['chance']:.1f}"),("keys part",f"That is {100*k['tests']['K1']:.1f} percent of")]
need("keys all",f"would give {e:.1f} percent"); [need(*x) for x in keys]
t=re.sub(r"\s+"," ",(R/"paper/short.tex").read_text()); print("--- short paper"); [need(*x) for x in keys]; need("keys all",f"Keys for all give {e:.1f} percent"); need("beats chance",f"beat chance by {k['tests']['K2']:.1f} times"); need("abstract keys",f"gives {100*k['tests']['K1']:.0f} percent of the benefit")
for m,n in(("50","50"),("127","127"),("300","300"),("1000","1,000"),("unlimited","No limit")): need("short table "+m,n+" & "+" & ".join(f(x["loss"][0]) for x in(z("0.5",m,"plain limit"),z("0.5",m,"rival with the same rule"),z("0.5",m,"HeistWall without the rule"),z("0.5",m))))
need("ratio",f"{z('0.5','127')['against_rival'][0]:.2f} times less"); need("evidence alone",f"by {B['main']['0.5']['ratio'][0]:.2f} times"); need("short late",f"{100*z('0.5','127')['quiet_late_unvouched'][0]:.1f} percent of their payments"); c=J("real_czech.json")
need("short czech",f"{100*c['funded share']:.1f} percent of the value"); need("short count",f"{c['payments counted']:,} payments to other banks, worth {c['money sent']/1e6:.0f} million crowns"); need("short accounts",f"{c['accounts ever paid from another bank']:,} of {c['accounts with transfers']:,} accounts"); need("short cash",f"{100*c['cash, part of all money in']:.0f} percent of the money that came in was cash"); need("releases",f"{int(x_rel):,} releases")
print("everything matches" if not bad else f"{bad} to look at"); sys.exit(bad>0)
