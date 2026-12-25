"""Runs a few seeds again and compares them, digit for digit, with the stored results. python bench/check_repeat.py"""
import csv, gzip, json, pathlib, subprocess, sys, tempfile
sys.path.insert(0,str(pathlib.Path(__file__).parent)); from run import sim, ROOT, COL
b=tempfile.mktemp(); subprocess.run(["gcc","-O3","-march=native","-w","-o",b,str(ROOT/"bench/sim/sim.c"),"-lm"],check=True); J=json.load(open(ROOT/"results/bench_main.json"))
old={(r["target"],r["method"],r["seed"],r["attack"]):r for r in csv.DictReader(gzip.open(ROOT/"results/bench_main.csv.gz","rt"))}; n=bad=0
for q in("0","0.5","0.9"):
    for seed in(2001,2017):
        for r in sim(b,seed,J["settings"][q],J["settings"][q],[(m,*c,-1) for m,c in J["chosen"][q].items() if m in("heistwall","netflow_limit")]):
            n+=1; o=old[(q,r["method"],r["seed"],r["attack"])]; bad+=any(o[k]!=r[k] for k in COL)
print(f"{n-bad} of {n} runs repeat exactly"); sys.exit(bad>0)
