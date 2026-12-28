"""Which customers need a key? Real Czech records, see research/18-who-needs-a-key-plan.md.  python bench/real_keys.py trans.asc   Writes results/real_keys.json, totals only."""
import collections, csv, datetime, json, pathlib, random, sys
R=pathlib.Path(__file__).resolve().parent.parent; IN,OUT="PREVOD Z UCTU","PREVOD NA UCET"; CUT=datetime.date(1997,1,1); rows=[]
for t in csv.DictReader(open(sys.argv[1],encoding="latin-1"),delimiter=";"):
    x=round(float(t["amount"])*100); op=t["operation"].strip(); d=t["date"]
    if op in(IN,OUT) and x: rows.append((datetime.date(1900+int(d[:2]),int(d[2:4]),int(d[4:])),op==OUT,t["account_id"],x))
rows.sort(key=lambda r:(r[0],r[1])); DAY0=rows[0][0]
bal,old,per=collections.Counter(),collections.Counter(),{}; past,fund,sent=collections.Counter(),collections.Counter(),collections.Counter()
for d,o,a,x in rows:                       # the gate's rule, vouched money goes out of date after 45 to 90 days
    p=(d-DAY0).days//45; gone=p-per.get(a,p)
    if gone: bal[a]=old[a]=bal[a]-old[a] if gone==1 else 0
    per[a]=p
    if not o: bal[a]+=x; continue
    c=min(x,bal[a]); old[a]-=min(c,old[a]); bal[a]-=c
    if d<CUT: past[a]+=c
    else: fund[a]+=c; sent[a]+=x
A=sorted(sent); total=sum(sent.values()); full=sum(fund.values())/total; rng=random.Random(1)
share=lambda S:sum(fund[a] for a in S)/total
order=sorted(A,key=lambda a:(-past[a],rng.random())); res={"accounts that send in the test years":len(A),"of them with vouchable money":sum(fund[a]>0 for a in A),"share if everyone has a key":full,"keys":{}}
for q in(10,20,30,50,75,100):
    n=round(len(A)*q/100); res["keys"][str(q)]={"chance":sum(share(rng.sample(A,n)) for _ in range(20))/20,"invited":share(order[:n])}
k=res["keys"]; res["tests"]={"K1":k["30"]["invited"]/full,"K1 held":k["30"]["invited"]>=.75*full,"K2":k["30"]["invited"]/k["30"]["chance"],"K2 held":k["30"]["invited"]>=1.5*k["30"]["chance"],"K3 held":all(k[a][m]<=k[b][m]+1e-12 for m in("chance","invited") for a,b in zip("10 20 30 50 75".split(),"20 30 50 75 100".split()))}
json.dump(res,open(R/"results/real_keys.json","w"),indent=1); print(json.dumps(res,indent=1))
