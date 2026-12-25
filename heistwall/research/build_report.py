"""Builds the detailed report from the notes: python research/build_report.py. Needs pandoc and tectonic."""
import csv, json, pathlib, re, subprocess
H=pathlib.Path(__file__).resolve().parent; R=H.parent; rd=lambda n:(H/n).read_text()
src=[l for l in (R/"SOURCES.md").read_text().splitlines() if re.match(r"\| \d+ \|",l)]; S=[[c.strip() for c in l.strip().strip("|").split("|")] for l in src]
links={}
for n,url,what,how,*c in S:
    for k in re.findall(r"\d+",(c[0] if c else "").replace("claim","")):
        if c and not re.search(r"P\d|cases|prior|closest|rival",c[0].split(",")[0]) or "claim "+k in (c[0] if c else ""): links.setdefault(k,[]).append(n)
def part(text,a,b=None): i=text.index(a); j=text.index(b,i+1) if b else len(text); return text[i:j].strip()
def widths(table,w):      # pandoc reads relative column widths from the dashes
    L=table.splitlines(); L[1]="|"+"|".join("-"*x for x in w)+"|"; return "\n".join(L)
def grab(text,head): i=text.index(head); m=re.match(r"(\|.*\n?)+",text[i:]); return m.group(0).strip()
fc=rd("01-factcheck.md"); T=grab(fc,"| # | Transcript claim").splitlines(); out=[T[0]+" Links |",T[1]]
for l in T[2:]: k=l.split("|")[1].strip(); out.append(l+" "+", ".join(f"[{n}]" for n in links.get(k,[]))+" |")
fact=widths("\n".join(out),(4,30,14,7,42,12))
pr=rd("02-problems.md"); cases=widths(grab(pr,"| Case | How"),(16,30,24,20,16)); ranks=widths(grab(pr,"| Rank |"),(6,28,20,48)); ideas=widths(grab(rd("04-ideas.md"),"| # | Idea"),(4,34,44,24))
prior=widths(grab(rd("03-prior-art.md"),"| Existing work"),(26,16,16,18,16,14,14)); br=widths(grab(rd("09-breaks.md"),"| # | Attack").replace("Planned fix (run 10)","Fix"),(5,30,44,32))
J=json.load(open(R/"results/bench_repaired.json")); M=json.load(open(R/"results/bench_main.json")); F=json.load(open(R/"results/floor.json")); SP=json.load(open(R/"results/speed_repaired.json")); AT=json.load(open(R/"results/attack_us_sim.json"))
def tab(head,rows,w): return "\n".join(["| "+" | ".join(head)+" |","|"+"|".join("-"*x for x in w)+"|"]+["| "+" | ".join(str(c) for c in r)+" |" for r in rows])
h1=lambda t:f"{t[0]:.1f} [{t[1]:.1f}, {t[2]:.1f}]"; g2=lambda t:f"{t[0]:.2f} [{t[1]:.2f}, {t[2]:.2f}]"; pc=lambda x,d=2:f"{100*x:.{d}f}%"; Q=["0","0.1","0.25","0.5","0.75","0.9","0.97"]; QA=sorted(J["main"],key=float); per=lambda q:f"{round(100*float(q))}%"
cfg=lambda c:f"{c[0]}, {c[1]}, {c[2]}"
new={}
new["FLOOR"]=tab(["Vouched share","Floor for prompt service","Our promise","Worst theft measured"],[[per(q),F[q]["floor"],F[q]["guaranteed"],F[q]["measured"]] for q in Q],(18,24,20,24))
new["SPEED"]=tab(["Setup","Accounts","Typical (median)","99 of 100 under","Per second"],[[n,f"{v['accounts']:,}",f"{v['median_ms']} ms",f"{v['p99_ms']} ms",f"{v['per_second']:,}"] for n,v in SP.items() if isinstance(v,dict)],(38,14,18,18,14))
c0=M["chosen"]["0"]; new["RIVALS"]=tab(["Method","How it works","Chosen setting"],[
 ["Limit on all outflow","one allowance for everything",f"refill {c0['outflow_limit'][0]} times normal flow, size {c0['outflow_limit'][1]} hours, large above {c0['outflow_limit'][2]} average payments"],
 ["Net limit","arriving money makes room for leaving money","chosen again for each vouched share, for example "+"; ".join(f"{per(q)}: {cfg(M['chosen'][q]['netflow_limit'])}" for q in("0","0.5","0.9"))+" (refill, hours, large)"],
 ["Cap per payment","larger payments need a person",f"above {c0['payment_cap'][1]} average payments"],
 ["Limit per account","based on the account's own history",f"refill {c0['account_limit'][0]} times, size {c0['account_limit'][1]} weeks of its normal sending"],
 ["One-hour delay","larger payments wait an hour, half the stolen ones are caught","payments above a fifth of the average wait"],
 ["Two limits joined","a payment must pass the account limit and then the shared limit","shared part "+cfg(J["combined"]["any"]["setting"])+", account part as above"],
 ["HeistWall","this design","; ".join(f"{per(q)}: {cfg(J['main'][q]['setting'])}" for q in("0","0.5","0.9"))+" (refill, hours, large)"]],(20,34,46))
