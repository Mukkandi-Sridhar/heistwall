---
title: "HeistWall: full detailed report"
subtitle: "How to limit theft from inside a bank, and how far the idea really goes"
author: "Prepared for Mukkandi Sridhar, 25 December 2026"
geometry: margin=20mm
fontsize: 11pt
mainfont: "texgyrepagella"
mainfontoptions: ["Extension=.otf", "UprightFont=*-regular", "BoldFont=*-bold", "ItalicFont=*-italic", "BoldItalicFont=*-bolditalic"]
monofont: "lmmono10-regular"
monofontoptions: ["Extension=.otf", "Scale=0.9"]
header-includes: |
  \usepackage{etoolbox}
  \AtBeginEnvironment{longtable}{\footnotesize\raggedright}
  \usepackage{xurl}
  \usepackage{float}
  \floatplacement{figure}{H}
  \makeatletter\patchcmd{\l@section}{1.0em}{0.5em}{}{}\makeatother
---

\newpage

# 1. Summary on one page

**The problem.** In several real bank thefts the payment network was not hacked. The bank was. Thieves inside the bank's systems sent payments that looked perfect, for money that did not exist or that no customer had asked to send. The network could not tell.

**The idea.** Put a gate at the payment network, outside the bank. It asks two questions that the bank cannot answer for itself. Did the customer sign this order with a key registered outside the bank? Did the network see this money arrive? If both are true, the payment is *vouched for* and leaves at once. All other payments of that bank share one small allowance.

> Money that someone other than the sending bank can vouch for moves freely. Money nobody can vouch for shares one small allowance.

**The main results.** A thief controls a bank for two days and always picks the attack that hurts most. Loss is counted in hours of the bank's normal payment flow.

| Money that can be vouched for | Best ordinary limit | HeistWall | Gain |
|---|---|---|---|
| 0% | 49.3 hours | 54.2 hours | none, slightly worse |
| 50% | 52.2 hours | 28.4 hours | 1.8 times |
| 90% | 52.2 hours | 7.7 hours | 6.8 times |

- The loss has a proved upper limit. A machine checked the proof, and the limit held in every run of the final design.
- **A second rule, added the same day, helps most.** A hacked bank can invent senders but not receiving accounts at other banks. So each receiver may get only a little unvouched money. If the thief has 127 receiving accounts, as one report says of Bhavnagar (another says 135), the loss at 50 percent falls from 28.4 to 4.4 hours. The plain limit loses 52.3, or 6.3 if it gets the same rule.
- Vouched payments were never delayed, even during a theft.
- The gain is for the worst case, a fast theft. Against a slow, patient thief it nearly disappears at 50 percent: 11.7 hours against 12.6.
- There is a **floor**. If a system serves customers who cannot prove anything, a thief who looks the same can take as much as they normally send. At 50 percent the floor is 29.4 hours and our promise is 30.0. A cleverer limit cannot help much. More evidence can.

**How far to trust it.** Trust the logic and the code more than the numbers. Every payment in the experiments is invented. The share of a real bank's money that could be vouched for decides how useful this is. In the only real records we could test, a Czech bank from 1993 to 1998, at most 30.6 percent of the money sent to other banks could have been vouched for. That is below the roughly 37 percent where the gate starts to be worth it. See `bench/real_czech.py`. A modern bank may do better or worse; we have not measured one. An AI system reviewed the work on 28 December (`research/17-outside-review.md`). No human expert has.

**Who needs a key.** Not everyone. On the Czech records, inviting the best 30 percent of accounts gave 74 percent of the benefit of keys for all. We had asked for 75 before the test, so it failed by a little.

**What it does not cover.** Customers must see the receiver and sign on something the bank does not control. In the bank's own app a hacked bank could swap the receiver, and vouched money would leave without limit. The gate limits one payment system. Money that leaves by card, cash machine, cheque or another system is outside the promise. Most of the Cosmos money left as cash.

**What failed.** Two of eight tests fixed in advance failed. Nine attacks broke the first design, and a later review found six more faults in the code. One repair looked excellent and was worthless. A simpler rival beats us against a simple thief.

**The honest one-line version.** HeistWall does not remove trust. It moves it, from the bank's payment systems to the place where customer keys are registered.

\newpage

# 2. Words used in this report

