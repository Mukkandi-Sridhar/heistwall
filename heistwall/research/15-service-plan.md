# Run 15: spend the new safety on service. Written after runs 13 and 14, before its own test run
**What we learned.** F2 failed: with turns between receivers, honest unsigned payments still waited. The cause is not the order. The shared allowance refills exactly as fast as honest money uses it, so once drained it never catches up. Turns help a little and stay out of the library.

**Change of setting, no new rule.** With receiver limits the shared allowance is a second wall, so it can be looser. From nine strategies on tuning seeds 1001-1003 we chose headroom 1.5 and size 8 hours at 50 percent vouched; the receiver limit stays at 12 average payments and 4 more a week.

**Tests on unused seeds 8001-8030, all 55 strategies, 50 percent vouched, first-version turns as in the library**
| # | Claim | Pass |
|---|---|---|
| H1 | Loss with 127 receivers | at most 8.5 hours |
| H2 | Loss with unlimited receivers | below the plain limit's on the same seeds |
| H3 | Quiet weeks | at most 1 percent of unvouched payments late |
| H4 | 127 receivers, worst flood: honest payments without evidence over an hour late | at most half, in each lane (now 99 percent) |

This setting was chosen after seeing results. The seeds are new, the idea is not blind.

## H5, added after seeing F5 (4.2 hours against the rival's 6.3) and before this run
F5 used receiver turns, which the library does not have. Repeat it with the library's own rules, F5's settings unchanged, seeds 8001-8030. Pass: lower end of the ratio at least 1 with 127 receivers at 50 percent vouched, and at most 1 percent of all payments late in quiet weeks.
