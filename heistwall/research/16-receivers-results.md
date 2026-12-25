# Runs 13 to 15: results of the limit per receiver
25 December 2026. The plans are in files 13, 14 and 15 (plan 13 named another file for its results; that number was then used for a plan). Raw numbers: results/receivers.json. All traffic is invented. Loss is in hours of the bank's normal flow, two-day theft, worst of 55 strategies, 30 unused banks per number.

## Main table (library rules, both methods tuned to 1 percent of all payments late, seeds 8001-8030)
| Receivers the thief has | Plain limit | Plain limit + receiver rule | HeistWall 50% | HeistWall 50% + rule | HeistWall 90% + rule |
|---|---|---|---|---|---|
| 10 | 52.3 | 0.5 | 28.4 | **0.3** | **0.2** |
| 50 | 52.3 | 2.5 | 28.4 | **1.7** | **1.1** |
| 127 | 52.3 | 6.3 | 28.4 | **4.4** | **2.8** |
| 300 | 52.3 | 14.0 | 28.4 | **10.0** | **5.6** |
| 1000 | 52.3 | 40.4 | 28.4 | **26.9** | **7.0** |
| 3000 | 52.3 | 52.8 | 28.4 | **28.0** | **7.0** |
| no limit | 52.3 | 52.8 | 28.4 | **28.0** | **7.0** |

Against the rival with the same rule, 127 receivers: 1.44 [1.44, 1.44] at 50 percent vouched, 2.25 [2.25, 2.25] at 90. Bound violations: 0 in 249,450 attack runs.

## Every test
| Test | Asked | Got | |
|---|---|---|---|
| R1 | bound holds | no violation | held |
| R2 | 127 receivers: at most half the loss without the rule | 7.9 against 28.6 | held |
| R3 | unlimited receivers: at most 5% worse | 28.61 against 28.58 | held |
| R4 | quiet weeks: at most 1% of unvouched payments late, at 50 and 90 | 0.93%, 1.29% | **failed** at 90 |
| R5 | flood of both lanes: at most 10% of honest payments without evidence late | 80% and 99% | **failed** |
| R6 | beat the rival with the same rule by 1.5 | 0.79 [0.79, 0.79] | **failed**, as predicted |
| F1 | bound holds | no violation | held |
| F2 | turns between receivers: at most 10% late in the worst flood | 100% | **failed** |
| F3 | loss at most 5% above run 13 | ratios 1.04 and 0.99 (above 1 is better) | held |
| F4 | quiet weeks at 50: at most 1% | 1.14% | **failed** |
| F5 | same target: no worse than the rival | 1.48 [1.46, 1.50] | held |
| H1 | service setting: loss at most 8.5 with 127 | 8.01 | held |
| H2 | unlimited: below the plain limit | 45.2 against 52.3 | held |
| H3 | quiet weeks: at most 1% | 0.70% | held |
| H4 | worst flood: at most half late in each lane | 50.8% signed, 49.4% unsigned | **failed**, narrowly |
| H5 | F5 again with the library's rules | 1.44 [1.44, 1.44], 0.81% of all late | held |

## What gets round it (run 13 setting and service setting, 50 percent vouched)
| | Loss | Honest payments late in the worst flood |
|---|---|---|
| run 13 setting: thief buys from the 10 most popular approved billers | 28.5 | 49% |
| run 13 setting: thief buys from the 50 most popular approved billers | 28.5 | 49% |
| run 13 setting: thief buys from the 300 most popular approved billers | 28.5 | 49% |
| run 13 setting: thief sends to innocent people to cause delay | 28.4 | 49% |
| service setting: thief buys from the 10 most popular approved billers | 40.4 | 49% |
| service setting: thief buys from the 50 most popular approved billers | 45.3 | 49% |
| service setting: thief buys from the 300 most popular approved billers | 45.4 | 49% |
| service setting: thief sends to innocent people to cause delay | 45.2 | 49% |

## Other invented traffic, 127 receivers. The column to watch is late payments, since the bound fixes the loss
| | Loss | Unvouched payments late in quiet weeks |
|---|---|---|
| run 13 setting: as in the main run | 7.9 | 1.26% |
| service setting: as in the main run | 8.0 | 0.70% |
| run 13 setting: 20 percent bills | 7.9 | 1.29% |
| service setting: 20 percent bills | 8.0 | 0.89% |
| run 13 setting: 80 percent bills | 7.9 | 1.24% |
| service setting: 80 percent bills | 8.0 | 0.58% |
| run 13 setting: no new receivers | 7.9 | 1.28% |
| service setting: no new receivers | 8.0 | 0.75% |
| run 13 setting: 60 percent new receivers | 7.9 | 1.27% |
| service setting: 60 percent new receivers | 8.0 | 0.64% |
| run 13 setting: a third as many people receive | 7.9 | 1.44% |
| service setting: a third as many people receive | 8.0 | 0.93% |

## What we take from it
1. The receiver rule is the largest single improvement since the first design, and most of it does not need evidence. **A bank with no evidence at all should use it.**
2. Evidence still helps on top, because vouched payments skip the limit and it can be tighter. That holds when both methods have the same service target. Under our older, stricter target the rival wins by a fifth.
3. The price is paid by customers without evidence, in quiet weeks as well as in a theft.
4. It is worth as much as receiving accounts are scarce. 127 is one reported number. Two hostile banks defeat it.
5. **Approved billers are the hole.** A thief who can get goods or cash from ten of them takes 28.5 hours, as if the rule were not there. Give a larger limit only to receivers whose sales can be undone.
6. Turns between receivers were not worth their code and are not in the library. They are in the simulator (TURNS=2).

## Mistakes on the way
The simulator ordered equal turns by payment number, the library by joining time. The cross-check found it before any result was seen. Both restarts are noted in plan 13.
