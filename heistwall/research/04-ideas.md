# Run 4: ideas, attacks, choice

Each idea got one job for us: kill it. "Fatal" means the attack beats the idea's main promise.

| # | Idea | Our best attack on it | Verdict |
|---|---|---|---|
| 1 | **Vouched money leaves freely; everything else shares one small allowance** | Trickle under the allowance; flood it so honest customers wait; forge the vouching | Survives with a stated limit |
| 2 | An account may send out only what the network saw arrive | Cash deposits, loans and same-bank transfers are honest and unseen, so honest people are blocked | Fatal alone; useful as one kind of evidence |
| 3 | Every payment needs the customer's own key, checked outside the bank | Branch customers and older phones have none, so all-or-nothing blocks them. Already published | Not new; useful as evidence |
| 4 | Every source of money needs a second party's stamp | Teller device and borrower stamps mean changing every branch | Good theory, slow to adopt |
| 5 | Unseen money must age before leaving | Attackers were inside Bhavnagar and Arkea for months. They plant early and wait | Fatal |
| 6 | The rail picks random payments and asks the payer directly | Many thefts are over before enough samples; phone numbers were changed at Bhavnagar | Alive, weaker |
| 7 | Receiving banks compare what one sender is doing | Detects pattern, not truth; close to BIS work | Alive, crowded |
| 8 | A second, separately built ledger votes | A district bank cannot afford two core systems | Alive, impractical |
| 9 | Decoy accounts | Does nothing when the thief creates or picks four accounts | Fatal |
| 10 | Banks co-sign for each other at a provider | Banks cannot judge each other's payments, so they would sign anything | Weak |
| 11 | Cut only the infected part | Needs to know which part is infected, which a hostile bank will lie about | Alive; idea 1 gives a simpler answer |
| 12 | AI agent must show which request caused each action | Several 2026 papers already there | Alive, crowded |
| 13 | Partner lookups must match a customer event | Real gap in Korea, but ordinary permission checks fix most of it | Alive, smaller |
| 14 | Language model flags odd payments | Thieves use normal amounts; no guarantee; a wrapper round a model | Fatal |
| 15 | One-hour delay plus alert | Nobody is watching when balances are invented | RBI's own idea; does not fit this attack |

## The winner: idea 1
Working name **HeistWall** (name check still to do).

> **Core principle: money that someone other than the sending bank can vouch for moves freely. Money nobody can vouch for shares one small allowance.**

A payment is vouched for when two questions are answered from outside the sending bank:
- **Was it ordered?** The payer's own key, already known outside the bank, signed this amount and this destination.
- **Is it funded?** The network itself saw the money arrive, or it was passed on by another vouched payment.

If either answer is missing the payment is not refused. It draws on the bank's allowance and waits if that is empty. Theft with no vouching can take
at most the allowance, whatever the thief controls inside the bank. As more payments become vouched, the allowance shrinks and so does the worst loss.

## Why this and not the closest work
| Work | When evidence is missing | What is limited |
|---|---|---|
| IWAP, crypto withdrawals (arXiv 2611.00839, Nov 2026) | held | payments that *do* have evidence; real balance not checked in its implementation |
| Bridge rate limits (arXiv 2611.12252, Nov 2026) | not considered | every transfer, proven or not. Loss at most C0 + r x time |
| Bridge balance invariant, Agglayer pessimistic proof | refused | nothing; assumes all deposits are visible |
| Irreversibility budget for AI agents (arXiv 2609.00275) | charged at the highest matching class | all effects, by estimated loss |
| Brazil's R$15,000 cap | capped per payment | each payment, not the total |
| **HeistWall** | **allowed from a shared allowance** | **only what nobody can vouch for** |

These are close, and three are from the last four months. The pieces are not new: allowances, signed intent, conservation. What we have not found is the join:
evidence decides *whether* a payment is metered, with partly visible bank money. Web services already throttle unverified callers separately, so the pattern exists
informally. **If run 5 finds the join published, we change course.**

## Quick kill test (bench/probe, 30 seeds, simplified model)
One bank, two weeks, theft from Saturday 1 AM for 48 hours. Loss is measured in hours of the bank's average payment flow. Allowance set 20 percent above
the normal unvouched flow, one-hour burst.

| Share of honest value vouched | Loss, flood attack | Loss, slow trickle | Share of all honest payments delayed over 1 h |
|---|---|---|---|
| 0% | 18.9 | 5.7 | 4.5% |
| 50% | 9.6 | 4.9 | 2.3% |
| 90% | 1.9 | 1.6 | 0.5% |
| 99% | 0.2 | 0.2 | 0.2% |
| No control | 135.4 | 6.8 | 0% |

**What this says.** It did not die. Loss falls with the vouched share. But with nothing vouched it barely slows a patient thief (5.7 against 6.8), so it is not magic on day one.
In the quiet week almost nobody waits, except at 99 percent, where the allowance is so small that one large payment blocks the queue (12.9 percent of unvouched payments).
**Limits.** Traffic is made up, the vouched share is an input we do not know for a real bank, theft is never noticed in the model, and stolen payments left in the queue
still go out later. The last two make our result look worse than it should.

## Hard questions handed to run 5
1. A thief who owns the bank can flood the allowance and starve honest unvouched customers. How should the gate share it out?
2. Enrolment: a hostile bank can register new keys. A new key must not count until an old one or a second route confirms it.
3. Who runs the gate, and what happens when the gate itself is attacked?
4. Real customers' vouched money: safe only while their own keys are safe. Tricked customers are out of scope.
5. Can a hostile bank turn unvouched money into vouched money by sending it round through a second bank? Must be proved impossible beyond the allowance.
