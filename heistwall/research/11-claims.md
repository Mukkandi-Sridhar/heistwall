# Run 11: what held and what did not
Every number is recomputed from results/ by bench/figures.py or listed in results/first_table.md and results/bench_repaired.json. Intervals are 95 percent bootstrap over seeds (10,000 resamples, ratios resampled in pairs because both methods see the same bank).

## Fixed before the experiments
| Test | Asked for | Got (repaired design, thief with fake accounts) | Result |
|---|---|---|---|
| T1 bound holds | no violation | 0 | held |
| T2 at 50 percent vouched | more than 2 times better | 1.84 [1.83, 1.85] | **failed** |
| T3 at 90 percent | more than 5 times | 6.81 [6.62, 7.02] | held |
| T4 vouched customers in a flood | under 0.1 percent late over 1 minute | 0 | held |
| T5 quiet weeks | at most 1 percent of unvouched late | 1.29 percent at 90 percent vouched | **failed** |
| T6 speed | under 1 ms, 5 ms, 2,000 a second | 0.30, 0.54, 3,264, each payment saved to disk first | held |
| T7 signed but unfunded, unsigned flood | at least 80 percent leave within an hour | 99.6 percent | held, but only against a thief who uses one lane |
| T8 prediction: no gain at 0 percent | no advantage | 0.91, slightly worse | as predicted |

T7 is the test we wrote badly. Once the thief also uses the signed lane, 99 percent of these payments are late. The paper must say so next to the pass.

## Is it luck?
Settings and worst strategies were frozen and run on 30 banks nobody had used (seeds 5001-5030): 1.84, 3.28 and 6.71 at 50, 75 and 90 percent. The same as before.

## Does it depend on our invented traffic?
Ten kinds of traffic, both methods tuned again each time, 10 seeds each. The advantage stayed between 1.82 and 1.93 at 50 percent and between 6.0 and 7.6 at 90. Weakest with no payments inside the bank, strongest with 40 percent inside.
This used a smaller tuning grid to save time, which leaves the plain limit about 4 percent weaker (1.91 here against 1.84 in the main table for the same traffic). Read it as "does not depend much on traffic", not as better numbers.

## A rule of thumb that explains the result
Loss is close to the plain limit's loss times the unvouched share. The gate does not beat rate limiting. It shrinks what has to be rate limited. At 50 percent the rule predicts 26.1 and we measured 28.4. At 90 percent, 5.1 against 7.7:
small streams are bumpier and need relatively more room.

## Claims the paper may make
1. A bound on what a thief inside a bank can net, proven and checked, under stated assumptions.
2. About 1.8 and 6.8 times less loss than the best tuned limit at 50 and 90 percent vouched, in simulation.
3. No delay for vouched payments during the theft. At 50 percent, 48 percent of all honest payments are late, against 99 under the plain limit.
4. Signature and funding are both needed. Either alone is worse than a plain limit.

## Claims it may not make
- That it stops theft. It slows it: after 13 unnoticed days the loss is 157 hours at 50 percent vouched.
- That it helps when little can be vouched for. Under about 37 percent the gain is below 1.5 times.
- That it beats every limit against every thief. Against a thief with 50 accounts a combined limit loses 1.3 hours and HeistWall 5.0.
- That it removes trust. It moves trust to key enrolment.
- Anything about real banks' vouched share. We have no such data.
- That it is the first of its kind. Bridges between blockchains already use balance invariants and net limits.
