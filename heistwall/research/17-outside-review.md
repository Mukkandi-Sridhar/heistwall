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

## Second round, same day
| Point | What we did |
|---|---|
| If customers sign in the bank's own app, a hostile bank can swap the receiver, and our definition hid that loss | Right, and the largest gap. Now an assumption of the threat model, stated next to the bound |
| "D is exactly the unvouched money that left" is false | Right; our own error of the first round. The solver finds it when an honest customer spends unvouched money. Replaced by the step that is proved |
| 37 percent in the paper, 35 in the tool | 37 in both |
| Resolution 639, Wormhole, FedNow, the C&M range, the title of Kurz et al. | Checked against the sources and corrected |
| The Brazilian police figure of R$541 million; UPI counts for one bank; PSD2 | We could not confirm them or open the text, so they are not in the paper |
| Estimate of the share at modern banks (India 19 to 71 percent, for example) | Not used. The inputs are guesses, and it assumes that everyone has a key. That the formula gives the Czech figure is no evidence, because that figure was put in |
| Rule for bills, tests B1 to B5 | Kept for later. More invented traffic would not answer the open question |
| Stop if no modern share is measured by 31 March 2027 | Suggested to the author, see `LAUNCH.md` |

## Open
- Billers still undo the receiver rule. Proposed: a larger limit only for payments that match a bill the biller issued.
- The approver in the simulation is never wrong.
- Brazil's 2025 cap, Cui and PSD2 (EU 2018/389) still need a check against the official texts.
- A modern payment data set.
