# Run 12: second review of the finished code (25 December 2026)
Done by an AI assistant at the author's request, after the paper was drafted. Each fault was first shown on the unchanged library, then fixed. Tests are at the end of tests/test_repairs.py.

| # | Attack or accident | What happened before | Rule now |
|---|---|---|---|
| C1 | Resend a signed order with its number as 7 instead of "7" | Same signed bytes, counted as a new order: the customer's vouched money paid twice | Names, numbers and references must be text |
| C2 | Send old vouched money to an account in its seven-day key wait | It came out new, so it never went out of date | Moved money keeps its age while it waits |
| C3 | Open approval requests from many fake signed accounts | 6,000 open requests from 2,000 accounts | A limit for all signed accounts of a bank together (default 1,000) |
| C4 | Submit one malformed order | It was written to the journal, then stopped every restart | Refused before it is written; a refused call replays as refused |
| C5 | Change the refill | Not in the journal, so a restarted gate reached another state | `Gate.set_refill`, in the journal; free growth needs the approver's signature |
| C6 | One failed disk write, then carry on | The chain of the journal broke and a restart was refused | After a failed write the gate stops until it is started again |

**None breaks the bound in the proof.** C1 breaks its assumption that a signature is used once.

**Why our tests missed them.** The plain second version had the same misunderstanding as the library in C2. C1 and C4 need badly formed orders, and our random histories only made good ones. C3 repeats the mistake we had already described for taking turns.

**Do the published results change?** No. With the fixes, library and simulator agree on all 1,014,041 releases, and 660 stored runs repeat digit for digit. The simulator never combines ageing money with key waits, so C2 could not affect it.

**The price of C3.** A thief can fill the bank's 1,000 places. Honest large signed payments without evidence are then refused and must be sent again. Without the limit the approver is buried instead. We do not know a rule that avoids both.

**A stale file.** `results/crosscheck.txt` held an older run (858,091 releases, six seeds). It was run again: 1,014,041 releases, seven seeds, as the paper says.

**Missed prior work.** arXiv:2611.25231 (Cui, Zhu, Tang, 18 November 2026) requires customer consent and balance evidence for Bitcoin withdrawals and caps the total. It is now cited as the closest work. There, missing evidence refuses a payment and evidence does not lift the cap.
