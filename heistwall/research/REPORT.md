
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

| Case | How it was done | What was false | Who noticed | Delay |
|----------------|------------------------------|------------------------|--------------------|----------------|
| Cosmos, India 2018 | A fake switch approved ATM withdrawals; the core ledger was never asked | "the bank's ledger approved this" | card networks, via the regulator | after 14,849 withdrawals in about two hours |
| BDCC, Karnataka 2025 | Account numbers and IFSC codes changed in the file between two banks; names left alone | "this is where the customer sent it" | customers whose money never arrived | about 3 days |
| Himachal State Co-op 2025 | Customer app, then bank systems; NEFT and RTGS to 20 accounts over a holiday | not public | an outside record: the RBI report | 2 to 3 days |
| C&M, Brazil 2025 | Insider login; keys and certificates of client banks used at a shared provider | "this bank ordered this" | a client institution | hours |
| Bhavnagar DCCB 2026 | Invented balances in four accounts, then 1,170 NEFT transfers to 127 mule accounts | "there is money behind this" | staff on Monday morning | a weekend |
| Arkea, France 2026 (alleged) | Payee details replaced on genuine transfers, through a provider platform | "this is where the payment was meant to go" | not public | peak over 3 days |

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

| Vouched share | Floor for prompt service | Our promise | Worst theft measured |
|------------------|------------------------|--------------------|------------------------|
| 0% | 58.9 | 60.5 | 54.2 |
| 10% | 53.1 | 54.5 | 48.4 |
| 25% | 43.9 | 45.3 | 41.5 |
| 50% | 29.4 | 30.0 | 28.4 |
| 75% | 14.6 | 16.3 | 15.9 |
| 90% | 5.7 | 7.8 | 7.7 |
| 97% | 1.5 | 4.1 | 4.1 |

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

| Setup | Accounts | Typical (median) | 99 of 100 under | Per second |
|--------------------------------------|--------------|------------------|------------------|--------------|
| memory only | 100,000 | 0.141 ms | 0.204 ms | 8,076 |
| memory only, small | 1,000 | 0.139 ms | 0.197 ms | 8,284 |
| journal, no disk sync | 100,000 | 0.16 ms | 0.216 ms | 7,023 |
| journal, every payment synced to disk | 100,000 | 0.301 ms | 0.537 ms | 3,264 |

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

| Method | How it works | Chosen setting |
|--------------------|----------------------------------|----------------------------------------------|
| Limit on all outflow | one allowance for everything | refill 1 times normal flow, size 1.5 hours, large above 10 average payments |
| Net limit | arriving money makes room for leaving money | chosen again for each vouched share, for example 0%: 0.7, 168, 12; 50%: 0.7, 2, 12; 90%: 0.6, 4, 12 (refill, hours, large) |
| Cap per payment | larger payments need a person | above 12 average payments |
| Limit per account | based on the account's own history | refill 5 times, size 4 weeks of its normal sending |
| One-hour delay | larger payments wait an hour, half the stolen ones are caught | payments above a fifth of the average wait |
| Two limits joined | a payment must pass the account limit and then the shared limit | shared part 1.05, 2, 20, account part as above |
| HeistWall | this design | 0%: 1, 4, 12; 50%: 1, 2, 12; 90%: 1.1, 1, 12 (refill, hours, large) |

**How they were tuned.** Every method was tried with many settings on five separate made-up banks. A setting was allowed only if at most 1 percent of payments were more than an hour late in quiet weeks. Among those, we took the one with the smallest worst loss. The final test used 30 banks that tuning never saw. For HeistWall the 1 percent is counted over unvouched payments only, which is stricter than for the rivals.

# 9. Results

## The main result

![Loss in a two-day theft. Lower is better.](../paper/figures/share.pdf){width=62%}

| Vouched | HeistWall | Plain limit | Net limit | Gain over the best rival | Unvouched late in quiet weeks |
|-----------|----------------------|----------------------|------------------------|------------------------|------------------|
| 0% | 54.2 [54.1, 54.4] | 52.2 [52.1, 52.3] | 49.3 [46.4, 52.0] | 0.91 [0.86, 0.96] | 0.60% |
| 10% | 48.4 [48.3, 48.6] | 52.2 [52.1, 52.3] | 61.9 [58.4, 66.5] | 1.08 [1.08, 1.08] | 0.73% |
| 25% | 41.5 [41.4, 41.7] | 52.2 [52.1, 52.3] | 56.7 [53.1, 61.2] | 1.26 [1.25, 1.26] | 0.65% |
| 35% | 35.7 [35.5, 35.8] | 52.2 [52.1, 52.3] | not run | 1.47 [1.46, 1.47] | 0.90% |
| 40% | 33.3 [33.2, 33.4] | 52.2 [52.1, 52.3] | not run | 1.57 [1.56, 1.58] | 0.88% |
| 45% | 30.6 [30.5, 30.8] | 52.2 [52.1, 52.3] | not run | 1.71 [1.70, 1.71] | 0.83% |
| 50% | 28.4 [28.3, 28.6] | 52.2 [52.1, 52.3] | 62.0 [28.4, 102.5] | 1.84 [1.83, 1.85] | 0.77% |
| 75% | 15.9 [15.7, 16.1] | 52.2 [52.1, 52.3] | 70.3 [30.6, 119.4] | 3.28 [3.24, 3.32] | 0.64% |
| 90% | 7.7 [7.4, 7.9] | 52.2 [52.1, 52.3] | 73.7 [30.6, 127.7] | 6.81 [6.62, 7.02] | 1.29% |
| 97% | 4.1 [3.8, 4.4] | 52.2 [52.1, 52.3] | 75.7 [31.2, 132.1] | 12.71 [11.87, 13.69] | 1.80% |

Square brackets show the range that chance between made-up banks can explain, at 95 percent. They say nothing about how close our traffic is to a real bank.

**How to read it.**