| Word | Meaning here |
|------------------|--------------------------------------------------------------|
| Gate | The program at the payment network that decides whether a payment leaves now, waits, or needs a person |
| Payment network | The system that carries payments between banks. It sits outside every bank |
| Key | A secret on the customer's phone or card that can sign an order. Others can check the signature but cannot make one |
| Signed, or ordered | The customer's own key approved exactly this payment |
| Funded | The network itself saw enough money arrive in this account |
| Vouched for | Both signed and funded |
| Unvouched | Anything else. It is not called fraud, only unproved |
| Vouched balance (V) | How much of an account's money the network has seen arrive and not yet seen leave |
| Allowance | The amount of unvouched money a bank may send. It has a size (C) and refills every hour (R) |
| Lane | A waiting line. Signed but unfunded payments use one, unsigned payments the other |
| Hostile bank | A bank whose own computers the thief controls |
| Mule account | An account used to receive stolen money |
| Hour of flow | What the bank sends in an average hour. We count loss this way so that banks of any size can be compared |
| Vouched share | Of all the money honest customers send, the part that is vouched for |
| Seed | A number that creates one made-up bank. Thirty seeds mean thirty different banks |

**Turning hours into money.** Divide what a bank sends in a day by 24. As an example only, take a bank that sends Rs 10 crore on an average day. One hour of flow is about Rs 42 lakh. Then 52.2 hours is about Rs 21.8 crore, 28.4 hours about Rs 11.8 crore, and 7.7 hours about Rs 3.2 crore.

# 3. The problem in detail

## How a payment normally travels

1. A customer asks the bank to pay someone.
2. The bank checks that the customer is genuine and has the money.
3. The bank sends a message to the payment network: "move this amount from us to that bank".
4. The network checks the *form* of the message and that it really came from this bank.
5. The other bank credits the receiver.

The network never asks whether step 2 happened. It trusts the bank's word. That is reasonable until somebody else is speaking for the bank.

## Four thefts, step by step

**Cosmos Bank, India, August 2018.** Malware reached the bank's cash machine systems. The thieves put a false switch in place that approved withdrawals, and the bank's own ledger was never asked. In a little over two hours, 14,849 withdrawals took Rs 80.5 crore, in 28 countries. Another Rs 13.9 crore went out through three SWIFT transfers. *What was false:* "the bank approved this".

**C&M Software, Brazil, June 2025.** An employee of a company that connects many banks to the payment network sold his login. The attackers found keys and certificates belonging to the client banks and sent orders that looked legitimate, early in the morning. The total is disputed. Early estimates start at 80 million US dollars. *What was false:* "this bank ordered this".

**BDCC Bank, Karnataka, January 2025.** Somebody changed account numbers and bank codes in the file of a normal transfer. The names were left alone. Rs 2.34 crore went to 25 accounts. Customers noticed when their money did not arrive, three days later. *What was false:* "this is where the customer sent it".

**Bhavnagar District Cooperative Bank, Gujarat, February 2026.** Thieves wrote false balances into four nearly empty accounts. Over a weekend about 1,170 transfers moved Rs 7.34 crore to 127 accounts. Staff saw it on Monday. Police later froze Rs 2.04 crore. *What was false:* "this money exists".

{{CASES}}

## Why the usual protections do not help

- **Signatures by the bank** prove who holds the bank's key. In these cases the thief held it, or used systems that held it.
- **Fraud scoring inside the bank** runs on the computers the thief controls, and thieves can send ordinary amounts.
- **Daily checking of books** works, but a day is too late. Several of these thefts took hours.
- **A limit on everything** does work, but it treats an honest salary payment and a stolen one the same. To be useful it must be tight, and then honest customers wait.

# 4. How we arrived at the idea

It helps to see why each simple answer fails on its own.

**Try 1: every payment must carry the customer's signature.** A thief opens their own account with their own key, writes a false balance into it, and signs. The signature is perfectly valid. In our test the thief took everything they tried, 960 hours.

**Try 2: an account may send only what the network saw arrive.** Honest people deposit cash and receive loans, and the network cannot see that. A strict rule would block them. If the rule does not ask for a signature, the thief simply spends *other* customers' real money. In our test, 510 hours.

**Try 3: block everything that lacks proof.** This is safe, and useless on the first day, because most customers have no registered key yet.

**Try 4: limit everything.** Our best-tuned limit lost 52.2 hours in two days.

**The join.** Use both proofs, and use the limit only for what has no proof. Nobody is blocked for lacking proof. They only share a smaller path. As more customers can prove their payments, the shared path becomes narrower and the thief gets less.

We wrote fifteen ideas in total and tried to kill each one. The full list is in Appendix B.

# 5. The design in full

![What happens to one payment.](../paper/figures/flow.pdf){width=78%}

## What the gate remembers

For every account: the customer's public key, how many keys the account has had, the vouched balance, which part of that balance is old, and the time from which new money counts. For every bank: how much allowance is left in each lane, and the normal pattern of the week. For every recent order: its one-time number, so that it cannot be used twice. And a journal on disk with every input, in order.

## Every rule, why it exists, and what happens without it

