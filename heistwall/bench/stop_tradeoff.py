"""When is an automatic full cut-off worth it? All inputs are ASSUMED and swept, not measured.
Loss avoided per attack   = rate * (t_human - t_auto)
Cost per false cut-off    = blocked_value_per_hour * outage_h * harm_fraction * scope
Break-even false cut-offs per real attack = avoided / cost. Checked by a seeded Monte Carlo."""
import json, itertools, numpy as np
rng=np.random.default_rng(1); rows=[]
for rate,t_h,blocked,harm,scope in itertools.product((1.39,3.06),(1.,4.),(5.,50.),(0.01,0.05),(1.0,0.1,0.01)):
    t_a,out=1/60,2.0
    avoided=rate*(t_h-t_a); cost=blocked*out*harm*scope; be=avoided/cost
    n=200000; a=rng.exponential(t_h,n); mc=(rate*np.maximum(a-t_a,0)).mean()/cost
    rows.append(dict(rate=rate,t_human_h=t_h,blocked_m_per_h=blocked,harm=harm,scope=scope,
                     breakeven_false_per_attack=round(be,2),breakeven_if_response_time_random=round(mc,2)))
json.dump(rows,open("results/stop_tradeoff.json","w"),indent=1)
for s in (1.0,.1,.01):
    v=[r["breakeven_false_per_attack"] for r in rows if r["scope"]==s]
    print(f"scope {s}: tolerable false cut-offs per real attack: min {min(v)}, median {np.median(v):.1f}, max {max(v)}")
