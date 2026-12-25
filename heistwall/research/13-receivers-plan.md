# Run 13: a limit per receiver. Written before any experiment
25 December 2026. Nothing below may be changed after the first run. Results go in 14-receivers-results.md.

## The idea
The floor (Theorem 2) assumes stolen payments look like honest ones, receivers included. Our gate ignores receivers. That is a gap in the thief's favour, and it can be closed:
- A hostile bank can print **senders** for nothing. That is why taking turns between accounts was worthless (run 9).
- It cannot print **receivers**. Money is only stolen once it reaches an account outside the hostile bank, opened at a bank that checks people. Bhavnagar used 127.

**Rule.** One receiver may get only a small amount of *unvouched* money from one bank: a size c and a refill r. Vouched money is never counted. Larger limits, for shops and billers, need approval from outside the bank. A payment over its receiver's limit waits there, and does not take a place in the shared lanes.

**Expected bound.** One hostile bank, thief receivers M: gain <= V0 + min(C + R, sum over M of (c + r t)).

## Invented parts (all to be varied later)
Half of payments go to 300 approved billers, popular ones far more often. The rest go to people: 80 percent to one of the payer's five usual receivers, 20 percent to someone new. A biller's limit is two weeks of its usual unvouched income from this bank, refilled at twice the usual rate.

## Fairness
The best rival gets the same rule: a limit on all outflow plus a limit per receiver, on all money since it cannot tell what is vouched. Both are tuned on seeds 1001-1005 for the least loss with at most 1 percent late (for HeistWall, of unvouched payments). Tests use seeds 6001-6030, never used before. The thief knows the rule, spreads evenly over all receivers and never sends more than the limit. 127 receivers is the main case because it is the reported number, for a bank of unknown size.

## Tests
| # | Claim | Pass |
|---|---|---|
| R1 | The new bound holds | no violation in any run |
| R2 | 127 receivers, 50 percent vouched | loss at most half of HeistWall without the rule |
| R3 | Unlimited receivers: the rule does no harm | loss at most 5 percent higher than without it |
| R4 | Quiet weeks | at most 1 percent of unvouched payments late, at 50 and at 90 percent vouched |
| R5 | Honest customers without evidence, 127 receivers, thief fills both lanes | at most 10 percent over an hour late (without the rule: 99) |
| R6 | Against the rival with the same rule, 127 receivers, 50 percent vouched | lower end of the ratio above 1.5 |

**Predictions, not claims.** R6 will probably fail: with few receivers the receiver limit does the work, and the rival has it too. The gain should return to about 1.8 as receivers grow. A thief who wants only to disturb, and sends stolen money to innocent people, will bring the waiting back. A thief who can buy from approved billers will get past the limit.

## Addition, still before the first run
**Tuning target.** Both methods minimise the average of two worst losses: with 127 receivers and with unlimited receivers. Tuning for 127 alone would allow a careless shared allowance.
**People.** 20,000 usual receivers outside the bank; "someone new" is any of them. Billers' popularity falls as 1/rank.
**Order of rules.** Large check, receiver limit, then the shared lanes. A payment holds its receiver's money while it waits in a lane, and gives back what it did not need. Receiver waits are looked at once a minute.
**Known hole, stated in advance.** If two banks are hostile, the second can print receivers. Then only the old bound holds.

**Change during the first run.** Stopped after the rival was tuned, before any HeistWall or test result was seen. A payment waiting at its receiver now keeps the amount it asked for; before, the amount was worked out again every minute. This makes the rule cheap to run and exact to check. Everything was then started again.

**Second change during the first run.** Stopped again after tuning, before any test result. Comparing the simulator with the library showed that equal turns were ordered by payment number in one and by joining time in the other. The simulator was corrected and everything started again.