new["MAIN"]=tab(["Vouched","HeistWall","Plain limit","Net limit","Gain over the best rival","Unvouched late in quiet weeks"],[[per(q),h1(J["main"][q]["loss"]),h1(M["points"]["0"]["outflow_limit"]["loss"]),h1(M["points"][q]["netflow_limit"]["loss"]) if q in M["points"] else "not run",g2(J["main"][q]["ratio"]),pc(J["main"][q]["quiet_late_unvouched"][0])] for q in QA],(11,22,22,24,24,18))
st=list(csv.DictReader(open(R/"results/strategies.csv")))
name=lambda r:"own money moved in circles as well" if r["size"].startswith("moves") else r["size"]
new["STRATEGIES"]=tab(["Start","Uses","Pace","Plain limit","HeistWall, 50%","HeistWall, 90%"],[[s0,u,p]+[f"{max(float(r[k]) for r in st if r['start']==s0 and r['from']==u and r['pace']==p and not r['size'].startswith('moves')):.1f}" for k in("plain","hw50","hw90")] for s0 in("Mon 10 AM","Sat 1 AM") for u in("both","any customer","own accounts") for p in("flood","normal pace","quarter pace")],(14,18,16,14,16,16))+"\n\nThe size of the stolen payments made almost no difference, so this table shows the worst of the three sizes. All 55 rows are in Appendix E."
new["STRATALL"]=tab(["#","Start","Uses","Size","Pace","Plain limit","50%","90%"],[[r["attack"],r["start"],r["from"],name(r),r["pace"],r["plain"],r["hw50"],r["hw90"]] for r in st],(5,14,16,24,16,12,9,9))
new["STRATFIG"]="![Loss by thief strategy, starting Monday. Lower is better.](../paper/figures/strategies.png){width=100%}"
W=J["waits"]; k3=("vouched over 1 minute","signed, not funded","unsigned","all honest"); new["WAITS"]=tab(["Honest payments over an hour late","Vouched (over 1 minute)","Signed, not funded","Unsigned","All honest"],[[("At "+per(n.split()[0])+", "+n.split(" ",1)[1])]+[pc(W[n][k][0],1) for k in k3] for n in W if n!="plain limit"]+[["Plain limit","","","",pc(W["plain limit"]["all honest"][0],1)]],(38,18,18,14,14))
new["TIME"]=tab(["Days unnoticed","Plain limit","HeistWall, 50%","HeistWall, 90%"],[[d]+[f"{J['time'][f'{k} {d}']['loss'][0]:.0f}" for k in("plain","0.5","0.9")] for d in(1,2,3,4,7,10,13)],(18,18,20,20))
new["PARTS"]=tab(["Removed","Loss","Signed unfunded payments late in an unsigned flood"],[[n,h1(v["loss"]),pc(v["signed_unfunded_late_in_unsigned_flood"],1)] for n,v in J["without"].items()],(46,24,34))
FA=J["few_accounts"]; new["FEW"]=tab(["A thief with 50 accounts only","Loss"],[["Plain limit joined with a limit per account",h1(FA["outflow_and_account"]["loss"])],["HeistWall, 50% vouched",h1(FA["HeistWall 0.5"]["loss"])],["HeistWall, 90% vouched",h1(FA["HeistWall 0.9"]["loss"])]],(50,24))
new["SIZE"]=tab(["Bank","Vouched","Loss","Unvouched late in quiet weeks"],[[n.split(",")[0],per(n.split(", ")[1]),h1(v["loss"]),pc(v["quiet_late_unvouched"][0],1)] for n,v in J["size"].items()],(24,12,26,28))
SM=J["small"]; new["SMALL"]=tab(["1,000 customers, own settings","Plain limit","HeistWall","Gain","Unvouched late"],[[per(q)+" vouched",h1(SM[f"1000 customers, {q}, plain limit"]["loss"]),h1(SM[f"1000 customers, {q}, HeistWall"]["loss"]),g2(SM[f"1000 customers, {q}, HeistWall"]["ratio"]),pc(SM[f"1000 customers, {q}, HeistWall"]["quiet_late_unvouched"][0],1)] for q in("0.5","0.9")],(26,24,24,24,16))
new["STRICT"]=tab(["Vouched","Loss","Gain","Unvouched late, careful setting","Unvouched late, main setting"],[[per(q),h1(v["loss"]),g2(v["ratio"]),pc(v["quiet_late_unvouched"][0]),pc(J["main"][q]["quiet_late_unvouched"][0])] for q,v in J["stricter_tuning"].items()],(12,24,24,24,24))
new["AGAIN"]=tab(["Vouched","Gain over the plain limit, first 30 banks","Same, 30 unused banks"],[[per(q),g2(J["main"][q]["against_outflow"]),g2(v["ratio"])] for q,v in J["again"].items()],(12,36,30))
TR=J["traffic"]; tn=[k[:-5] for k in TR if k.endswith("0.5")]; new["TRAFFIC"]=tab(["Traffic","Gain at about 50%","Gain at about 90%"],[[n,g2(TR[n+", 0.5"]["ratio"]),g2(TR[n+", 0.9"]["ratio"])] for n in tn],(38,28,28))
new["COST"]=tab(["What changes","Vouched share, 50% bank","Unvouched late","Vouched share, 90% bank","Unvouched late"],[[n,pc(J["cost"]["0.5 "+n]["share"][0],1),pc(J["cost"]["0.5 "+n]["quiet_late_unvouched"][0],1),pc(J["cost"]["0.9 "+n]["share"][0],1),pc(J["cost"]["0.9 "+n]["quiet_late_unvouched"][0],1)] for n in [k[4:] for k in J["cost"] if k.startswith("0.5 ")]],(44,16,14,16,14))
X=AT["taking_turns"]; new["FAKES"]=tab(["At 50 percent vouched","Worst loss","Signed unfunded payments late in a flood"],[[k[4:],h1(v["loss"]),pc(v["signed_unfunded_late_flood"][0],0)] for k,v in X.items() if k.startswith("0.5")],(50,24,30))
new["ENROL"]=tab(["Customers without a key for whom the bank registers its own","Average loss","Worst single bank"],[[pc(float(k),0),h1(v["loss"]),f"{v['worst_seed']:.1f}"] for k,v in AT["hostile_enrolment"].items()],(48,26,20))
body=(H/"report_body.md").read_text()
for k,v in dict(new,FACT=fact,CASES=cases,RANKS=ranks,IDEAS=ideas,PRIOR=prior,BREAKS=br,CORRECTIONS=part(fc,"1. **C-Edge","## Claim by claim"),UNKNOWN=part(fc,"## What we do not know","## What the numbers").split("\n",1)[1],
    SOURCES="\n".join(f"{n}. {w}. <{u}> ({h})" for n,u,w,h,*_ in S)).items():
    assert "{{"+k+"}}" in body,k; body=body.replace("{{"+k+"}}",v)
assert "{{" not in body; (H/"REPORT.md").write_text(re.sub(r"\\newpage\n\n","",re.sub(r"^---.*?---\n","",body,count=1,flags=re.S)))
(H/"_r.md").write_text(body)
subprocess.run(["pandoc","_r.md","-o","REPORT.pdf","--pdf-engine=tectonic","--toc","--toc-depth=1","-V","colorlinks=true","-V","linkcolor=black","-V","urlcolor=[HTML]{0B5FA5}"],cwd=H,check=True); (H/"_r.md").unlink(); print("built")