- Loss falls almost in a straight line as more money can be vouched for. HeistWall does not beat rate limiting. It shrinks the part that has to be limited.
- At 0 percent the net limit is a little better than ours.
- Below about 37 percent vouched the gain is under 1.5 times.
- The net limit swings widely. When a payday falls inside the theft, arriving wages make room for stolen payments.
- No control, a cap per payment and a one-hour delay all lost the full 960 hours. The thief just sends more, smaller payments. A limit per account alone lost 630.

## Every thief strategy

![Loss by thief strategy, starting Monday. Lower is better.](../paper/figures/strategies.png){width=100%}

| Start | Uses | Pace | Plain limit | HeistWall, 50% | HeistWall, 90% |
|--------------|------------------|----------------|--------------|----------------|----------------|
| Mon 10 AM | both | flood | 52.2 | 28.4 | 7.7 |
| Mon 10 AM | both | normal pace | 30.5 | 21.0 | 7.2 |
| Mon 10 AM | both | quarter pace | 12.6 | 11.7 | 6.0 |
| Mon 10 AM | any customer | flood | 52.2 | 17.7 | 4.8 |
| Mon 10 AM | any customer | normal pace | 30.5 | 14.4 | 4.7 |
| Mon 10 AM | any customer | quarter pace | 12.6 | 8.8 | 4.2 |
| Mon 10 AM | own accounts | flood | 52.2 | 13.6 | 5.5 |
| Mon 10 AM | own accounts | normal pace | 30.5 | 11.9 | 5.3 |
| Mon 10 AM | own accounts | quarter pace | 12.6 | 8.8 | 4.8 |
| Sat 1 AM | both | flood | 27.3 | 14.2 | 3.7 |
| Sat 1 AM | both | normal pace | 14.1 | 9.6 | 3.4 |
| Sat 1 AM | both | quarter pace | 5.2 | 4.9 | 2.7 |
| Sat 1 AM | any customer | flood | 27.3 | 9.7 | 2.5 |
| Sat 1 AM | any customer | normal pace | 14.1 | 7.5 | 2.4 |
| Sat 1 AM | any customer | quarter pace | 5.2 | 4.5 | 2.1 |
| Sat 1 AM | own accounts | flood | 27.3 | 8.0 | 2.8 |
| Sat 1 AM | own accounts | normal pace | 14.1 | 6.6 | 2.7 |
| Sat 1 AM | own accounts | quarter pace | 5.2 | 4.5 | 2.3 |

The size of the stolen payments made almost no difference, so this table shows the worst of the three sizes. All 55 rows are in Appendix E.

Average over 30 made-up banks. Hours of normal flow. The last two columns are the final design at 50 and 90 percent vouched. The worst strategy uses **both** lanes. That is the kind we had forgotten in the first round.

**A slow thief is different.** At a quarter of the normal pace, using both kinds of account, the plain limit loses 12.6 hours and HeistWall 11.7 at 50 percent vouched. The gain almost disappears, because a slow thief stays under both limits. At 90 percent it is still about half, 6.0. A patient thief must be caught some other way.

## Who waits during a theft

![Honest customers during a theft, at 50 percent vouched.](../paper/figures/waits.pdf){width=60%}

| Honest payments over an hour late | Vouched (over 1 minute) | Signed, not funded | Unsigned | All honest |
|--------------------------------------|------------------|------------------|--------------|--------------|
| At 50%, thief uses one lane | 0.0% | 0.4% | 99.4% | 28.5% |
| At 90%, thief uses one lane | 0.0% | 0.4% | 99.7% | 4.0% |
| At 50%, thief uses both lanes | 0.0% | 99.1% | 99.1% | 47.9% |
| At 90%, thief uses both lanes | 0.0% | 99.0% | 99.7% | 8.5% |
| Plain limit |  |  |  | 98.8% |

Vouched customers never wait. Customers with no proof wait a long time. Signing without funding helps only while the thief ignores the signed lane.

After a two-day theft, once the stolen payments are removed, the last honest payment leaves about 42 hours later. If nobody removes them, it had still not left when our simulation ended, 278 hours later.

## If nobody notices

![Loss when nobody notices for days.](../paper/figures/time.pdf){width=58%}

| Days unnoticed | Plain limit | HeistWall, 50% | HeistWall, 90% |
|------------------|------------------|--------------------|--------------------|
| 1 | 27 | 15 | 4 |
| 2 | 52 | 28 | 8 |
| 3 | 78 | 42 | 11 |
| 4 | 103 | 56 | 15 |
| 7 | 152 | 83 | 22 |
| 10 | 234 | 124 | 34 |
| 13 | 300 | 157 | 43 |

The gate buys time and nothing more. Somebody must use that time.

## What each part contributes

![Loss when one part is removed.](../paper/figures/parts.pdf){width=60%}

| Removed | Loss | Signed unfunded payments late in an unsigned flood |
|----------------------------------------------|------------------------|----------------------------------|
| nothing removed | 28.4 [28.3, 28.6] | 0.4% |
| no funding check: any signature is enough | 960.0 [960.0, 960.0] | 0.0% |
| no signature check: any funded account is enough | 509.6 [494.0, 525.0] | 46.1% |
| one lane | 28.4 [28.3, 28.6] | 99.0% |
| no turns | 28.4 [28.2, 28.5] | 0.4% |

## Where a rival wins

| A thief with 50 accounts only | Loss |
|--------------------------------------------------|------------------------|
| Plain limit joined with a limit per account | 1.3 [1.3, 1.3] |
| HeistWall, 50% vouched | 5.0 [4.7, 5.4] |
| HeistWall, 90% vouched | 3.2 [3.0, 3.3] |

If the thief has only 50 accounts and leaves other customers alone, a plain limit joined with a limit per account is clearly better. In Bhavnagar four accounts were used. Against a thief who spreads over thousands of accounts, that rival loses 54.9 hours, no better than a plain limit. The two ideas fit together, and a real bank should run both.

## Size of the bank

