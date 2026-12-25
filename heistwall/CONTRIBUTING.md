# Contributing

The most useful things you can bring:
1. **Real numbers.** What share of a bank's payments, by value, could be vouched for? Run `python -m heistwall.measure` and send the percentages. Never send customer data.
2. **A thief that beats it.** Add a strategy in `bench/sim/sim.c` and show the loss. Attackers here are abstract: who a payment names, how big, when. No code against real systems.
3. **A stronger rival.** If a limit without evidence does better, we want to know.
4. **Evidence about receivers.** The paper's floor assumes the gate cannot judge who is being paid. Can it?

## Rules
- Change a rule and you change it in four places: the library, the plain version in `tests/test_against_model.py`, the simulator and the proof. `bench/sim/crosscheck.py` compares the first and third.
- Every fix gets a test, and a line in `tests/break_it.py` that proves the test notices.
- Tune on tuning seeds, test on seeds nobody has used. Report what failed.
- Numbers in the paper come from `results/`. Run `make check`.
