"""Rank problems. Scores (1-5) are our own judgement from the evidence in research/02-problems.md.
The point of this script is to see whether the ranking survives other people's weights."""
import json, numpy as np
C=["harm","evidence","gap_in_todays_tools","testable_tonight","small_team_can_deploy"]
P={"P1 false origin: valid-looking payments nobody ordered or funded":[4,5,5,5,4],
"P2 blunt or slow stopping":[4,4,4,5,4],
"P3 one provider holds many banks' keys":[5,5,4,4,2],
"P4 AI agents going past their authority":[4,4,3,4,4],
"P5 record-by-record data theft through partner APIs":[3,5,2,4,4],
"P6 fixes too slow or not announced":[4,5,2,2,3],
"P7 people tricked into paying (scams)":[5,5,3,2,3],
"P8 not enough responders":[4,4,3,1,2]}
X=np.array(list(P.values()),float); r=np.random.default_rng(7); W=r.dirichlet(np.ones(5),100000)
# also shake every score by -1, 0 or +1
S=np.stack([np.clip(X+r.integers(-1,2,X.shape),1,5) for _ in range(2000)])
top=(W@X.T).argmax(1); t2=np.concatenate([(W[i*50:(i+1)*50]@S[i].T).argmax(1) for i in range(2000)])
rk=np.array([(-(W@X.T)).argsort(1).argsort(1)[:,j]<3 for j in range(len(P))]).mean(1)
out={k:{"mean":round(X[i].mean(),2),"first_any_weights":round(float((top==i).mean()),3),
 "first_weights_and_scores_shaken":round(float((t2==i).mean()),3),"top3_any_weights":round(float(rk[i]),3)} for i,k in enumerate(P)}
json.dump({"criteria":C,"scores":P,"result":out},open("results/problem_ranking.json","w"),indent=1)
for k,v in out.items(): print(k,v)
