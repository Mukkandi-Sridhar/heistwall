# Run 9: breaking our own defence
Two scripts: bench/attack_us.py (simulator, 30 seeds nobody used before, 3001-3030) and tests/attack_library.py (the real library). Results in results/attack_us_sim.json and attack_us_library.json. Attackers are abstract.
Loss is in hours of the bank's average payment flow.

## The finding that matters most
At 90 percent vouched, customers together hold about 850 [795, 904] hours of vouched money, while the allowance lets a thief take about 8 hours in two days. So the numbers in the paper hold only while customer keys are safe.
HeistWall does not remove trust. It moves it from the bank's payment systems to the enrolment of keys. That sentence belongs in the paper.

## What broke
| # | Attack | What happened | Planned fix (run 10) |
|---|---|---|---|
| B1 | Restart the gate | It forgets how much allowance was used. Four restarts gave a thief 1,000 from an allowance of 200 | Write every input to disk first and replay on start. No record means start with an empty allowance |
| B2 | Bring money in, spend it as vouched, then have the arrival reversed | 5,000 of 5,000 left. The library had no idea of money that can come back | Arrived money counts only from the time it is final. Reversals before that cancel it |
| B3 | Recruit a customer whose vouched money was already spent by card or cash | 3,000 left from an account with a real balance of zero | Vouched money goes out of date. Card and cash networks can also report spending |
| B4 | Bank swaps a customer's key, waits for payday | Past money was safe, the next salary was not | After a key change the old key did not agree to, new money counts only after a waiting time |
| B5 | Bank enrols its own key for customers who have none | 10 percent of them: 37.6 hours against 35.5 without. All of them: 56.6 on average and 266 in the worst seed, where payday fell inside the theft, against a bound of 38.7 | Same waiting time, applied to first keys |
| B6 | One signed account floods the signed lane | An honest signed customer waited over 120 hours. In the simulator 99 percent of signed but unfunded honest payments were late | Take turns between accounts in the signed lane |
| B7 | Flood the outside approver | 10,000 requests, no limit | Limit open requests, per account for signed and in total for unsigned |
| B8 | Slowly train the weekly refill upward, 5 percent a week | After 14 weeks the loss doubles, 28.4 to 55.4. After a year it is 12.6 times higher | Limit total growth since the last outside approval |
| B9 | Expire 50,000 orders at once | One call took 381 ms, over the 5 ms goal | Do a limited amount of clean-up per call |

B2 to B5 are not violations of the proof. They break its assumptions: that arrived money stays, that vouched money is really there, and that keys belong to customers. A proof is only as good as those.

## What held
Zero bound violations with trusted keys, for thefts from 1 to 13 days. The same arrival counted twice was refused. Swapping a key never freed past money. 50,000 waiting payments did not slow the gate (0.012 ms each, unsigned).

## Two limits no fix removes
- Loss grows with time. At 50 percent vouched: 2 days over a weekend 14 hours, 7 days 87, 13 days 158. The plain limit loses 27, 168 and 302. The gate buys time, someone must still notice.
- Unsigned honest customers wait during a flood, 99 percent of them over an hour. After a two-day theft, once stolen payments are removed, the last honest payment leaves 42 hours later. If nobody removes them, not within our 278-hour window.

## Repairs already in the library (evidence so far, costs not yet measured)
Every break above now has a repair and a test in tests/test_repairs.py. The independent plain version was extended with the same rules and agrees on 2,000 random histories. 30 of 30 deliberate breaks are noticed. The fast simulator,
with turns added, matches the library on 1,014,041 releases.

### The repair that did not survive
Taking turns in the signed lane looked excellent: at 50 percent vouched it cut the worst loss from 28.4 to 18.8 hours, and late signed-unfunded payments in a flood from 99 to 12 percent. It would also have turned the failed
test T2 into a pass. So we gave the thief the obvious answer: the bank opens accounts for people who do not exist. With 500 fake accounts the loss is back at 28.2, and with one fake account per payment the late share is back
at 99 percent. Turns help only when somebody outside the bank ties each key to a real, different person. We keep the rule because it costs nothing, and we do not count its gain. T2 stays failed.
