# Results: who needs a key? (28 December 2026)
Plan: `18-who-needs-a-key-plan.md`, written before the run. Run once, `python bench/real_keys.py trans.asc`. Output: `results/real_keys.json`.

| Accounts with a key | By chance | Best accounts invited first |
|---|---|---|
| 10% | 2.9% | 11.2% |
| 20% | 6.1% | 18.0% |
| 30% | 9.2% | 22.4% |
| 50% | 14.8% | 24.6% |
| 75% | 22.6% | 27.3% |
| 100% | 30.1% | 30.1% |

Share of the value sent to other banks in 1997 and 1998 that could be vouched for.

| Test | Asked | Got | |
|---|---|---|---|
| K1 | inviting 30% gives at least 75% of the full share | 74.4% | **failed** |
| K2 | at least 1.5 times chance | 2.4 times | held |
| K3 | shares rise at every step | yes | held |

**Meaning.** Keys need not reach everyone, but this does not lift the ceiling. Even with keys for all, this bank stays under 37 percent. Invited customers may refuse; we did not model that. One bank, 1990s.
