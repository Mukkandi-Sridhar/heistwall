# Run 10: after the repairs
Script bench/run2.py, results in results/bench_repaired.json and speed_repaired.json. Same 30 test seeds as the first table. The thief may now open as many fake accounts as they like. Loss is in hours of normal payment flow over a two-day theft.

## Main table again
| Vouched | Loss | Against the best rival | Unvouched payments late in quiet weeks |
|---|---|---|---|
| 0% | 54.2 | 0.91 [0.86, 0.96] | 0.60% |
| 10% | 48.4 | 1.08 [1.08, 1.08] | 0.73% |
| 25% | 41.5 | 1.26 [1.25, 1.26] | 0.65% |
| 35% | 35.7 | 1.47 [1.46, 1.47] | 0.90% |
| 40% | 33.3 | 1.57 [1.56, 1.58] | 0.88% |
| 45% | 30.6 | 1.71 [1.70, 1.71] | 0.83% |
| 50% | 28.4 | 1.84 [1.83, 1.85] | 0.77% |
| 75% | 15.9 | 3.28 [3.24, 3.32] | 0.64% |
| 90% | 7.7 | 6.81 [6.62, 7.02] | 1.29% |
| 97% | 4.1 | 12.71 [11.87, 13.69] | 1.80% |

No bound violations. T2 still fails (1.83 against above 2). T5 still fails (1.29 percent against 1 at 90 percent vouched). T3 passes. Nothing got better, which is right: the repairs close holes, they do not add protection.
The extra points at 35, 40 and 45 percent have no net limit runs, so they are compared with the plain limit, the best rival at every share from 10 percent up.
**Where it stops being worth it:** below roughly 37 percent vouched the advantage is under 1.5 times.

## A more careful setting (tried after seeing T5 fail, so not a pass)
Tuning to 0.3 percent late instead of 1: at 90 percent vouched, 0.67 percent late and 6.16 times better instead of 6.81. At 50 percent, 0.43 percent and 1.71 times. A bank would sensibly choose this.

## What each part does (50 percent vouched)
| Taken out | Loss | Note |
|---|---|---|
| nothing | 28.4 | |
| funding check: any signature is enough | 960 | everything the thief tries |
| signature check: any funded account is enough | 510 | the thief spends other people's money |
| second lane | 28.4 | same loss, but 99 percent of signed unfunded honest payments late in an unsigned flood, against 0.4 |
| turns | 28.4 | no difference against fake accounts |

So signature and funding are both needed. Lanes protect service, not money. Turns earn nothing against this thief.

## A stronger rival, and where it wins
Plain limit plus a limit per account: 54.9, no better than the plain limit alone, because the thief spreads over thousands of accounts. Its quiet lateness was 1.18 percent, slightly over the target.
But if the thief has only 50 accounts and does not touch other customers, that rival is better than ours: it loses 1.3 hours, HeistWall 5.0 at 50 percent vouched and 3.2 at 90. The Bhavnagar theft reportedly used four accounts. A real bank should run both. HeistWall is for the thief who adapts.

## What the repairs cost honest customers
- Waiting a week after an unapproved key change: if 5 percent of customers a month do this, the vouched share falls from 50.1 to 48.8 and from 90.3 to 88.1. At 20 percent a month, 45.4 and 82.1.
- Vouched money that lasts 30 days: share 50.1 to 49.8 and 90.3 to 89.9, small. 21 days hurts and 15 days is far too short for people paid monthly: 9.5 and 30 percent of unvouched payments late.
- The library default is 45 days. It showed no cost here, **but this proves little**: no expiry falls inside our four test weeks, and our customers do not save. Savers would lose vouched money.

## Size
Loss is the same from 1,000 to 30,000 customers (28.4 to 28.5 at 50 percent). Service is not: with the settings of a large bank, a bank with 1,000 customers has 15.7 percent of unvouched payments late. Tuned for itself, both methods give more away:
HeistWall 36.3 against 60.1 for the plain limit at 50 percent (1.65 times), and 10.0 against 60.1 at 90 (6.0 times, 1.84 percent late). Small banks are the ones being robbed, so this matters.

## Speed, real signatures, one core
Median 0.14 ms, 99th percentile 0.20, 8,076 a second with 100,000 accounts. With every payment written safely to disk first: 0.30, 0.54 and 3,264. Longest single call 22.9 ms. T6 passes either way. Restart replayed 220,001 inputs in 4.9 seconds and reached the same state.

## Proof
Extended to money that does not count yet, is taken back, or goes out of date. All pass. The solver also confirms that money taken back *after* it counted breaks the bound, so the rule "final money only" is needed.
