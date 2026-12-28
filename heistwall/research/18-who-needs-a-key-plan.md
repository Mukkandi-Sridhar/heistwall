# Plan: who needs a key? (written before the run, 28 December 2026)
The vouched share needs money the network saw arrive **and** a customer key. If keys had to reach nearly everyone, the gate would not be practical. Money is rarely spread evenly, so perhaps few customers matter.

**Data.** The Czech bank records, as in `bench/real_czech.py`. The first years (to the end of 1996) choose the customers, 1997 and 1998 are the test. No key exists in the data; we assume who would have one.

**Who gets a key**, for 10, 20, 30, 50, 75 and 100 percent of the accounts that send money to other banks in the test years:
- *chance*: at random, mean of 20 draws
- *invited*: accounts ranked by the money they could have had vouched for in the first years. A bank or network could really do this. New accounts come last

**Tests**
- K1. Inviting 30 percent of accounts gives at least 75 percent of the share that keys for everyone would give.
- K2. Inviting beats chance by at least 1.5 times at 30 percent.
- K3. Shares rise with every step (a check of the code).

We report the result either way. It cannot raise the ceiling of about 30 percent at this bank.
