# Run 14: receivers take turns. Written after run 13's 50 percent results and before any experiment of its own
Run 13 cut the loss with 127 receivers by 3.6 times, but honest customers without evidence still waited (R5 failed: 80 to 99 percent late), and a plain limit with the same receiver rule lost 21 percent less than we did (R6 failed, as predicted).

## Idea
Turns between senders were worthless, because a thief can invent senders (run 9). A thief cannot invent receivers. So let **receivers** take turns, in both lanes. Each turn counts the amount divided by that receiver's limit, so a big biller gets a big share. A receiver whose limit is full again counts as new. The rival gets the same rule.

## Second question
Run 13 held HeistWall to 1 percent late among *unvouched* payments and the rival to 1 percent among *all*. That is stricter for us and forced a larger receiver limit (12 against 8 average payments). Tune both again to 1 percent of all payments.

## Tests. Seeds 7001-7030, never used. Settings of run 13 except in F5
| # | Claim | Pass |
|---|---|---|
| F1 | Both bounds hold | no violation |
| F2 | 127 receivers, 50 percent vouched, the flood that hurts honest customers most | at most 10 percent of unvouched honest payments over an hour late |
| F3 | Loss, 127 and unlimited receivers | at most 5 percent above run 13's version on the same seeds |
| F4 | Quiet weeks at 50 percent | at most 1 percent of unvouched payments late |
| F5 | Same service target for both, 127 receivers, 50 percent | HeistWall loses no more than the rival: lower end of the ratio at least 1 |

**Predictions.** F2 passes. F5: about equal. With unlimited receivers turns do nothing.

## Attacks to report whatever they show
Buying from the 10, 50 or 300 approved billers. Sending stolen money to innocent people only to cause delay. Other shares of bills and of new receivers.