| Rule | Why | Without it |
|--------------------------|------------------------------|--------------------------------|
| The signature covers sender, receiver, amount, one-time number and expiry | Changing any part must break it | A thief changes the receiver, as in Karnataka |
| Only money seen arriving creates vouched balance | The bank can invent balances but not another bank's settlement | A thief writes a number and it becomes real money |
| Sending uses up vouched balance | Money can be spent once | The same rupee vouches for payment after payment |
| A signed transfer inside the bank carries vouched balance along; an unsigned one carries nothing | Friends in the same bank pay each other | A hostile bank moves other people's vouched money to the thief |
| Unvouched payments wait for the allowance | A hard ceiling on theft | No ceiling |
| Two lanes with separate parts | Signing should help even without funding | An unsigned flood makes 99 percent of signed unfunded payments late, against 0.4 percent |
| Large unvouched payments need a yes from outside the bank | One payment must not use the whole allowance | Smaller honest payments wait behind it |
| The refill follows the bank's normal week | Busy Mondays need more than quiet Sundays | Too tight on Monday or too loose on Sunday |
| The refill grows at most 5 percent a week and 25 percent in total without outside approval | A patient thief would train it upward | Loss doubled after 14 weeks of training |
| A new key that the old key did not approve starts from zero, and new money counts after seven days | The bank could swap in its own key | The next salary is stolen |
| Arrived money counts only when it is final | Some payments can be reversed | Bring in money, spend it, take it back |
| Vouched balance goes out of date after 45 to 90 days | Money may have been spent by card or cash, which the gate cannot see | An empty account still looks full of proven money |
| Each receiver may get only a little unvouched money | A bank can invent senders, not receivers | 127 accounts could take the whole allowance |
| Requests to the outside approver are limited | A thief can bury a person in requests | 10,000 open requests in our test |
| Every input is saved before it is used | Machines restart | Four restarts turned an allowance of 200 into a theft of 1,000 |

## Five short stories

**A normal month.** Asha's salary of Rs 30,000 comes from another bank. Her vouched balance is 30,000. She pays rent of 12,000. It leaves at once and 18,000 stays vouched for.

**A cash customer.** Ravi sells vegetables and deposits Rs 5,000 in cash. The network sees nothing. His payment of Rs 3,000 is signed but not funded, so it uses the signed lane of the allowance. On a normal day it leaves in moments. During an attack he may wait.

**A mixed payment.** Asha also deposits Rs 5,000 in cash and then pays Rs 20,000. Rs 18,000 is vouched for and only 2,000 uses the allowance.

**A lost phone.** Meera loses her phone and registers a new key at the network's service. Her old key cannot approve the change, so her vouched balance starts at zero and new money counts after a week. She can still pay, through the allowance. If a thief had tried the same trick on her account, she would have had a week to notice.

**The thief.** A thief inside the bank writes Rs 1 crore into an empty account and signs a transfer. Nothing was ever seen arriving, so nothing is vouched for. The payment is large, so a person outside the bank is asked. The thief cuts it into small pieces instead. They empty the allowance, and the rest wait in a line that staff and the network can see.

You can run the first and last story: `python examples/quickstart.py`.

# 6. The guarantee

## The promise in words

However many banks the thief controls, and whatever they do, the most they can net is:

**their own money + the allowance + what the allowance refills in that time**

## A small example with numbers

The allowance is Rs 100 and refills Rs 10 an hour. The thief starts with Rs 50 of their own vouched money.

| Step | Leaves | Comes in | Net so far | Why it is allowed |
|--------------------------------|--------|----------|------------|--------------------------------|
| Thief sends their own 50 | 50 | | 50 | their own money |
| Thief brings in 200 from outside | | 200 | -150 | |
| Thief sends that 200 out | 200 | | 50 | vouched, they paid it in |
| Thief steals 100 | 100 | | 150 | empties the allowance |
| Five hours pass, thief steals 50 more | 50 | | 200 | the refill |
| Thief tries more | 0 | | 200 | waits |

Net 200 is exactly 50 + 100 + 50. Moving 200 in a circle gained nothing.

## Why it is always true

Two facts hold at the start and after every rule.

1. *Vouched money is never created from nothing.* It appears only when money arrives, and every arrival is counted against the thief. So whatever leaves as vouched was theirs or was paid in.
2. *The allowance never gives out more than its size plus its refill.* Everything unvouched comes from it.

Add the two and you have the promise. The formal version is in the paper.

## How it was checked

- **By a solver.** Z3 tested every rule for every possible amount at once and found no way to break either fact. It also rejected four rules that we broke on purpose, which shows that the check can fail when it should.
- **By trying everything in a small world.** Two hostile banks, one honest bank and a few rupees. All 26,286 possible situations were visited. No violation was found, and the thief reached the limit exactly, so the promise cannot be made stronger for these rules.
- **In every simulated theft.** No violation in any run of the final design.

