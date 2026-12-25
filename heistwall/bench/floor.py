"""The least any gate must risk, for this traffic. If honest unvouched payments leave on time, a thief with the same evidence can take the same amount.
So the floor is the honest unvouched flow over the two days from Monday 10 AM, in hours of average flow. Uses the traffic shape in bench/sim/sim.c."""
import json, pathlib
R=pathlib.Path(__file__).resolve().parent.parent
def level(h): d,x=(h//24)%7,h%24; return (.35 if d>=5 else 1)*(1 if 9<=x<18 else .35 if 6<=x<23 else .04)
mean=sum(level(h) for h in range(168))/168; two=sum(level(h) for h in range(10,58))/mean
J=json.load(open(R/"results/bench_repaired.json")); D=J["main"]; out={"hours_of_flow_in_window":round(two,2)}
for q in sorted(J["guarantee"],key=float): u=1-D[q]["share"]; out[q]={"floor":round(two*u,1),"guaranteed":round(J["guarantee"][q]["bound"][0],1),"measured":round(D[q]["loss"][0],1)}
json.dump(out,open(R/"results/floor.json","w"),indent=1); print(out)
