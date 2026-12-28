# Changes

## 0.1.0 (not yet released)
First version.
- The gate, allowance, signed orders and journal, with the proof, simulator, rivals and raw results.
- `python -m heistwall.measure`: the share of a bank's money that could be vouched for, totals only.
- A limit per receiver for unvouched money: `receiver_limit`, `set_receiver`, a second proof, and `bench/run3.py`.
- After an outside review (`research/17-outside-review.md`): the proofs now include honest customers who pay the thief, and prove a step that was assumed; the paper says which payment systems the bound covers; new related work; a first measurement on real records, `bench/real_czech.py`. The library did not change.
- A short paper, `paper/short.tex`; a test of who needs a key on real records, `bench/real_keys.py`; a proof step for several hostile banks under a variant that is not in the library; the measuring tool now uses 37 percent, as the paper does.
- Renamed from VouchGate to HeistWall on 25 December 2026, in every file, including the earlier plans, notes and raw results, and in the text that customers and approvers sign. No rule and no number changed.
- Six faults fixed in a second review, see `research/12-second-review.md`.
