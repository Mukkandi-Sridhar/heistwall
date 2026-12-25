# Run 3: prior art and gaps

20 lookups. Aim: prove the space is already taken. Result: **most of it is.** A narrower piece looks open.
Marks: yes / part / no / ? (not stated in what we read). These are our readings of public descriptions, not tests.

## Which existing ideas would have caught which falsehood?
"Bank is compromised" means the attacker controls the sending bank's core system or its provider's keys.

| Existing work | Nobody ordered it | Destination changed | No money behind it | Holds when bank is compromised | Acts before money leaves | Hits only the bad part |
|---|---|---|---|---|---|---|
| Swift Payment Controls | part (unusual pattern) | part | no mention | **yes**, runs in the network | **yes**, can hold single messages | **yes** |
| Swift daily validation reports | **yes**, by comparing records | **yes** | no | **yes** | no, next day | yes |
| Brazil Pix rules: check before signing, keep keys from providers, R$15,000 cap | part | part | ? | part: check runs in the bank itself | yes | cap hits everyone |
| Verification of Payee (EU) and name look-up | no | part: name and account must match | no | no: asked by the sending side | yes | yes |
| Customer-signed payments (patents, prototypes) | **yes** | **yes** | no | yes, if someone outside the bank checks the signature | yes | yes |
| zkLedger, MiniLedger | n/a, between banks | n/a | **yes, for the bank as a whole** | part | yes | bank level |
| Proof of liabilities: Maxwell tree, DAPOL+, Notus | no | no | **wrong direction**, see below | part | no | - |
| Permissioned proof of liabilities (2026) | part | no | part: changes need the user's signature | yes | no, per epoch | - |
| Bridge balance invariant ("Count of Monte Crypto") | yes | ? | **yes** | yes, outside reporter | **yes** | transaction level |
| Tamper-evident logs with a witness | no | after the fact | no: a false entry is logged faithfully | yes | no | - |
| Network analytics (BIS Aurora, Hertha) | pattern only | pattern only | no | yes | possible | account level |
| RBI one-hour delay (proposed) | only if the payer notices | only if the payer notices | no | no | yes | payer level |

## The closest work, taken seriously
**Balance invariant for blockchain bridges.** Money out must match money in. The authors applied it to more than 10 million transfers: all
2,305 attack transactions in 12 attacks broke the rule, and 0.03 percent of transfers broke it in total. A version placed in-line blocks the
transfer. This is the nearest thing to what we want, and we must cite it as such. It works because both sides are public. In a bank, deposits,
cash, loans and transfers between two customers of the same bank happen out of sight, so the rule cannot simply be copied.

**Swift Payment Controls.** Already sits outside the bank, already holds single payments. The page describes rules on amount, destination, time and past
traffic. It does not mention checking whether money exists or whether the customer ordered it. Any claim that "nobody checks outside the bank" is false.

**Proof of liabilities.** Built for the opposite lie. These schemes stop an exchange from *hiding* what it owes. A thief who invents a balance
makes the bank owe *more*, which these schemes have no reason to resist. The 2026 signed variant would block unsigned changes, though its authors do not
discuss invented balances or gating payments.

## What looks open
We found no work, in what we searched, that does all of these together for ordinary bank accounts:
1. treats an **invented balance** as the attack to stop, with the sending bank's core system assumed hostile;
2. decides **per payment, before it leaves**, from evidence held outside that bank;
3. copes with money the network **cannot see** (cash, loans, transfers inside the bank) without halting honest customers;
4. limits **how much** can leave rather than answering only yes or no.

Point 3 is the hard and interesting one. If it cannot be solved, the idea fails.

## What is NOT open (do not claim)
- Independent records outside the bank, holding single payments, circuit breakers, rate limits, keeping keys from providers
- "Money out must match money in" as a principle: it is double-entry bookkeeping, and it is published for bridges
- Merkle trees, witnesses, signed payments, threshold signing

## Problem 2 and 3 in brief
- **Blunt stopping:** circuit breakers and rate limits are common in decentralised finance, with a known complaint that a limit tight enough to stop a thief also
  stops honest users. Payment-system guidance (CPMI 2018, 2019 toolkit, 2026 CPMI-IOSCO toolkit) is about process; we have not read these in full.
- **Provider keys:** Brazil now bans providers from holding signing keys and requires checks before signing. This is largely a rule-making problem with a known answer.

## Limits of this search
Several entries come from product pages and summaries. One repository page could not be opened (fetch limit). Indian rail documents (NEFT and SFMS
checks) were not found in detail. Commercial and patent work is certainly larger than what we saw. Run 5 must search again on the chosen idea.
