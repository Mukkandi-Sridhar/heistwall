"""How much of a real bank's outgoing money could be vouched for? The PKDD'99 Czech bank records, 1993 to 1998, as if every customer had a key.
    python bench/real_czech.py trans.asc
Get trans.asc from https://github.com/jlacko/berka-dataset (69 MB). It states no licence, so the data is not in this repository. Writes results/real_czech.json, totals only."""
import collections, csv, datetime, hashlib, json, pathlib, sys
from heistwall.measure import measure
R=pathlib.Path(__file__).resolve().parent.parent; path=pathlib.Path(sys.argv[1])
IN,OUT="PREVOD Z UCTU","PREVOD NA UCET"     # collected from another bank, sent to another bank
flows,money=collections.Counter(),[]
for t in csv.DictReader(open(path,encoding="latin-1"),delimiter=";"):
    x=round(float(t["amount"])*100); op=t["operation"].strip(); d=t["date"]; day=datetime.date(1900+int(d[:2]),int(d[2:4]),int(d[4:]))
    flows[("in " if t["type"].strip()=="PRIJEM" else "out ")+(op or "none")]+=x
    if op in(IN,OUT) and x: money.append((day,op==OUT,t["account_id"],x))
def share(key,life=45,since=None):          # key: day, then arrivals first (False) or payments first
    rows=({"time":d.isoformat()+"T00:00:00","account":a,"direction":"out" if o else "in","amount":f"{x/100:.2f}"} for d,o,a,x in sorted(money,key=key) if since is None or d>=since)
    return measure(rows,life_days=life)
first=lambda m:(m[0],m[1]); late=lambda m:(m[0],not m[1]); base=share(first)
got={a for d,o,a,x in money if not o}; sent=collections.Counter()
for d,o,a,x in money:
    if o: sent[a in got]+=x
# a second count that shares no code with measure(): no expiry, one running balance per account
bal=collections.Counter(); f=n=0
for d,o,a,x in sorted(money,key=first):
    if o: c=min(x,bal[a]); bal[a]-=c; f+=c; n+=x
    else: bal[a]+=x
allin=sum(v for k,v in flows.items() if k.startswith("in ")); allout=sum(v for k,v in flows.items() if k.startswith("out "))
res={"file sha256":hashlib.sha256(path.read_bytes()).hexdigest(),"accounts with transfers":len({a for _,_,a,_ in money}),"payments counted":base["payments counted"],"money sent":base["money sent"],
 "funded share":base["funded share"],"funded share, 90 day life":share(first,90)["funded share"],"funded share, payments before arrivals on the same day":share(late)["funded share"],
 "funded share, 1998 only":share(first,since=datetime.date(1998,1,1))["funded share"],"funded share, second count without expiry":f/n,
 "accounts ever paid from another bank":len(got),"their part of money sent":sent[True]/sum(sent.values()),
 "transfers to other banks, part of all money out":flows["out "+OUT]/allout,"cash, part of all money in":flows["in VKLAD"]/allin,"cash, part of all money out":(flows["out VYBER"]+flows["out none"])/allout}
json.dump(res,open(R/"results/real_czech.json","w"),indent=1); [print(f"{k}: {v if not isinstance(v,float) else round(v,4)}") for k,v in res.items()]; print({k:round(v/100/1e6,1) for k,v in flows.items()})
