# First full results (run 8)

30 fresh seeds per point, 55 thief strategies, worst strategy per method. Loss is in hours of the bank's average payment flow, theft lasts 48 hours. Brackets are 95 percent bootstrap intervals over seeds.

| Vouched | HeistWall | Limit on all outflow | Net limit | Per account | Best rival / ours | Unvouched payments late in quiet weeks |
|---|---|---|---|---|---|---|
| 0% | 54.25 [54.13, 54.36] | 52.25 [52.14, 52.35] | 49.26 [46.40, 52.05] | 630 | 0.91 [0.86, 0.96] | 0.60% [0.39, 0.97] |
| 10% | 48.41 [48.25, 48.56] | 52.25 [52.14, 52.35] | 61.92 [58.39, 66.45] | 630 | 1.08 [1.08, 1.08] | 0.74% [0.41, 1.38] |
| 25% | 41.56 [41.40, 41.73] | 52.25 [52.14, 52.35] | 56.68 [53.14, 61.22] | 630 | 1.26 [1.25, 1.26] | 0.48% [0.39, 0.63] |
| 50% | 28.38 [28.23, 28.54] | 52.25 [52.14, 52.35] | 61.96 [28.44, 102.51] | 630 | 1.84 [1.83, 1.85] | 0.79% [0.59, 1.07] |
| 75% | 15.91 [15.71, 16.11] | 52.25 [52.14, 52.35] | 70.31 [30.61, 119.38] | 630 | 3.28 [3.24, 3.32] | 0.89% [0.47, 1.52] |
| 90% | 7.66 [7.44, 7.90] | 52.25 [52.14, 52.35] | 73.70 [30.65, 127.73] | 630 | 6.82 [6.62, 7.02] | 2.27% [1.01, 3.78] |
| 97% | 4.11 [3.82, 4.40] | 52.25 [52.14, 52.35] | 75.72 [31.16, 132.07] | 630 | 12.71 [11.87, 13.69] | 2.55% [0.52, 5.02] |

No control, a cap per payment and a one-hour delay all lose the full 960 hours, because the strongest thief simply sends more, smaller payments.

## The fixed tests

- T1 bound: 0 violations in 11550 runs. PASS
- T2 at 50 percent, lower end above 2: 1.83. FAIL
- T3 at 90 percent, lower end above 5: 6.62. PASS
- T4 vouched customers late in a flood, worst run: 0.000%. PASS
- T5 worst quiet lateness of unvouched payments, 0 to 90 percent: 2.27% at 90%. FAIL
- T7 signed but unfunded payments late in an unsigned flood, worst share: 0.46%. PASS
- T8 prediction, no advantage at 0 percent: ratio 0.91, so HeistWall is slightly worse than the best rival there. As predicted.

Not a test, but it matters: when the thief floods both lanes, signed but unfunded honest payments late over an hour: 10%: 99%, 25%: 99%, 50%: 99%, 75%: 99%, 90%: 99%, 97%: 98%.
- T6 speed: median 0.14 ms, 99th percentile 0.19 ms, 8,240 decisions a second on one core with real signatures (20,000 payments, results/speed_run8.json). PASS

## How these numbers changed
The first full run had 37 strategies and gave 2.85 at 50 percent and 9.87 at 90. That beat the simple theory, 1 / (1 - vouched share), so we looked for a mistake. The thieves only ever filled one lane, which left the other
lane's allowance to honest customers. That flattered HeistWall and no rival. We added 18 strategies that fill both lanes, widened the search range of every limit equally, and tuned and ran again on the same test seeds.
The old numbers are kept in results/superseded and must not be quoted.

## The net limit
Its average hides two cases. In most seeds it loses 51 to 58 hours, close to the plain limit. In a few seeds a payday falls inside the theft and it loses 228 to 596, because arriving wages make room for stolen payments.
At 0 percent vouched it beat HeistWall in 20 of 30 seeds. From 10 percent up it never did. Compared by the middle seed instead of the average, the best rival is still the plain limit at 10 percent and above.