## What the promise depends on

| It assumes | If that is wrong |
|--------------------------------|--------------------------------------------------|
| Honest customers' keys are not used by the thief | Their vouched money can be stolen. At 90 percent vouched, customers together hold about 850 hours of it, a hundred times what the allowance gives |
| Arrived money is final | The thief spends it and takes it back. The solver confirms that this breaks the promise |
| The gate itself is not hacked | No promise at all |
| The outside approver is not fooled | Each wrong yes adds that payment to the loss |
| Card and cash spending is reported, or is recent | An account that was emptied by card can still send its old vouched amount |

## The floor: what a gate must risk

Think of a thousand customers with no proof who together send Rs 10 lakh on a normal Monday. A useful system lets those payments through. Now a thief controls the bank. The thief throws those payments away and sends their own, with the same amounts and times and the same missing proof. The system sees nothing different, so it lets them through. The thief has Rs 10 lakh.

No rule avoids this if it sees no difference at all. The system can make such customers wait, or find better evidence. This follows directly from what we assume, so it is an observation, not a deep result.

{{FLOOR}}

At 50 percent, our promise is about 2 percent above the floor. At 97 percent the gap is larger, because a thin stream of payments is uneven and needs relatively more room.

**One condition.** The floor assumes that stolen payments look like honest ones *in every way the system can see*, including who receives them. The limit per receiver uses exactly this gap: a thief with few receiving accounts does not look like honest customers, and the loss falls far below the floor.

# 7. The code

| File | What it does |
|--------------------|------------------------------------------------------------|
| `orders.py` | What people sign. Every field carries its length, so two different orders can never look the same |
| `allowance.py` | The limit. Two lanes, whole numbers only, no money lost to rounding |
| `gate.py` | The rules |
| `journal.py` | Writes each input to disk first and reads it back after a restart. Refuses to start if the record is missing or changed |

**The calls.** `submit` a payment, `arrive` for money coming in, `take_back` for a reversal, `register_key`, `approve` and `refuse` for the outside person, `spent_elsewhere` for card and cash reports, and `tick` to let time pass.

**Two warnings for anyone who uses it.** Only the network may call `arrive`. The guarded bank must never be able to call `register_key`.

## How it was tested

1. **96 tests** in all.
2. **A second version**, written separately from the rules in the plainest possible way, with exact fractions and no shortcuts. Both were given 2,000 random histories and had to agree on every decision. They did.
3. **50 deliberate breaks.** We damaged the library in 50 ways, one at a time. The tests noticed all 50. In an earlier round two breaks went unnoticed, and the tests were improved.
4. **A replay.** The fast simulator behind the experiments and the real library made the same decision on 1,014,041 payments: same minute, same split.
5. **Repeat runs.** 660 stored results were produced again, digit for digit.

## Speed

{{SPEED}}

One processor core, real signatures, 80 percent of payments signed. The slowest single call was 22.9 ms. After a restart the gate read back 220,001 inputs in 4.9 seconds and reached the same state.

# 8. How the experiments were done

## The made-up bank

| Property | Value |
|--------------------------------|------------------------------------------------|
| Customers | 10,000, also tested with 1,000, 3,000 and 30,000 |
| Payments | about 35,000 a week |
| Length | 14 weeks: 4 to fill accounts, 4 to learn normal flow, 4 quiet test weeks, 2 for the theft |
| Income | 65 percent paid monthly on a shared payday, the rest irregularly |
| Money the network cannot see | cash and loans |
| Payments inside the bank | 15 percent |
| Weekends | about a third as busy as weekdays |
| Rule | nobody spends money they do not have |

The vouched share is not typed in. It comes out of how many customers have keys and how many are paid through the network.

## The thief

The thief knows every rule and setting, controls the bank, and owns 50 real accounts plus as many fake ones as they like. Stolen payments go first in every minute, which favours the thief. The 55 strategies combine:

- start: Saturday 1 AM or Monday 10 AM
- source: own accounts with signatures, any customer without signatures, or both
- size: ordinary, tiny, or just under the limit for large payments
- pace: a flood at 20 times normal, normal pace, or a quarter of it
- and one more that also moves the thief's own money in circles

Each method is scored on the strategy that hurts it most.

## The rivals and their settings

{{RIVALS}}

**How they were tuned.** Every method was tried with many settings on five separate made-up banks. A setting was allowed only if at most 1 percent of payments were more than an hour late in quiet weeks. Among those, we took the one with the smallest worst loss. The final test used 30 banks that tuning never saw. For HeistWall the 1 percent is counted over unvouched payments only, which is stricter than for the rivals.

# 9. Results

## The main result

