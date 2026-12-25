# Run 2: problem map

## The pattern across six real bank thefts
In each case the payment system received something it accepted. We asked one question: what was false about it?

| Case | How it was done | What was false | Who noticed | Delay |
|---|---|---|---|---|
| Cosmos, India 2018 | A fake switch approved ATM withdrawals; the core ledger was never asked | "the bank's ledger approved this" | card networks, via the regulator | after 14,849 withdrawals in about two hours |
| BDCC, Karnataka 2025 | Account numbers and IFSC codes changed in the file between two banks; names left alone | "this is where the customer sent it" | customers whose money never arrived | about 3 days |
| Himachal State Co-op 2025 | Customer app, then bank systems; NEFT and RTGS to 20 accounts over a holiday | not public | an outside record: the RBI report | 2 to 3 days |
| C&M, Brazil 2025 | Insider login; keys and certificates of client banks used at a shared provider | "this bank ordered this" | a client institution | hours |
| Bhavnagar DCCB 2026 | Invented balances in four accounts, then 1,170 NEFT transfers to 127 mule accounts | "there is money behind this" | staff on Monday morning | a weekend |
| Arkea, France 2026 (alleged) | Payee details replaced on genuine transfers, through a provider platform | "this is where the payment was meant to go" | not public | peak over 3 days |

**Reading:** where the method is known, format and credentials were acceptable but a statement about the payment's *origin* was false:
nobody ordered it, the destination was changed, or no money stood behind it. The receiving side had no way to check. In the cases where
we know who noticed, it was someone holding an **independent record**.
Limits: six cases chosen because they were reported, two with incomplete public detail, one alleged. This is a pattern, not a statistic.
None of the Indian cases is reported as using AI. AI matters because it makes this cheaper and faster, not because it is a new kind of theft.

## Ranked problems
| Rank | Problem | Who is hurt | Why today's tools fail |
|---|---|---|---|
| 1 | **False origin.** Valid-looking payments nobody ordered or funded | Small banks, then every bank that receives the money | Signatures prove who holds the key, not that the payment is real. Fraud scoring looks for odd behaviour and runs inside the bank that is already compromised. Reconciliation is daily |
| 2 | **Blunt or slow stopping.** | About 300 banks in the C-Edge case, though the fault was one supplier's | Choices are "cut everything" or "wait for a person" |
| 3 | **One provider holds many banks' keys** | All its client banks at once | Audits and contracts; Brazil answered with a R$15,000 cap and separate key custody |
| 4 | AI agents going past their authority | Any system an agent can reach | Permissions say what an agent can do, not what it was asked to do |
| 5 | Record-by-record theft through partner APIs (Korea) | Customers | Known flaw with known fixes; missed on outside-facing side systems |
| 6 | Fixes too slow or not announced | Everyone | The CAS flaw had no CVE, so scanners missed it. Mandiant puts mean time-to-exploit at minus 7 days |
| 7 | People tricked into paying | Largest reported sum: Rs 22,931 crore in 2025 | The victim approves the payment. RBI is consulting on a one-hour delay |
| 8 | Not enough responders | Smaller victims first | Human supply |

Scams (7) cause the most reported loss. We rank them lower only because they are a problem of persuasion, are already the focus of
RBI's work, and cannot be tested honestly in a simulator overnight.

## The gap RBI's proposal leaves
RBI's April 2026 paper is about customers deceived into paying, and says a typical fraud may not involve technical compromise. Its
one-hour delay lets the *payer* cancel. In Bhavnagar no payer knew: the balances were invented. A delay only helps if, during it,
something independent checks the payment. The delays to discovery above were days, not an hour.

## How firm is the ranking
Scores are our judgement on five criteria. Problem 1 comes first under 91 percent of 100,000 random weightings, and stays in the top
three under all of them. If every score is also moved by up to one point at random, it is first 52 percent of the time, with problem 2
next at 23 percent. So: a clear leader, not a certainty. (results/problem_ranking.json)

## What a solution must do (requirements for run 4)
1. Let the **receiving side or the rail** test a claim about origin without trusting the sending bank's possibly compromised systems.
2. Cover all three known falsehoods: not ordered, destination changed, not funded.
3. Work at payment speed and survive when the provider holding the keys is the attacker.
4. When a check fails, stop the smallest possible part and be reversible.
5. Be cheap enough for a district co-operative bank whose staff do not control its core software.
6. Say plainly what it cannot stop: a tricked customer, or an attacker controlling every independent record at once.
