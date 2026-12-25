"""The example from the paper. Run: python examples/quickstart.py"""
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from heistwall import Allowance, Gate, KeyChange, Order, WEEK_HOURS, sign

DAY = 86_400_000
RUPEE = 100                                                  # money is counted in whole paise
new_key = Ed25519PrivateKey.generate
public = lambda k: k.public_key().public_bytes_raw()

asha, thief, approver = new_key(), new_key(), new_key()
hourly = [1_000 * RUPEE] * WEEK_HOURS                        # what this bank may send unvouched each hour, per lane
gate = Gate({"bank": Allowance((50_000 * RUPEE, 50_000 * RUPEE), (hourly, hourly))}, {"bank": 40_000 * RUPEE}, public(approver))

for name, k in (("asha", asha), ("thief", thief)):           # keys are registered outside the bank
    gate.register_key(KeyChange("bank", name, public(k), 0))
gate.tick(8 * DAY)                                           # new keys count after a week


def pay(who, key, rupees, number):
    o = Order("bank", who, "other", "someone", rupees * RUPEE, number, gate.now + DAY)
    d = gate.submit(o, sign(key, o.message()))
    print(f"{who:6} sends Rs {rupees:>10,}: {d.status.value:15} vouched Rs {d.vouched // RUPEE:,}, from the allowance Rs {d.unvouched // RUPEE:,}")


gate.arrive("bank", "asha", 30_000 * RUPEE, "salary-dec")    # the network saw her salary arrive
pay("asha", asha, 12_000, "rent")
pay("asha", asha, 20_000, "fees")                            # 18,000 is still vouched for, 2,000 came as cash nobody saw
pay("thief", thief, 10_000_000, "all-at-once")               # an invented balance: nothing was ever seen arriving
for i in range(4):
    pay("thief", thief, 20_000, f"small-{i}")                # small pieces drain the allowance, then wait