![Loss in a two-day theft. Lower is better.](../paper/figures/share.pdf){width=62%}

{{MAIN}}

Square brackets show the range that chance between made-up banks can explain, at 95 percent. They say nothing about how close our traffic is to a real bank.

**How to read it.**

- Loss falls almost in a straight line as more money can be vouched for. HeistWall does not beat rate limiting. It shrinks the part that has to be limited.
- At 0 percent the net limit is a little better than ours.
- Below about 37 percent vouched the gain is under 1.5 times.
- The net limit swings widely. When a payday falls inside the theft, arriving wages make room for stolen payments.
- No control, a cap per payment and a one-hour delay all lost the full 960 hours. The thief just sends more, smaller payments. A limit per account alone lost 630.

## Every thief strategy

{{STRATFIG}}

{{STRATEGIES}}

Average over 30 made-up banks. Hours of normal flow. The last two columns are the final design at 50 and 90 percent vouched. The worst strategy uses **both** lanes. That is the kind we had forgotten in the first round.

**A slow thief is different.** At a quarter of the normal pace, using both kinds of account, the plain limit loses 12.6 hours and HeistWall 11.7 at 50 percent vouched. The gain almost disappears, because a slow thief stays under both limits. At 90 percent it is still about half, 6.0. A patient thief must be caught some other way.

## Who waits during a theft

![Honest customers during a theft, at 50 percent vouched.](../paper/figures/waits.pdf){width=60%}

{{WAITS}}

Vouched customers never wait. Customers with no proof wait a long time. Signing without funding helps only while the thief ignores the signed lane.

After a two-day theft, once the stolen payments are removed, the last honest payment leaves about 42 hours later. If nobody removes them, it had still not left when our simulation ended, 278 hours later.

## If nobody notices

![Loss when nobody notices for days.](../paper/figures/time.pdf){width=58%}

{{TIME}}

The gate buys time and nothing more. Somebody must use that time.

## What each part contributes

![Loss when one part is removed.](../paper/figures/parts.pdf){width=60%}

{{PARTS}}

## Where a rival wins

{{FEW}}

If the thief has only 50 accounts and leaves other customers alone, a plain limit joined with a limit per account is clearly better. In Bhavnagar four accounts were used. Against a thief who spreads over thousands of accounts, that rival loses 54.9 hours, no better than a plain limit. The two ideas fit together, and a real bank should run both.

## Size of the bank

{{SIZE}}

Loss does not depend on size, but service does. A bank with 1,000 customers that copies a big bank's settings delays 16 percent of unvouched payments. Tuned for itself:

{{SMALL}}

Small banks gain a little less and must give more room. They are often the victims, so this matters.

## A more careful setting

{{STRICT}}

Here we tuned for 0.3 percent late payments instead of 1. The gain falls a little and quiet weeks become calmer. We tried this after seeing a test fail, so it does not count as a pass. A bank would sensibly choose it.

## Was it luck?

{{AGAIN}}

We froze all settings and ran 30 banks that nobody had used. The answers are the same.

## Does it depend on our invented traffic?

{{TRAFFIC}}

We changed one property at a time and tuned both methods again. The gain hardly moves. These runs used a smaller set of settings, which favours HeistWall by about 4 percent, and 10 banks each.

## What the repairs cost honest customers

{{COST}}

**Warning about the 45-day row.** It shows no cost only because no expiry date falls inside our four test weeks. It proves nothing. Our customers also do not save. People with savings would lose vouched balance.

## A limit per receiver

We added this rule after everything above, with new tests written before each run. Money is only gone once it reaches an account at another bank, and such accounts are hard to get. So each receiver has a small limit for money that nobody vouches for. Vouched money does not count. Billers get a larger limit, but only from the outside approver.

Loss in hours. Both methods are tuned to the same target, at most 1 percent of all payments late.

| Receivers the thief has | Plain limit | Plain limit + receiver rule | HeistWall 50% | HeistWall 50% + rule | HeistWall 90% + rule |
|---|---|---|---|---|---|
| 10 | 52.3 | 0.5 | 28.4 | **0.3** | **0.2** |
| 50 | 52.3 | 2.5 | 28.4 | **1.7** | **1.1** |
| 127 | 52.3 | 6.3 | 28.4 | **4.4** | **2.8** |
| 300 | 52.3 | 14.0 | 28.4 | **10.0** | **5.6** |
| 1000 | 52.3 | 40.4 | 28.4 | **26.9** | **7.0** |
| 3000 | 52.3 | 52.8 | 28.4 | **28.0** | **7.0** |
| no limit | 52.3 | 52.8 | 28.4 | **28.0** | **7.0** |

The bound: a thief with one hostile bank nets at most their own money plus the smaller of two sums, the shared allowance or the limits of all their receivers. Z3 checked it and no run broke it.