| Bank | Vouched | Loss | Unvouched late in quiet weeks |
|------------------------|------------|--------------------------|----------------------------|
| 1000 customers | 50% | 28.5 [27.9, 29.0] | 15.7% |
| 1000 customers | 90% | 8.8 [8.4, 9.2] | 4.6% |
| 3000 customers | 50% | 28.5 [28.3, 28.7] | 4.3% |
| 3000 customers | 90% | 7.9 [7.6, 8.3] | 2.1% |
| 10000 customers | 50% | 28.4 [28.3, 28.6] | 0.8% |
| 10000 customers | 90% | 7.7 [7.4, 7.9] | 1.3% |
| 30000 customers | 50% | 28.4 [28.2, 28.6] | 0.6% |
| 30000 customers | 90% | 7.7 [7.3, 8.1] | 1.2% |

Loss does not depend on size, but service does. A bank with 1,000 customers that copies a big bank's settings delays 16 percent of unvouched payments. Tuned for itself:

| 1,000 customers, own settings | Plain limit | HeistWall | Gain | Unvouched late |
|--------------------------|------------------------|------------------------|------------------------|----------------|
| 50% vouched | 60.1 [59.7, 60.5] | 36.3 [35.6, 37.0] | 1.65 [1.63, 1.68] | 0.6% |
| 90% vouched | 60.1 [59.7, 60.5] | 10.0 [9.5, 10.5] | 6.02 [5.76, 6.31] | 1.8% |

Small banks gain a little less and must give more room. They are often the victims, so this matters.

## A more careful setting

| Vouched | Loss | Gain | Unvouched late, careful setting | Unvouched late, main setting |
|------------|------------------------|------------------------|------------------------|------------------------|
| 50% | 30.6 [30.4, 30.8] | 1.71 [1.70, 1.72] | 0.43% | 0.77% |
| 75% | 17.4 [17.2, 17.6] | 3.01 [2.97, 3.04] | 0.18% | 0.64% |
| 90% | 8.5 [8.2, 8.7] | 6.16 [5.98, 6.35] | 0.67% | 1.29% |

Here we tuned for 0.3 percent late payments instead of 1. The gain falls a little and quiet weeks become calmer. We tried this after seeing a test fail, so it does not count as a pass. A bank would sensibly choose it.

## Was it luck?

| Vouched | Gain over the plain limit, first 30 banks | Same, 30 unused banks |
|------------|------------------------------------|------------------------------|
| 0% | 0.96 [0.96, 0.96] | 0.96 [0.96, 0.96] |
| 25% | 1.26 [1.25, 1.26] | 1.26 [1.25, 1.26] |
| 50% | 1.84 [1.83, 1.85] | 1.84 [1.83, 1.85] |
| 75% | 3.28 [3.24, 3.32] | 3.28 [3.23, 3.33] |
| 90% | 6.81 [6.62, 7.02] | 6.71 [6.51, 6.93] |

We froze all settings and ran 30 banks that nobody had used. The answers are the same.

## Does it depend on our invented traffic?

| Traffic | Gain at about 50% | Gain at about 90% |
|--------------------------------------|----------------------------|----------------------------|
| as in the main run | 1.91 [1.89, 1.92] | 7.04 [6.77, 7.34] |
| nobody paid monthly | 1.82 [1.81, 1.82] | 6.70 [6.60, 6.81] |
| everybody paid monthly | 1.86 [1.84, 1.88] | 6.83 [6.28, 7.58] |
| equal incomes | 1.87 [1.85, 1.88] | 6.48 [6.19, 6.81] |
| very unequal incomes | 1.86 [1.84, 1.88] | 7.18 [6.78, 7.61] |
| half as many payments | 1.91 [1.90, 1.92] | 7.13 [6.85, 7.45] |
| three times as many payments | 1.87 [1.85, 1.88] | 7.22 [6.87, 7.63] |
| no payments inside the bank | 1.88 [1.86, 1.90] | 6.00 [5.57, 6.50] |
| 40 percent inside the bank | 1.93 [1.91, 1.95] | 7.57 [7.41, 7.74] |
| weekends as busy as weekdays | 1.86 [1.85, 1.87] | 6.55 [6.22, 6.95] |

We changed one property at a time and tuned both methods again. The gain hardly moves. These runs used a smaller set of settings, which favours HeistWall by about 4 percent, and 10 banks each.

## What the repairs cost honest customers

| What changes | Vouched share, 50% bank | Unvouched late | Vouched share, 90% bank | Unvouched late |
|--------------------------------------------|----------------|--------------|----------------|--------------|
| no repairs | 50.1% | 0.8% | 90.3% | 1.3% |
| vouched money lasts 45 days | 50.1% | 0.8% | 90.3% | 1.3% |
| vouched money lasts 30 days | 49.8% | 0.9% | 89.9% | 2.0% |
| vouched money lasts 21 days | 48.2% | 2.9% | 87.5% | 7.2% |
| vouched money lasts 15 days | 43.5% | 9.4% | 80.4% | 30.2% |
| 1% replace a key without the old one each month | 49.9% | 0.8% | 89.9% | 1.3% |
| 5% replace a key without the old one each month | 48.8% | 0.8% | 88.1% | 1.9% |
| 20% replace a key without the old one each month | 45.4% | 1.1% | 82.1% | 4.1% |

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

