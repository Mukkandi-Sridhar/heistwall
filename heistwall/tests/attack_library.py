"""Attacks on the real library. Each prints what happened. These are findings, not tests, so a break does not stop the script."""
import json,pathlib,sys,time
R=pathlib.Path(__file__).resolve().parent; sys.path[:0]=[str(R),str(R.parent/"src")]; from helpers import *
out={}
def say(n,**k): out[n]=k; print(n,k)
T,H=key(1),key(2); far=("B","sink")

w=World(cap=(100,100)); got=0   # without the journal; test_repairs.py shows the same with it
for restart in range(5):                      # the gate forgets how much allowance was used
    d=[w.pay(("A","x"),far,100),w.enrol("A","t",T) if w.g.key_count[("A","t")]==0 else None,w.pay(("A","t"),far,100,T)]
    got+=sum(z.order.amount for z in (d[0],d[2]) if z.status.value=="released"); w=World(cap=(100,100))
say("restart_forgets",allowance=200,restarts=4,stolen=got,broken=got>200)

w=World(cap=(100,100)); w.enrol("A","t",T); w.g.arrive("A","t",5000,"wire1")  # then the sender's bank takes the money back
d=w.pay(("A","t"),far,5000,T); say("arrival_taken_back",paid_out_as_vouched=d.vouched,can_the_network_undo_an_arrival=hasattr(w.g,"take_back"),broken=d.status.value=="released")

w=World(cap=(100,100)); w.enrol("A","mule",H); w.g.arrive("A","mule",3000,"salaries")   # mule spent it all by cash machine and card, which this gate never sees
d=w.pay(("A","mule"),far,3000,H); say("old_vouched_money",real_balance=0,paid_out=d.vouched,broken=d.status.value=="released")

w=World(cap=(1000,1000),refill=(100,100)); w.enrol("A","t",T); w.enrol("A","honest",H)
for i in range(5000): w.pay(("A","t"),far,10,T)
d=w.pay(("A","honest"),far,10,H); hours=0
while d.status.value=="waiting" and hours<120: hours+=1; w.g.tick(hours*3_600_000)
say("one_account_floods_signed_lane",honest_hours_waiting=hours,final=d.status.value,broken=hours>1)

w=World(cap=(100,100)); w.enrol("A","t",T); dup=0; w.g.arrive("A","t",50,"r")
try: w.g.arrive("A","t",50,"r"); dup=1
except ValueError: pass
say("same_arrival_twice",counted_twice=bool(dup),broken=bool(dup))

w=World(cap=(100,100)); w.enrol("A","v",H); w.fund("A","v",500); w.enrol("A","v",T); d=w.pay(("A","v"),far,500,T)   # bank swaps the customer's key
say("swap_a_key",taken_from_past_money=d.vouched,broken=d.vouched>0); w.fund("A","v",500)
say("swap_a_key_then_payday",taken_from_new_money=d.vouched,status=d.status.value,broken=d.status.value=="released")

w=World(cap=(100,100)); n=sum(w.pay(("A",f"x{i}"),far,101).status.value=="needs_approval" for i in range(10000))
say("flood_the_approver",requests_made=n,broken=True)

w=World(cap=(1000,1000)); t=time.perf_counter()
for i in range(50000): w.pay(("A",f"x{i%99}"),far,10)
say("huge_queue",waiting=w.g.waiting("A"),ms_per_submit=round((time.perf_counter()-t)/50000*1000,4),log_lines=len(w.g.log),broken=False)
t=time.perf_counter(); w.g.tick(FAR+FAR//2); say("mass_expiry",one_tick_ms=round((time.perf_counter()-t)*1000,1),broken=(time.perf_counter()-t)>.1)
json.dump(out,open(pathlib.Path(__file__).resolve().parent.parent/"results/attack_us_library.json","w"),indent=1)