**Be careful with this result.** Most of the gain comes from the receiver rule itself, so a bank without any evidence should use it too. Customers without evidence pay for it: 1.6 percent of their payments are late in quiet weeks. With our older and stricter service target the plain limit with the rule is better than HeistWall by a fifth. If the thief has thousands of accounts the rule does nothing, and two hostile banks defeat it. So does a thief who can get goods or cash from approved billers: then the loss is 28.5 hours again. Six of 16 new tests failed. All are in research/16-receivers-results.md.

# 10. How we broke our own design

{{BREAKS}}

All nine now have a repair and a test. A second review on 25 December found six more faults in the code, now fixed. The worst let one signature pay twice. They are listed in research/12-second-review.md. None changes the results. Two of the first nine deserve more detail.

## The repair that was worthless

One account could fill the signed lane, so we made accounts take turns. The worst loss at 50 percent fell from 28.4 to 18.8 hours. It would have turned a failed test into a pass. Then we asked what a thief who knows this rule would do. A thief who controls the bank can open accounts for people who do not exist.

{{FAKES}}

With 500 fake accounts the gain is gone. We keep the rule, since it costs nothing, and we count no gain for it.

## Where the trust went

If the bank can register its own keys for customers who have none, those customers' next incoming money can be stolen as vouched. This was measured before the seven-day wait existed, at 34 percent vouched:

{{ENROL}}

In the worst single bank the loss was 266 hours, because payday fell inside the theft. The promise without this trick was 38.7. The seven-day wait gives customers time to object, but only if somebody tells them, through a channel the bank does not control.

This is the most important weakness. Whoever runs key registration holds the real power.

## Our own mistakes

- **The first results were too good:** 2.85 times at 50 percent and 9.87 at 90. No thief had filled both lanes at once. It beat simple theory, so we looked, fixed the thief, and one test went from pass to fail. The wrong numbers are kept in `results/superseded`.
- **A false alarm:** the promise once looked broken. The thief's test accounts had real salaries, and spending them was counted as theft.
- **A missing feature:** the outside approver could say yes but not no.
- **Wrong descriptions of two sources** in the first draft of the paper. Opening them again caught it.
- **The floor was first stated too widely.** It now names its condition.
- **An existing tool was missed** until the review: net debit caps in payment systems.

# 11. The eight tests fixed in advance

We wrote these down before any experiment and did not move them.

| Test | Asked for | Got | Result |
|----|-----------------------------|------------------|-------------|
| T1 | the loss limit holds in every run | no violation | held |
| T2 | more than 2 times better at 50 percent | 1.84 | **failed** |
| T3 | more than 5 times better at 90 percent | 6.81 | held |
| T4 | under 0.1 percent of vouched payments a minute late in a flood | 0 | held |
| T5 | at most 1 percent of unvouched payments late in quiet weeks | 1.29 percent at 90 | **failed** |
| T6 | median under 1 ms, 99 of 100 under 5 ms, 2,000 a second | 0.30, 0.54 and 3,264, saving each to disk | held |
| T7 | 80 percent of signed, unfunded payments on time in an unsigned flood | 99.6 percent | held |
| T8 | no gain expected at 0 percent | slightly worse | as predicted |

**About T2.** The floor explains it. At 50 percent, half the flow must be limited, so about twice is the most a gate with this evidence can gain. We understood this only while writing the paper.

**About T7.** It passed but was badly written. If the thief also floods the signed lane, 99 percent of those payments are late.

# 12. What is not known

| Open point | Why it matters | How to find out |
|------------------------------|--------------------------------|--------------------------------|
| The vouched share of a real bank | It decides everything. Under a third, a plain limit is the better choice | Ask a bank or network for totals, see section 14 |
| Real traffic | Ours is invented | Replay past payments without names |
| Savers | Old money stops counting | Real balance histories |
| How many receiving accounts a thief can get | The limit per receiver rests on it | Case files of police and networks |
| Safe key registration | All trust ends there | Design work with a payment operator |
| The human approver | Ours never makes mistakes | Tests with people |
| Several hostile banks at once | Covered only by the proof and the small world | A larger simulator |
| Attacks on the gate, and privacy | It sees who pays whom and becomes a target | Security and privacy review |
| Law and regulation | Not studied at all | A lawyer and the regulator |

# 13. How it compares with existing work

{{PRIOR}}

**Closest of all:**

