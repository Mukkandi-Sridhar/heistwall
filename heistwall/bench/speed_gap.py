"""Simple arithmetic on reported figures. Not a simulation."""
import json, math
hours=72.0   # press-reported window, 1-3 Nov 2026
out={"note":"averages over a press-reported 3-day window; real flow was surely uneven"}
for name,loss in (("bank_filing_100m",100.0),("prosecutor_unconfirmed_220m",220.0)):
    r=loss/hours
    out[name]={"eur_m_per_hour":round(r,2),
      "lost_before_response_eur_m":{f"{m}min":round(r*m/60,3) for m in (1,13,60,240)}}
g=457/42
out["crowdstrike"]={"sep_to_nov_factor":round(g,2),"doubling_days_if_exponential":round(61*math.log(2)/math.log(g),1),
  "caution":"three points from one vendor; descriptive only"}
json.dump(out,open("results/speed_gap.json","w"),indent=1); print(json.dumps(out,indent=1))
