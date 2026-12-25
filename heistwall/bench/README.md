# Benchmark

    python bench/run.py            # full run, writes results/bench_main.csv and .json
    python bench/run.py --smoke    # a minute, checks that everything works. Never quote its numbers

Needs gcc, numpy and Python 3.10 or later. To add your own defence, add a case to `submit`, `pump` and `setup` in `sim/sim.c` and a line to `GRID` in `run.py`.

## The made-up bank
10,000 customers for 14 weeks, about 35,000 payments a week. Pay varies between people. About 65 percent are paid monthly on a shared payday, the rest get irregular income. Some income arrives through the
payment network, where it can be seen; the rest is cash or loans. Fifteen percent of payments stay inside the bank. Weekdays are busy, nights and weekends quiet. Nobody spends money they do not have.
The vouched share is not typed in. It comes out of how many customers have keys and how many are paid through the network. We set those two equal and search for the wanted share.

## The thief
Owns the bank's systems and 50 accounts of their own, with keys. Knows every rule and limit. Theft lasts 48 hours, then it is found and unsent stolen payments are cancelled. 55 strategies: two starting times (Saturday
1 AM, Monday 10 AM), two sources (own accounts signed, any customer unsigned), three sizes (ordinary, tiny, just under the limit), three speeds (flood, normal pace, quarter pace following the bank's daily rhythm),
and one that also cycles the thief's own real money in and out. Stolen payments go first in each minute, which favours the thief. Each method is scored on the strategy that hurts it most.

## Receivers (run 13)
Off unless a configuration has two more numbers: a person's limit in average payments and its weekly refill. `run3.py` uses them. Half of the outside payments go to 300 approved billers, the rest to 20,000 people. `MULES` is how many receiving accounts the thief has, 0 for no limit.

## The rivals
Limit on all money out; net limit (money in makes room for money out); cap per payment; limit per account based on its history; one-hour delay where half of stolen delayed payments are caught. Large payments wait for a person
outside the bank, two hours on average, who never approves theft. Every method is tuned on separate seeds: the lowest worst-case loss with at most 1 percent of quiet payments more than an hour late. For HeistWall the 1 percent
is counted over unvouched payments only, which is the harder test.

## What this does not show
- No real bank data. The shapes are plausible, not measured. The vouched share of a real bank is unknown.
- Limits are learned from four clean weeks. A thief who poisons those weeks is a run 9 question.
- One guarded bank at a time. Several hostile banks are covered by the proof and small-world search only.
- The outside approver is perfect. Keys are never stolen from customers.