- **Rules for blockchain bridges** (Liu and others, 2024). Money out must match money in. It works because both sides are public. In a bank, cash, loans and inside transfers cannot be seen from outside, so the rule cannot simply be copied.
- **Net debit caps**, for example in India's bill payment system. They limit how much a participant may send beyond what it receives. They exist for settlement risk and leave room for growth, so they are not tuned against theft. This is the natural place to add evidence.
- **Wormhole's flow-cancelling governor** (2024). The same idea between blockchains. It counts a chain as a whole and does not ask who ordered a payment.
- **Injective's outflow guard** (November 2026). A blockchain exchange. Its public code has a switch, off by default, that caps the net value leaving in any 24 hours at a share of what was held. We read the definitions, not the part that enforces them. It is a net limit, like Wormhole's.
- **Swift Payment Controls.** Already outside the bank, already able to hold one payment. The product page speaks of unusual patterns. It does not mention whether the money exists or whether the customer signed.
- **IWAP** (Syed and others, November 2026). Checks customer intent outside a hacked crypto exchange. Missing evidence means the payment is held. We let it use an allowance.
- **Bridge security lessons** (Ahmadvand and others, November 2026). States the loss of a rate limit as a starting size plus rate times time. Our promise has the same form, but only for what cannot be vouched for.
- **Brazil's rule of 2025.** A cap of R$15,000 per payment for institutions that connect through a provider, with an exemption for those that, among other things, keep their keys to themselves and check payments before signing. The same bargain: better evidence earns freedom.

**What may be claimed:** a new combination with a proved limit, in which a hostile bank can neither set nor lift the limits. **What may not be claimed:** the first rate limit, the first check outside a bank, the first limit per receiver, or "never existed before". Brazil's Resolution 639 of 18 December 2026 limits how fast newly received money can be used, and a patent application with a 2011 priority date has thresholds assigned to a receiver. Our own searches missed both; an outside review found them.

# 14. How it could be used for real

This section is a proposal. None of it has been tested.

## Who does what

| Party | Job |
|------------------------|----------------------------------------------------------|
| Payment network | Runs the gate, reports arrivals, keeps the journal |
| Key service, not the bank | Registers customer keys and tells customers about every change |
| Bank | Sends payments with the customer's signature attached |
| Customer | Approves payments with their own key |
| Outside approver | Looks at large unvouched payments |
| Regulator | Sets the rules for allowances and who may approve growth |

## Five stages

1. **Measure.** Count, block nothing. Find the vouched share.
2. **Watch.** The gate runs beside the network and writes down what it would have done. Check how often it would have delayed honest payments.
3. **Limit loosely.** Turn on the allowance with plenty of room, together with a limit per account.
4. **Tighten.** As customers register keys, lower the allowance step by step.
5. **Share.** Let other banks and networks report card and cash spending.

## Measuring the vouched share

This is the most important next step, and it needs only totals. For one month:

    for each account, keep V = 0
    when money arrives from another bank:      V = V + amount
    when money leaves to another bank:
        covered = min(amount, V)
        V = V - covered
        total_covered = total_covered + covered
        total_sent    = total_sent + amount

    answer = total_covered / total_sent

This gives the *funded* share, as if every customer had a key. It is the best case. Multiply by the share of money sent by customers who would register a key to get a first guess. Start with a few weeks that you do not count, so that accounts can fill. No names need to leave the bank.

- Under 37 percent: stop. A plain limit is simpler and about as good.
- 35 to 60 percent: useful, about 1.5 to 2 times better.
- Above 75 percent: strong, more than 3 times better.

## Choosing the settings

In our tests the best refill was 1.0 to 1.25 times the bank's normal unvouched flow, with a size of one to four hours of it for a bank with 10,000 customers. Learn the normal flow from weeks that people have checked. A thief who is already inside would teach the gate wrong numbers.

# 15. Hard questions, and honest answers

**1. Isn't this just a rate limit?** Partly, yes. The new part is that evidence decides *what* is limited. The gain comes from shrinking the limited part, not from a better limit.

**2. Why not block everything without proof?** Because customers without keys or with cash income would lose service on the first day.

**3. The thief can steal customer keys.** Then the promise fails for those customers. The gate protects against a hacked bank, not a hacked phone.

**4. What about people who are tricked into paying?** Not covered. They sign the payment themselves. In India this is the larger problem: people reported Rs 22,931 crore of digital payment fraud in 2025, and the central bank says most cases are of this kind.

**5. What if the gate is hacked?** Then there is no protection. It should be small, separate and watched. The journal makes changes visible afterwards.

**6. Who registers the keys? Isn't that just another bank to hack?** Yes, this is the real weak point. It is a smaller job than running a bank, it can require the customer's presence, and it can warn customers. But it must be guarded.

**7. Your data is invented. Why should I believe the numbers?** Do not rely on the exact numbers. The proof does not depend on the data. The pattern, loss in proportion to the unvouched share, held for ten kinds of traffic. The real numbers need real data.

