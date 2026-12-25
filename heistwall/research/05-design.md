# Run 5: novelty, threat model, design, and tests fixed in advance

## A. Has it been done?
We searched papers, patents, bridge designs, agent-security work and web throttling (runs 3 to 5, about 30 searches). **We found no published system in which evidence decides
whether a payment is metered.** We may have missed one; commercial systems are often unpublished. The nearest:
- **Wormhole's flow-cancelling Governor (2024)**, the closest working relative. Money flowing in frees room for money flowing out, for a chain as a whole. That is a coarse form of
  "funded" evidence. It does not look at accounts or at who ordered a payment, so in a bank a thief could spend room created by honest customers' incoming money. **It is a required baseline.**
- Snowbridge caps: net outflow per asset over 24 hours (corrected 25 Dec after reading the page again; we first noted that every release counts).
- IWAP (2611.00839) and accountable delegation in banking (2611.27505): missing evidence means a hold, not a metered path.
- Web services: a separate throttle for callers who cannot prove who they are. Same instinct, no money, no bound.
Claim allowed in the paper: *a new combination with a proved bound*. Not allowed: "first rate limit", "first outside check".

## B. Who we defend against
**The thief may:** control a bank's core system and its provider; hold the bank's own keys; invent balances; change or drop payments; send from any account; own real accounts with
real money and real keys at any bank; know every rule here; stay inside for months; control several banks.
**The thief may not:** use an honest customer's own key; control the gate; forge signatures; make another bank's real settlement money appear.
**Out of scope, stated plainly:** customers tricked into signing; a thief holding customers' phones; attacks on the gate itself; a bank simply refusing service.

## C. The rules
The gate sits at the payment network, not in the bank. For each account it keeps **V**, the vouched balance, and **K**, the payer's active public key.
For each bank it keeps one **allowance**: capacity C, refill r.
1. **Ordered?** The payer's key K signed (from, to, amount, one-time number). Otherwise not ordered.
2. **Split.** If ordered, the vouched part is v = min(amount, V). Otherwise v = 0. The rest u = amount - v is unvouched.
3. **Release** at once if u = 0. Otherwise release when the allowance holds u, and take u from it. Payments are never split or silently refused; they wait.
4. **On release**, V of the payer falls by v. The receiver's V rises by the full amount, because real settlement money arrived.
5. **Inside one bank**, a signed transfer moves vouched balance across; an unsigned one moves none and creates none.
6. **New key without the old key's signature:** V restarts at zero. A hostile bank gains nothing already vouched for.
7. **Two lanes** share the allowance: payments that are signed but not funded, and payments that are unsigned. Each has a guaranteed part; unused room passes over.
8. **Large unvouched payments** above a set size need a second approval from outside the bank. C is at least that size.
9. **Refill** follows the bank's own history of unvouched flow by hour of the week. It may grow by at most 5 percent a week without outside approval, so a patient thief cannot quietly train it.

### Worked example: Bhavnagar
Four accounts show Rs 7.34 crore that nobody saw arrive. Even with the thieves' own keys on them, V is near zero, so every payment is unvouched. All 1,170 transfers draw on the weekend
allowance and the rest wait in a queue that staff and the network can see. How much the allowance would be for that bank we do not know.

## D. What is proved
**Bound.** Over any period of length t, whatever the thief does, net gain <= C + R(t), where R(t) is the refill granted, plus getting back money that was the thief's own to begin with.
With several hostile banks, add up their allowances. Sending money round through another hostile bank does not help.
**Why.** (1) Vouched balance is only ever created by money that arrived, so vouched exits are at most the thief's own starting money plus money paid in. (2) Everything else is taken from the
allowance, which never hands out more than C + R(t). Add the two.
**Checked by machine.** `proof/bound_z3.py` confirms every rule keeps this true for any amounts and any number of steps, and that three deliberately broken rules are caught.
`proof/explore.py` tries every action in two small worlds with two hostile banks, the larger to exhaustion (26,286 states), and finds no violation; the thief can reach the bound exactly, so the bound cannot be made smaller for these rules.
**Gaps between proof and code.** The Z3 model adds accounts together and treats signatures as perfect. Lanes, growth of the refill and concurrency are not in the proof. The code must be tested separately.

**A limit nobody can beat.** If an honest payment and a stolen one carry the same evidence, no gate can tell them apart. So a gate that holds theft to L must, when flooded, hold *all* such payments
together to L. Honest customers who can offer no evidence will wait during an attack. Evidence is the only way out; better detection rules are not.

**Known weak spot.** If a thief registers a new key for a real customer and nobody objects, money arriving *after* that can be stolen as vouched. Rule 6 protects only what is already there.

## E. Tests fixed before any experiment
Written 25 Dec 2026 about 2:33 AM. These do not move. "Loss" is the thief's net gain in hours of the bank's average payment flow. Theft lasts 48 hours unless stated.
**Baselines, each tuned on separate seeds to the same service level (at most 1 percent of quiet-time payments delayed over 1 hour):** no control; limit on all outflow; net-flow limit (Wormhole style);
cap per payment; per-account unusual-behaviour score; one-hour delay with a watcher who catches a stated share. Evidence-mandatory (IWAP style) is reported separately, since it blocks customers who have no evidence.
**Attacker** picks the worst of at least five strategies for each method. At least 30 seeds per point, 95 percent bootstrap intervals.

| # | Claim | Pass | Fail |
|---|---|---|---|
| T1 | The bound holds in code | Zero violations in every run, all attacks | One violation |
| T2 | Beats the best baseline when half the value is vouched | Baseline loss / our loss: lower end of the interval above 2 | otherwise |
| T3 | Beats it by more at 90 percent | Lower end above 5 | otherwise |
| T4 | Vouched customers do not notice an attack | Under 0.1 percent delayed over 1 minute during the flood | otherwise |
| T5 | Quiet weeks stay quiet | At most 1 percent of unvouched payments delayed over 1 hour, vouched share 0 to 90 percent | otherwise |
| T6 | Fast enough | One core, signature check included: median under 1 ms, 99th percentile under 5 ms, 2,000 decisions a second | otherwise |
| T7 | Signing helps even without funding evidence | During an unsigned flood, at least 80 percent of honest signed-but-unfunded payments leave within 1 hour | otherwise |

**Prediction, not a claim (T8):** with nothing vouched we expect *no* useful advantage over a plain limit. If we see one, suspect a bug.
**Also to be measured:** the vouched share below which our advantage over the best baseline drops under 1.5 times. That is our boundary.

## F. Added while building (run 6). No test threshold was changed
- **First key:** an account's first key also starts from zero. Otherwise a hostile bank could register the first key for a customer who has none and take what was already vouched for.
- **Valid-until time** on every order, at most seven days ahead, so a hostile bank cannot keep a signed order and use it months later. It also lets the gate forget old order numbers safely.
- **Key replaced:** orders still waiting under the old key are cancelled. Without this, a thief's waiting orders would be paid from the customer's next salary.
- **Outside approval** of a large payment counts as vouching, so it does not use the allowance. The approver is therefore trusted. This is a new assumption.
- **Lanes:** a full lane's refill spills over, but one lane never takes what the other has saved. "Unused room passes over" in rule 7 means only this.
- **Money from banks the gate does not guard** is counted when the network confirms settlement. Each settlement reference counts once.
