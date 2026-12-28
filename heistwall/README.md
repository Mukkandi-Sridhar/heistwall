# HeistWall

**Limiting how much a hacked bank can lose.** A payment gate that limits what a thief can steal from inside a bank. It limits the theft; it does not stop it.

When thieves control a bank's own systems, the payment network receives orders that look perfect, for money that may not exist. HeistWall sits at the network and asks two things the bank cannot answer for itself:

1. **Did the customer order this?** Signed with a key registered outside the bank.
2. **Did we see this money arrive?** From another bank, through the network.

If both are true the payment leaves at once. Everything else shares one small allowance for that bank.

> Money that someone other than the sending bank can vouch for moves freely. Money nobody can vouch for shares one small allowance.

**This is research code.** Nobody outside the project has reviewed it, the theft results come from invented traffic (only the share of vouched money was also measured on real, old bank records), and it must not guard real money.

## Try it

    pip install .
    python examples/quickstart.py

    asha   sends Rs     12,000: released        vouched Rs 12,000, from the allowance Rs 0
    asha   sends Rs     20,000: released        vouched Rs 18,000, from the allowance Rs 2,000
    thief  sends Rs 10,000,000: needs_approval  vouched Rs 0, from the allowance Rs 0
    thief  sends Rs     20,000: released        vouched Rs 0, from the allowance Rs 20,000
    ...

## What we found
Loss in a two-day theft, in hours of the bank's normal payment flow, against the strongest of 55 thief strategies.

| Money someone outside can vouch for | Best limit without evidence | HeistWall | Gain |
|---|---|---|---|
| 0% | 49.3 | 54.2 | none, slightly worse |
| 50% | 52.2 | 28.4 | 1.8 times |
| 90% | 52.2 | 7.7 | 6.8 times |

**With a limit per receiver as well.** A hacked bank can invent senders, but not accounts at other banks. Same theft, 50 percent vouched, by how many receiving accounts the thief has:

| Receiving accounts | Plain limit | Plain limit + receiver rule | HeistWall | HeistWall + receiver rule |
|---|---|---|---|---|
| 127, as in one real case | 52.3 | 6.3 | 28.4 | **4.4** |
| 1,000 | 52.3 | 40.4 | 28.4 | **26.9** |
| no limit | 52.3 | 52.8 | 28.4 | **28.0** |

- The loss limit is proved, checked by machine, and held in every simulated run.
- Vouched payments were never delayed during a theft.
- **On real records the news is not good so far.** In the only real records we could test, a Czech bank from 1993 to 1998, at most 30.6 percent of the money sent to other banks could have been vouched for. That is below the roughly 37 percent where the gate starts to be worth it. See `bench/real_czech.py`. Not everyone would need a key: inviting the best 30 percent of accounts gave 74 percent of the benefit there (`bench/real_keys.py`).

## What it does not do
- **It does not remove trust. It moves it** to whoever registers customer keys. Guard that place.
- Customers must see the receiver and sign on something the bank does not control. If they sign in the bank's own app, a hacked bank can swap the receiver and the limit does not help.
- It guards one payment system. Money that leaves by card, cash or another system is outside the limit.
- It slows a theft and buys time. Someone still has to notice.
- Below about 37 percent vouched it is hardly worth it. No modern bank has been measured.
- Against a simple thief with a few accounts, a limit per account does better. Use both.
- Customers with no evidence wait during an attack. With the tightest receiver limits, 1.6 percent of their payments are also late in quiet weeks.
- The receiver rule is worth as much as receiving accounts are scarce. Two hostile banks defeat it, and so does a thief who can cash out through approved billers.
- Several tests we fixed in advance failed: two of the first eight, and six of the 16 for the receiver rule. All are in the paper or in `research/16-receivers-results.md`.

## Where things are
| Path | What |
|---|---|
| `src/heistwall/` | the library: `gate.py` the rules, `allowance.py` the shared limit, `receivers.py` the limit per receiver, `orders.py` what people sign, `journal.py` survives a restart |
| `tests/` | rules, repairs, 2,000 random histories against a second plain version, 50 deliberate breaks |
| `proof/` | Z3 proofs of both limits and a search through every order of events |
| `bench/` | simulator, rivals, thieves, figures. Start with `bench/README.md` |
| `results/` | raw output behind every number. `results/superseded/` holds a first run that was wrong, kept on purpose |
| `paper/` | the paper |
| `research/` | notes from each step, including dropped ideas and mistakes |

## Measure your own bank
The open question is what share of a real bank's money could be vouched for. This tool answers it from a CSV file, on your computer, and prints totals only:

    python -m heistwall.measure payments.csv

The columns are described at the top of [`measure.py`](src/heistwall/measure.py). If you can share the resulting percentage, please open an issue. Never send customer data.

## Check it yourself

    pip install -e ".[dev]"
    make test proof check     # two minutes
    make bench figures        # about 90 minutes, needs gcc

## Using the library
Give `arrive` only money the sender can no longer take back, or pass `final_at`. Only the network may call it. Never let the guarded bank call `register_key`. Wrap the gate in `Journal` if it must survive a restart.
Set the allowance from the bank's own unvouched outflow in weeks that people have checked. Pass `receiver_limit={bank: (size, refill per hour)}` to limit each receiver, and give known billers more with `set_receiver`, which needs the outside approver. Call `tick` at least once a minute. Change the refill with `set_refill` on the gate or journal, never on the allowance itself. Run only one gate per journal file.

## Licence and citation
Apache 2.0, see [LICENSE](LICENSE). To cite, see [CITATION.cff](CITATION.cff). Report weaknesses as described in [SECURITY.md](SECURITY.md). AI tools did much of the work; the paper says how.