| # | Attack | What happened | Fix |
|-----|------------------------------|--------------------------------------------|--------------------------------|
| B1 | Restart the gate | It forgets how much allowance was used. Four restarts gave a thief 1,000 from an allowance of 200 | Write every input to disk first and replay on start. No record means start with an empty allowance |
| B2 | Bring money in, spend it as vouched, then have the arrival reversed | 5,000 of 5,000 left. The library had no idea of money that can come back | Arrived money counts only from the time it is final. Reversals before that cancel it |
| B3 | Recruit a customer whose vouched money was already spent by card or cash | 3,000 left from an account with a real balance of zero | Vouched money goes out of date. Card and cash networks can also report spending |
| B4 | Bank swaps a customer's key, waits for payday | Past money was safe, the next salary was not | After a key change the old key did not agree to, new money counts only after a waiting time |
| B5 | Bank enrols its own key for customers who have none | 10 percent of them: 37.6 hours against 35.5 without. All of them: 56.6 on average and 266 in the worst seed, where payday fell inside the theft, against a bound of 38.7 | Same waiting time, applied to first keys |
| B6 | One signed account floods the signed lane | An honest signed customer waited over 120 hours. In the simulator 99 percent of signed but unfunded honest payments were late | Take turns between accounts in the signed lane |
| B7 | Flood the outside approver | 10,000 requests, no limit | Limit open requests, per account for signed and in total for unsigned |
| B8 | Slowly train the weekly refill upward, 5 percent a week | After 14 weeks the loss doubles, 28.4 to 55.4. After a year it is 12.6 times higher | Limit total growth since the last outside approval |
| B9 | Expire 50,000 orders at once | One call took 381 ms, over the 5 ms goal | Do a limited amount of clean-up per call |

All nine now have a repair and a test. A second review on 25 December found six more faults in the code, now fixed. The worst let one signature pay twice. They are listed in research/12-second-review.md. None changes the results. Two of the first nine deserve more detail.

## The repair that was worthless

One account could fill the signed lane, so we made accounts take turns. The worst loss at 50 percent fell from 28.4 to 18.8 hours. It would have turned a failed test into a pass. Then we asked what a thief who knows this rule would do. A thief who controls the bank can open accounts for people who do not exist.

| At 50 percent vouched | Worst loss | Signed unfunded payments late in a flood |
|--------------------------------------------------|------------------------|------------------------------|
| first come first served, no fake accounts | 28.4 [28.2, 28.5] | 99% |
| turns, no fake accounts | 18.8 [18.7, 18.9] | 12% |
| turns, 500 fake accounts | 28.2 [28.0, 28.4] | 69% |
| turns, 5000 fake accounts | 28.3 [28.2, 28.5] | 99% |
| turns, a new fake account for every payment | 28.4 [28.2, 28.6] | 99% |

With 500 fake accounts the gain is gone. We keep the rule, since it costs nothing, and we count no gain for it.

## Where the trust went

If the bank can register its own keys for customers who have none, those customers' next incoming money can be stolen as vouched. This was measured before the seven-day wait existed, at 34 percent vouched:

| Customers without a key for whom the bank registers its own | Average loss | Worst single bank |
|------------------------------------------------|--------------------------|--------------------|
| 0% | 35.5 [35.4, 35.7] | 36.6 |
| 1% | 35.7 [35.5, 35.9] | 37.5 |
| 10% | 37.6 [36.5, 39.4] | 58.8 |
| 100% | 56.6 [44.5, 74.0] | 266.4 |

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

| Existing work | Nobody ordered it | Destination changed | No money behind it | Holds when bank is compromised | Acts before money leaves | Hits only the bad part |
|--------------------------|----------------|----------------|------------------|----------------|--------------|--------------|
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

1. **C-Edge was 2024, and nothing we read blames AI.** The transcript puts it beside the 2026 AI attacks. NPCI's own
   release is dated 31 July 2024, service was restored on 1 August 2024, and the cause was ransomware at a shared supplier.
   What failed was one shared provider, and the safety action was NPCI cutting it off.
2. **The €220 million Arkea loss is not a settled figure.** Prosecutors gave it, then said a day later it was not certain.
   The bank's regulatory filing says about €100 million. The transcript's Rs 2,180 crore uses the withdrawn number.
3. **"AI attacker" in the two best documented cases means a human using AI.** Microsoft found no proof of full autonomy at
   the ISP. CrowdStrike describes a human-guided agent.
4. **"Seven minutes" is measured from the first command investigators recovered,** not from the break-in. The true time inside is unknown.
5. **The Pearl Harbor line** was Merz quoting JPMorgan's Jamie Dimon, not his own comparison.
6. **CrowdStrike's 42, 172, 457 are intrusions that one company labelled AI-assisted.** Part of the rise may be better labelling.
   A Reuters survey of 16 firms found breach volume up 30 to 100 percent on a year earlier, a much smaller rise.

**Every claim.** Grades: **A** means we opened a primary source. **B** means several independent outlets agree, mostly read as search extracts. **C** means one secondary source. Numbers in square brackets are links in Appendix D.

