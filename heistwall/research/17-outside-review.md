# An outside review, 28 December 2026
Another AI system reviewed the paper, proofs and code. We checked its main claims before changing anything. No human expert has reviewed the work yet.

## Accepted and fixed
| Point | What we did |
|---|---|
| The bound covers one payment system only. In Cosmos most money left as cash | Said so in the abstract, Section 2, the limits and the README |
| Honest customers who pay the thief were missing from the proof | Confirmed: without counting that money as coming in, the step fails. Now defined, added to both proof files, and a broken version is caught |
| "Vouched money out minus money in is at most V0" was assumed in `receivers_z3.py` | It is true for one hostile bank. Now proved there, and explained in the paper |
| The receiver theorem does not bound what a thief gains through shops, wallets or exchanges | Said so next to the theorem |
| One account can have many payment addresses | The paper now says the limit belongs to the settled account. **No attack test yet** |
| The floor follows from its assumptions | Now called an observation. "No cleverer rule helps" is gone |
| Receiver limits are not new: Brazil's Resolution 639, a 2011 patent application, queueing by destination, credit networks | Read and cited. Our claim is narrower |
| Bhavnagar: 135 accounts in another report, not 127 | Both are given |
| No real data | Czech bank records measured with our tool and a second count: 30.6 percent, the same figure the reviewer got |
| The abstract chose good numbers | Rewritten |

## Rejected
**"With several hostile banks the receiver bound still holds for receivers at honest banks."** It does not. An unvouched payment from one hostile bank to the thief at another becomes vouched there and can leave without limit. The solver finds this at once. It would hold if only the vouched part of a payment stayed vouched between guarded banks. Not built or tested.

## Open
- Billers still undo the receiver rule. Proposed: a larger limit only for payments that match a bill the biller issued.
- The approver in the simulation is never wrong.
- Smaller corrections to the descriptions of Wormhole, FedNow, C&M, the RBI figure, Brazil's 2025 cap, Kurz and Cui were not checked and not applied. Nor was PSD2 (EU 2018/389), whose text we could not open.
- A modern payment data set.
