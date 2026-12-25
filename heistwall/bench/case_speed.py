"""Reported heist figures turned into rates and shares. Rs crore."""
import json
o={"cosmos_2018":{"loss":80.5,"transactions":14849,"hours":2.0,"avg_rs":round(80.5e7/14849),"rs_crore_per_min":round(80.5/120,2)},
"bhavnagar_2026":{"loss":7.3491682,"transactions":1170,"mule_accounts":127,"avg_rs":round(7.3491682e7/1170),"frozen":2.04,"frozen_share":round(2.04/7.3491682,3)},
"note":"Cosmos: 'just over two hours', so the per-minute rate is an upper estimate. Average hides spread."}
json.dump(o,open("results/case_speed.json","w"),indent=1); print(json.dumps(o,indent=1))