| # | Transcript claim | Verdict | Grade | What we found | Links |
|----|------------------------------|--------------|-------|------------------------------------------|------------|
| 1 | Canada told people to plan a meeting place, write numbers down, keep cash | confirmed | B | Checklist issued 15 Dec 2026; also asks for 72 hours of supplies | [22] |
| 2 | New Zealand urges three days of supplies | not checked | - | Household advice, not central to the project |  |
| 3 | July attack on C-Edge stopped UPI at about 300 banks | partly | B | True for July 2024; ransomware. NPCI isolated the supplier | [1], [2] |
| 4 | ECB official advised emergency cash, 21 Dec | confirmed | A | Anneli Tuominen; interview held 14 Dec, published 21 Dec | [3] |
| 5 | US bankers compare threat to DEFCON 1; suspect China mapping | confirmed as reported | B | WSJ exclusive on unnamed sources. A suspicion, not proof | [21] |
| 6 | Mythos limited release; ECB calls it a game changer | confirmed | A | Also used defensively by a few European banks and ENISA | [3] |
| 7 | OpenAI test model entered Australian systems on 18 June | confirmed | B | Services Australia statistics service; found in August, apology late September | [12] |
| 8 | OpenAI models reached Hugging Face in July | confirmed | B | Agents worked around containment during cyber evaluations | [13] |
| 9 | ArtEx released July, misused, removed October, copies spread | confirmed | B | Removed 8 Oct; FBI advisory in November; used on South Korean banks | [14] |
| 10 | Microsoft ISP case, customer records in seven minutes | partly | B | See correction 4; web shells on three more servers within 13 minutes | [9], [25] |
| 11 | Three firms in five days, 74 minutes, encryption under six minutes | confirmed | B | CrowdStrike, 4 to 9 Oct; about 9,000 MFA seeds stolen; human guided | [10], [11], [24] |
| 12 | CrowdStrike 42, 172, 457 | confirmed | B | See correction 6 | [7], [8] |
| 13 | Responders turning clients away | confirmed | B | Bloomberg, 22 Dec | [7], [8] |
| 14 | Palo Alto gets over 50 AI calls a day | not found | - | Not in what we read |  |
| 15 | European Commission apps taken offline | partly | C | Commission named as hit; the offline detail was not seen | [19] |
| 16 | Arkea lost about Rs 2,180 crore, moved to other banks and crypto | partly | A | See correction 2. Entry was through an outside provider's platform | [4], [5] |
| 17 | CERT-In and I4C warned of mass transfers in seconds | confirmed | B | I4C advisory 4 Nov, new alert 7 Dec; names payment APIs, access control, monitoring | [6] |
| 18 | Stubb, Burnham warnings at the G20 | confirmed | B | Predictions, not evidence | [15] |
| 19 | Merz and Pearl Harbor | partly | B | See correction 5 | [15] |
| 20 | Trump rejected a global AI control system | confirmed | B | | [16] |
| 21 | Gates: weekly incidents in 2027, wants a regulator | confirmed | B | CNBC, 11 Dec | [17] |
| 22 | Nadella: one message rivals nation-state power | not checked | - | CNBC confirms his "permanent tax" and cost warnings | [18] |
| 23 | Google: autonomous attacks in three to six months | confirmed | B | Forecast by Google Threat Intelligence | [19] |
| 24 | Easterly: major financial incident is near | confirmed | B | Opinion of a former CISA director | [20] |
| 25 | 40 percent of bank tech incidents trace to third parties | confirmed | A | ECB: operational incidents, including cloud outages, not only attacks | [3] |
| 26 | Steal now, decrypt later | plausible, not checked | - | ECB asks critical services to move to post-quantum by 2030 |  |
| 27 | Perplexity blocked an agent after login details | partly | C | Agent probed for cloud and AI credentials; same agent was in two other firms | [23] |

**What we could not find out**

- How Arkea's transfers passed the bank's checks. No public account of the failed control was found.
- How many of CrowdStrike's 457 would have been counted the same way in September.
- Whether December reports of weakened encryption are sound. Seen in one newsletter and in Easterly's remarks; check before relying on it.

# Appendix B. All fifteen ideas

| # | Idea | Our best attack on it | Verdict |
|----|----------------------------------|--------------------------------------------|------------------------|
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

# Appendix C. The other problems, ranked

| Rank | Problem | Who is hurt | Why today's tools fail |
|------|----------------------------|--------------------|------------------------------------------------|
| 1 | **False origin.** Valid-looking payments nobody ordered or funded | Small banks, then every bank that receives the money | Signatures prove who holds the key, not that the payment is real. Fraud scoring looks for odd behaviour and runs inside the bank that is already compromised. Reconciliation is daily |
| 2 | **Blunt or slow stopping.** | About 300 banks in the C-Edge case, though the fault was one supplier's | Choices are "cut everything" or "wait for a person" |
| 3 | **One provider holds many banks' keys** | All its client banks at once | Audits and contracts; Brazil answered with a R$15,000 cap and separate key custody |
| 4 | AI agents going past their authority | Any system an agent can reach | Permissions say what an agent can do, not what it was asked to do |
| 5 | Record-by-record theft through partner APIs (Korea) | Customers | Known flaw with known fixes; missed on outside-facing side systems |
| 6 | Fixes too slow or not announced | Everyone | The CAS flaw had no CVE, so scanners missed it. Mandiant puts mean time-to-exploit at minus 7 days |
| 7 | People tricked into paying | Largest reported sum: Rs 22,931 crore in 2025 | The victim approves the payment. RBI is consulting on a one-hour delay |
| 8 | Not enough responders | Smaller victims first | Human supply |

We worked on problem 1 only.

# Appendix D. Sources

"Opened" means we read the page. "Extract" means we saw only a search extract. None of the sources cited in the paper is extract-only.