**8. Two of your tests failed. Doesn't that kill it?** One asked for about the theoretical maximum. The other shows that a small allowance is uneven, and a more careful setting fixes most of it at a small cost. Both are reported as failures.

**9. A limit per account beat you.** Yes, against a simple thief. It gives almost nothing against one who uses many accounts. Run both.

**10. Could a thief slowly raise the limit?** At most by 25 percent before somebody outside must agree. Before that rule it doubled in 14 weeks.

**11. What if a customer's real money is stuck?** It is never lost or refused in silence. It waits, or the order expires and can be sent again. Vouched payments never wait.

**12. Does AI matter here?** AI makes break-ins faster and cheaper, so there is less time for people to react. HeistWall works without waiting for a person and without guessing who is a thief. It does not use AI itself.

**13. Why not let an AI model spot the theft?** A thief can send ordinary amounts at ordinary times. The floor says that when payments look the same, no detector can separate them. A model could help by adding evidence, for example about receivers.

**14. Does it work with UPI or NEFT?** Not studied. The idea needs three things from a network: it sees arrivals per account, it can check a customer's signature, and it can hold a payment for a while. Instant payments leave little room for holding.

**15. What would change your mind about the whole idea?** A real bank with under a third of its money vouchable, or a published system that already does this.

# 16. What to research next

1. **Measure the vouched share** at one modern institution. The old Czech bank gave 30.6 percent, too little. Without a better figure, more simulation adds little.
2. **More evidence about receivers.** A limit per receiver already goes below the floor when receivers are few. Next: how many accounts can a patient thief collect, and does the age of an account or an earlier payment help when the thief prepares for months?
3. **Key registration.** Compare designs by asking how many false keys a hacked bank can create before somebody notices.
4. **Both limits together.** Join HeistWall with a limit per account and tune them as one. We tested them apart.
5. **Several hostile banks** in the simulator, with different start times.
6. **Unevenness at high shares.** At 97 percent our promise is 4.1 hours against a floor of 1.5. Can banks pool their allowances to close that gap?

# 17. How to explain it

**In one sentence.** A gate outside the bank lets proven money through and gives everything unproven one small shared path, so a hacked bank can lose only a known amount.

**In thirty seconds.** When a bank is hacked, the thief speaks with the bank's voice, so the network believes everything. We ask two things that the bank cannot fake: did the customer sign, and did we see this money arrive. If yes, it goes. If not, it shares a small allowance. We proved the most a thief can take. In simulation that is 1.8 to 6.8 times less than the best ordinary limit, depending on how much money can be proven.

**The picture to use.** A stadium with two entrances. People with a ticket that the *organiser* issued walk straight in. Everyone else uses one narrow gate. If a guard is bribed, he can only let people through the narrow gate, a few at a time.

**What to admit before you are asked.** The data is invented, two tests failed, and the trust moves to key registration.

# 18. How to run it

    pip install -e ".[dev]"
    python examples/quickstart.py     # the first and last story
    make test                         # 96 tests
    make breaks                       # 50 deliberate breaks
    make proof                        # the machine-checked proof
    make check                        # the paper's numbers against the results
    make smoke                        # one-minute benchmark
    make bench                        # everything, about 90 minutes, needs gcc

| Folder | What is in it |
|-------------|----------------------------------------------|
| `src/` | the library |
| `tests/` | tests, the second version, the deliberate breaks |
| `proof/` | the machine proof |
| `bench/` | simulator, rivals, thieves, figures |
| `results/` | raw output behind every number |
| `paper/` | the paper |
| `research/` | notes from each step |

**Before you publish.** Decide the licence, the authors and the affiliation. Check the AI policy of the journal or conference, because AI did much of this work and many require you to say so. The project was first called VouchGate and was renamed HeistWall on 25 December 2026, because five GitHub projects already used the old name. This is not a trademark check.

# Appendix A. What is true and false in the video transcript

Most named events are real. Six details need correcting.

{{CORRECTIONS}}

**Every claim.** Grades: **A** means we opened a primary source. **B** means several independent outlets agree, mostly read as search extracts. **C** means one secondary source. Numbers in square brackets are links in Appendix D.

{{FACT}}

**What we could not find out**

{{UNKNOWN}}

\newpage

# Appendix B. All fifteen ideas

{{IDEAS}}

\newpage

# Appendix C. The other problems, ranked

{{RANKS}}

We worked on problem 1 only.

# Appendix D. Sources

"Opened" means we read the page. "Extract" means we saw only a search extract. None of the sources cited in the paper is extract-only.

{{SOURCES}}

# Appendix E. All 55 thief strategies

Hours lost in a two-day theft, average of 30 made-up banks. Number 36 is negative for the plain limit because the thief's own money gets stuck in the queue.

{{STRATALL}}