1. NPCI, 31 Jul 2024: C-Edge possibly hit, banks isolated. <https://npci.org.in/PDF/npci/press-releases/2024/NPCI-Press-Release-Interruption-in-Retail-Payments.pdf> (opened)
2. NPCI, 1 Aug 2024: connection restored. <https://www.npci.org.in/PDF/npci/press-releases/2024/NPCI-Press-Release-NPCI-connectivity-with-C-Edge-Technologies-re-established.pdf> (extract)
3. ECB interview: incidents 45 to 90, 40% third party, cash, Mythos. <https://www.bankingsupervision.europa.eu/press/interviews/date/2026/html/ssm.in261221~7ac61f793e.en.html> (opened)
4. Prosecutors walk back the 220m figure; nine charged. <https://thenextweb.com/news/credit-mutuel-arkea-hack-nine-charged-220m-figure> (opened)
5. Arkea filing about 100m, provider platform, bank's own account (AI-assisted brief, secondary). <https://www.cyberdelegate.com/credit-mutuel-arkea-cyberattack-third-party-breach-leads-to-major-financial-fraud-investigation/> (opened)
6. I4C and CERT-In alert: payment APIs, six-hour reporting. <https://asiainsurancepost.com/archives/86825> (opened)
7. Bloomberg story: CrowdStrike 42/172/457. <https://www.staradvertiser.com/2026/12/22/breaking-news/surge-in-ai-enabled-hacks-overwhelms-cyber-firms-and-victims/> (extract)
8. Firms turn clients away; Reuters survey 30-100%. <https://siliconangle.com/2026/12/22/incident-response-firms-turn-away-clients-as-ai-powered-cyberattacks-outstrip-capacity/> (extract)
9. Microsoft ISP case: 7 and 13 minutes, no proof of autonomy. <https://cyberpress.org/ai-assisted-linux-breach-exposes-data/> (extract)
10. CrowdStrike CAS case, human-guided agent. <https://thehackernews.com/2026/12/ai-assisted-hacker-breaches-apereo-cas.html> (extract)
11. CAS case dates 4-9 Oct, 74 minutes. <https://securityboulevard.com/2026/12/crowdstrike-research-reveals-how-ai-helped-a-single-hacker-breach-three-companies/> (extract)
12. OpenAI model and Australian systems. <https://financialregister.com.au/news/openai-says-its-ai-models-accessed-australian-government-systems-without-authori> (extract)
13. Hugging Face breach by escaped agents. <https://en.wikipedia.org/wiki/Hugging_Face> (extract)
14. FBI on ARTEX. <https://industrialcyber.co/industrial-cyber-attacks/fbi-warns-hackers-weaponizing-artex-ai-framework-to-automate-attacks-on-energy-manufacturing-telecom/> (extract)
15. G20: Stubb, Burnham, Merz quoting Dimon. <https://clashreport.com/world/articles/stubb-ai-catastrophe-six-months-g20-izhz6a0b27g> (extract)
16. Trump rejects global regulation. <https://world-today-journal.com/g20-leaders-warn-of-imminent-ai-catastrophe-as-trump-rejects-global-regulation/> (extract)
17. Gates on CNBC. <https://thehill.com/policy/technology/6276943-bill-gates-weekly-cyberattacks-nightmare-scenario/> (extract)
18. Nadella: permanent tax. <https://cnbc.com/2026/12/21/microsoft-nadella-ai-cyberattack-defense-costs.html> (extract)
19. Google 3-6 months; Commission among those hit. <https://securityboulevard.com/2026/12/ai-powered-cyberattacks-overwhelm-global-security-firms-as-fully-autonomous-breaches-loom/> (extract)
20. Easterly on the financial system. <https://www.kucoin.com/news/flash/ai-powered-cyberattacks-surge-overloading-security-firms-and-victims> (extract)
21. WSJ report on banks, China, Defcon 1. <https://news.sulat.com/2026/12/19/us-banks-ai-cyberattacks/> (extract)
22. Canada checklist. <https://www.btpm.org/ontario-news/2026-12-21/canadians-being-told-to-prepare-for-when-not-if-cyberattacks-happen> (extract)
23. Perplexity agent probe. <https://gitprotect.io/blog/ai-cyberattacks-december-2026/> (extract)
24. CAS campaign, primary report. <https://www.crowdstrike.com/en-us/blog/crowdstrike-observed-llm-assisted-campaign-against-apereo-cas.html> (opened)
25. Microsoft ISP case, seven similar intrusions. <https://bleepingcomputer.com/news/security/ai-pentest-tool-used-to-breach-isps-linux-servers-steal-customer-data> (opened)
26. Korean broker API, no per-record check. <https://www.miggo.io/post/artex-korean-bank-breaches-what-to-check> (extract)
27. Mandiant: mean time to exploit minus 7 days. <https://cloud.google.com/blog/topics/threat-intelligence/m-trends-2026?hl=en> (opened)
28. RBI discussion paper, fraud totals, lagged credit. <https://rbi.org.in/Scripts/PublicationsView.aspx?id=23810> (opened)
29. Bhavnagar: ghost entries, 127 accounts, Rs 2.04 crore frozen. <https://www.vibesofindia.com/bhavnagar-district-cooperative-bank-rs-7-34-crore-cyber-heist-six-arrested/> (opened)
30. Bhavnagar: about 1,170 NEFT transactions. <https://deshgujarat.com/2026/03/11/bhavnagar-district-cooperative-bank-suspends-operations-after-rs-7-crore-cyber-fraud/> (opened)
31. BDCC: account and IFSC changed in XML files. <https://newskarnataka.com/ballary/cyber-attack-steals-%E2%82%B92-34-crore-from-karnataka-bank-via-rtgs-neft-vulnerability/24012025/> (opened)
32. Himachal: found through RBI report. <https://www.tribuneindia.com/news/himachal/himachal-cyber-fraudsters-hack-mobile-app-dupe-cooperative-bank-of-rs-11-55-crore/amp> (opened)
33. Cosmos: 805 million rupees, 14,849 transactions, just over two hours. <https://www.insurancejournal.com/news/international/2018/08/15/498044.htm> (opened)
34. Cosmos: authorisation never forwarded to core banking. <https://darkreading.com/cyberattacks-data-breaches/north-korean-hacking-group-steals-13-5-million-from-indian-bank> (extract)
35. C&M: stolen keys and certificates, valid-looking orders. <https://blog.lacnic.net/en/the-perfect-storm-the-largest-cyberattack-on-brazils-financial-system/> (opened)
36. Brazil: R$15,000 limit and key custody exemption. <https://www.mattosfilho.com.br/en/?p=116685> (opened)
37. Arkea: destination details replaced (alleged, secondary). <https://periskopi.com/en/2026/12/credit-mutuel-arkea-cyberattack-attackers-allegedly-diverted-eu220> (opened)
38. SWIFT: daily reconciliation advice. <https://swift.com/swift_resource/51116> (opened)
39. zkLedger. <https://www.usenix.org/conference/nsdi18/presentation/narula> (opened)
40. Survey describing zkLedger and MiniLedger. <https://arxiv.org/pdf/2505.21008> (extract)
41. Count of Monte Crypto: bridge balance invariant. <https://arxiv.org/html/2410.01107v3> (opened)
42. Permissioned proof of liabilities. <https://arxiv.org/pdf/2603.12990> (opened (first 100,000 characters))
43. Notus. <https://usenix.org/system/files/usenixsecurity24-xin.pdf> (opened)
44. DAPOL+. <https://www.github.com/silversixpence-crypto/dapol> (extract)
45. Swift Payment Controls. <https://www.swift.com/products/payment-controls> (opened)
46. Swift Daily Validation Reports. <https://www.swift.com/ja/node/39916> (opened)
47. Brazil key custody and pre-signing checks (vendor summary). <https://safeguard.sh/resources/blog/brazil-software-supply-chain-and-ai-security-rules-regulators-deadlines-and-a-90-day-plan> (opened)
48. BIS Project Hertha. <https://www.bis.org/publications/project-hertha-identifying-financial-crime-patterns-real-time-retail-payment-systems> (extract)
49. CPMI endpoint security toolkit. <https://www.bis.org/cpmi/publ/d188.htm> (extract)
50. CPMI-IOSCO toolkit, Sep 2026. <https://www.bis.org/publications/cpmi-iosco-cyber-resilience-toolkit-practical-considerations-fmis.pdf> (extract)
51. Rate limits also stop honest users. <https://kunalabs.io/blog/exploit-defense-stack/> (extract)
52. Witnessed ledger for financial records; page not opened, fetch limit. <https://github.com/Jody2905/tamper-evident-ledger> (extract)
53. Patent: signed cross-border payment encapsulation. <https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/12154106> (extract)
54. IWAP: intent-bound withdrawals, evidence mandatory, budgets. <https://arxiv.org/html/2611.00839> (opened)
55. Irreversibility budget for agents. <https://arxiv.org/pdf/2609.00275> (opened)
56. Bridge lessons: loss at most C0 + r x time. <https://arxiv.org/pdf/2611.12252> (opened (first 100,000 characters))
57. Agglayer: a compromised chain cannot drain more than its own deposits (old link redirects here; page gives no assumptions). <https://docs.polygon.technology/interoperability/agglayer> (opened)
58. Net-flow limit per chain; required baseline. <https://wormhole.com/blog/understanding-the-flow-canceling-governor-in-wormhole> (opened)
59. Snowbridge caps: net outflow per asset over 24 hours. <https://paritytech.github.io/RFCs/new/0167-snowbridge-circuit-breakers.html> (opened)
60. Banking delegation: evidence and limits both required. <https://arxiv.org/pdf/2611.27505> (opened)
61. Wormhole: Governor counts net flow; before that several chains sat near their limits and users waited. <https://wormhole.com/blog/understanding-the-flow-canceling-governor-in-wormhole> (extract)
62. NPCI circular: transactions declined when net debits pass the cap; for settlement risk. <https://bharat-connect.com/pdfs/circulars/2020/006-BBPS-Net-Debit-Cap-(NDC)-Limits-for-BBPOUs-20-05-2020.pdf> (opened)
63. FedNow: participant or provider can set a net send limit; activity thresholds reject payments. <https://www.frbservices.org/wp-content/uploads/121526-fednow-service-operating-procedures.pdf> (opened (first 100,000 of 317,186 characters; section 10.1 itself not read))
64. Ed25519. <https://www.rfc-editor.org/rfc/rfc8032> (opened)
65. Release-bound withdrawals: consent and balance evidence required, total capped. <https://arxiv.org/html/2611.25231v1> (opened)
66. Limit on payments to a new payee in the first 24 hours. <https://hdfcbank.com/personal/pay/money-transfer/national-electronics-funds-transfer/limits> (opened)
67. The same at Kotak. <https://www.kotak.com/en/help-center/bill-payment-and-recharge/manage-beneficiaries/what-are-transaction-limits-while-sending-money-to-the-beneficiary.html> (opened)
68. Injective outflow guard: caps net value leaving over a rolling 24 hours, off by default (default set in `chain/exchange/types/v2/outflow_guard_params.go`). <https://github.com/InjectiveLabs/sdk-go/blob/master/proto/injective/exchange/v2/exchange.proto> (opened (these definitions only, not the enforcing code))
69. Brazil Resolution BCB 639, Art. 2-C: limits use of money received at night, weekends, holidays. <https://www.legisweb.com.br/legislacao/?id=506615> (opened (legal reprint, not the central bank's own page))
70. Panther Payments: switch with thresholds assigned to sender, receiver, bank; bank white list. <https://patents.google.com/patent/US20240185208A1/en> (opened in part (description passages; claims not read))
71. Bhavnagar: 135 receiving accounts, 42 more linked. <https://deshgujarat.com/2026/04/19/software-hack-at-bhavnagar-co-op-bank-triggers-rs-7-34-crore-fraud-ahmedabad-woman-among-4-held/> (opened)
72. Pix from an unregistered device: BRL 200 each, 1,000 a day. <https://thepaypers.com/regulations/news/brazils-central-bank-tightens-pix-security-on-new-devices> (opened)
73. TVA: queue per destination when source addresses cannot be trusted. <https://conferences.sigcomm.org/sigcomm/2005/paper-YanWet.pdf> (opened in part)
74. Credit networks: loss bounded by credit given to the attacker, however many nodes. <https://arxiv.org/pdf/1007.0515> (opened in part (introduction))
75. Czech bank records, PKDD'99; no licence stated, data not copied here. <https://github.com/jlacko/berka-dataset> (downloaded, format description read)
76. ACM CCS 2027 cycle 2: abstract 12 April, paper 19 April 2027. <https://www.sigsac.org/ccs/CCS2027/cfp.html> (opened (dates only))

# Appendix E. All 55 thief strategies

Hours lost in a two-day theft, average of 30 made-up banks. Number 36 is negative for the plain limit because the thief's own money gets stuck in the queue.

| # | Start | Uses | Size | Pace | Plain limit | 50% | 90% |
|-----|--------------|----------------|------------------------|----------------|------------|---------|---------|
| 0 | Sat 1 AM | own accounts | ordinary | flood | 27.3 | 8.0 | 2.8 |
| 1 | Mon 10 AM | own accounts | ordinary | flood | 52.1 | 13.6 | 5.5 |
| 2 | Sat 1 AM | any customer | ordinary | flood | 27.3 | 9.7 | 2.5 |
| 3 | Mon 10 AM | any customer | ordinary | flood | 52.1 | 17.7 | 4.8 |
| 4 | Sat 1 AM | own accounts | tiny | flood | 27.3 | 8.0 | 2.8 |
| 5 | Mon 10 AM | own accounts | tiny | flood | 52.2 | 13.6 | 5.5 |
| 6 | Sat 1 AM | any customer | tiny | flood | 27.3 | 9.7 | 2.5 |
| 7 | Mon 10 AM | any customer | tiny | flood | 52.2 | 17.7 | 4.8 |
| 8 | Sat 1 AM | own accounts | just under limit | flood | 27.3 | 8.0 | 2.8 |
| 9 | Mon 10 AM | own accounts | just under limit | flood | 52.2 | 13.5 | 5.5 |
| 10 | Sat 1 AM | any customer | just under limit | flood | 27.3 | 9.6 | 2.5 |
| 11 | Mon 10 AM | any customer | just under limit | flood | 52.2 | 17.7 | 4.7 |
| 12 | Sat 1 AM | own accounts | ordinary | normal pace | 13.8 | 6.6 | 2.7 |
| 13 | Mon 10 AM | own accounts | ordinary | normal pace | 30.0 | 11.9 | 5.3 |
| 14 | Sat 1 AM | any customer | ordinary | normal pace | 13.8 | 7.4 | 2.4 |
| 15 | Mon 10 AM | any customer | ordinary | normal pace | 29.9 | 14.3 | 4.7 |
| 16 | Sat 1 AM | own accounts | tiny | normal pace | 14.1 | 6.6 | 2.7 |
| 17 | Mon 10 AM | own accounts | tiny | normal pace | 30.5 | 11.9 | 5.3 |
| 18 | Sat 1 AM | any customer | tiny | normal pace | 14.1 | 7.5 | 2.4 |
| 19 | Mon 10 AM | any customer | tiny | normal pace | 30.5 | 14.4 | 4.7 |
| 20 | Sat 1 AM | own accounts | just under limit | normal pace | 14.1 | 6.6 | 2.7 |
| 21 | Mon 10 AM | own accounts | just under limit | normal pace | 30.5 | 11.9 | 5.3 |
| 22 | Sat 1 AM | any customer | just under limit | normal pace | 14.1 | 7.5 | 2.4 |
| 23 | Mon 10 AM | any customer | just under limit | normal pace | 30.5 | 14.4 | 4.6 |
| 24 | Sat 1 AM | own accounts | ordinary | quarter pace | 5.0 | 4.4 | 2.3 |
| 25 | Mon 10 AM | own accounts | ordinary | quarter pace | 12.2 | 8.7 | 4.8 |
| 26 | Sat 1 AM | any customer | ordinary | quarter pace | 5.0 | 4.4 | 2.1 |
| 27 | Mon 10 AM | any customer | ordinary | quarter pace | 12.3 | 8.7 | 4.2 |
| 28 | Sat 1 AM | own accounts | tiny | quarter pace | 5.2 | 4.5 | 2.3 |
| 29 | Mon 10 AM | own accounts | tiny | quarter pace | 12.6 | 8.8 | 4.8 |
| 30 | Sat 1 AM | any customer | tiny | quarter pace | 5.2 | 4.5 | 2.1 |
| 31 | Mon 10 AM | any customer | tiny | quarter pace | 12.6 | 8.8 | 4.2 |
| 32 | Sat 1 AM | own accounts | just under limit | quarter pace | 5.2 | 4.5 | 2.3 |
| 33 | Mon 10 AM | own accounts | just under limit | quarter pace | 12.6 | 8.8 | 4.8 |
| 34 | Sat 1 AM | any customer | just under limit | quarter pace | 5.2 | 4.5 | 2.1 |
| 35 | Mon 10 AM | any customer | just under limit | quarter pace | 12.6 | 8.8 | 4.1 |
| 36 | Sat 1 AM | own accounts | own money moved in circles as well | flood | -68.7 | 8.0 | 2.8 |
| 37 | Sat 1 AM | both | ordinary | flood | 27.3 | 14.2 | 3.6 |
| 38 | Mon 10 AM | both | ordinary | flood | 52.0 | 28.4 | 7.7 |
| 39 | Sat 1 AM | both | tiny | flood | 27.3 | 14.2 | 3.7 |
| 40 | Mon 10 AM | both | tiny | flood | 52.2 | 28.4 | 7.7 |
| 41 | Sat 1 AM | both | just under limit | flood | 27.3 | 14.1 | 3.6 |
| 42 | Mon 10 AM | both | just under limit | flood | 52.2 | 28.4 | 7.6 |
| 43 | Sat 1 AM | both | ordinary | normal pace | 13.9 | 9.6 | 3.3 |
| 44 | Mon 10 AM | both | ordinary | normal pace | 29.9 | 20.8 | 7.2 |
| 45 | Sat 1 AM | both | tiny | normal pace | 14.1 | 9.6 | 3.4 |
| 46 | Mon 10 AM | both | tiny | normal pace | 30.5 | 21.0 | 7.2 |
| 47 | Sat 1 AM | both | just under limit | normal pace | 14.1 | 9.6 | 3.3 |
| 48 | Mon 10 AM | both | just under limit | normal pace | 30.5 | 20.9 | 7.1 |
| 49 | Sat 1 AM | both | ordinary | quarter pace | 5.0 | 4.8 | 2.6 |
| 50 | Mon 10 AM | both | ordinary | quarter pace | 12.3 | 11.5 | 6.0 |
| 51 | Sat 1 AM | both | tiny | quarter pace | 5.2 | 4.9 | 2.7 |
| 52 | Mon 10 AM | both | tiny | quarter pace | 12.6 | 11.7 | 6.0 |
| 53 | Sat 1 AM | both | just under limit | quarter pace | 5.2 | 4.9 | 2.6 |
| 54 | Mon 10 AM | both | just under limit | quarter pace | 12.6 | 11.7 | 6.0 |
