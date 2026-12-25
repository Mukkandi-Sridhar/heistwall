"""One receiver may get only so much money that nobody vouches for."""
import json

import pytest
from helpers import APPROVER, World, flat, key, make, pub
from heistwall import HOUR_MS, Allowance, Gate, Journal, Order, Status, receiver_message, sign

ASHA = ("A", "asha")
K = key(1)


def world(size=10, refill=0, **kw):
    return World(receiver_limit={"A": (size, refill)}, banks=("A",), **kw)


def bigger(g, payee, size, refill=0, bank="OUT", who=APPROVER, count=None):
    m = receiver_message("A", bank, payee, size, refill, g.receiver_count[("A", bank, payee)] if count is None else count)
    return "A", bank, payee, size, refill, sign(who, m)


def test_a_thousand_senders_cannot_fill_one_receiver():
    w = world(size=10)
    got = [w.pay(("A", f"fake{i}"), ("OUT", "mule"), 1) for i in range(1000)]
    assert sum(d.unvouched for d in got if d.status is Status.RELEASED) == 10
    assert w.g.allowances["A"].drawn == 10                     # and the rest did not use up the shared allowance
    assert w.pay(("A", "ravi"), ("OUT", "landlord"), 10).status is Status.RELEASED


def test_vouched_money_never_meets_the_limit():
    w = world(size=10)
    w.enrol(*ASHA, K)
    w.fund(*ASHA, 5000)
    assert w.pay(ASHA, ("OUT", "shop"), 5000, K).status is Status.RELEASED
    assert w.pay(("A", "ravi"), ("OUT", "shop"), 10).status is Status.RELEASED      # nor does it use the limit up for others


def test_the_limit_refills_and_the_oldest_goes_first():
    w = world(size=10, refill=5)
    w.pay(("A", "x"), ("OUT", "m"), 10)
    first, second = w.pay(("A", "x"), ("OUT", "m"), 8), w.pay(("A", "y"), ("OUT", "m"), 1)
    w.g.tick(HOUR_MS)
    assert (first.status, second.status) == (Status.WAITING, Status.WAITING)        # 5 is not 8, and the small one may not push in
    w.g.tick(HOUR_MS * 2)
    assert (first.status, second.status) == (Status.RELEASED, Status.RELEASED)
    assert w.g.waiting("A") == 0


def test_more_than_the_limit_needs_approval():
    w = world(size=10)
    d = w.pay(("A", "x"), ("OUT", "m"), 11)
    assert d.status is Status.NEEDS_APPROVAL
    assert w.g.approve(d.order.digest(), sign(APPROVER, d.order.approval_message()))


def test_only_the_outside_approver_can_raise_it():
    w = world(size=10)
    with pytest.raises(ValueError):
        w.g.set_receiver(*bigger(w.g, "m", 100, who=K))
    a = bigger(w.g, "biller", 100)
    w.g.set_receiver(*a)
    assert w.pay(("A", "x"), ("OUT", "biller"), 60).status is Status.RELEASED
    with pytest.raises(ValueError):
        w.g.set_receiver(*a)                                   # an old approval cannot be used twice


def test_a_new_limit_is_not_a_fresh_full_one():
    w = world(size=10)
    w.pay(("A", "x"), ("OUT", "m"), 10)
    for _ in range(3):
        w.g.set_receiver(*bigger(w.g, "m", 10))
    assert w.pay(("A", "x"), ("OUT", "m"), 1).status is Status.WAITING


def test_what_a_payment_did_not_need_goes_back():
    w = world(size=10, cap=(10, 10), large=10)
    w.enrol(*ASHA, K)
    w.pay(ASHA, ("OUT", "other"), 10, K)                        # empties the signed lane
    d = w.pay(ASHA, ("OUT", "m"), 9, K)                         # holds 9 of m's 10 and waits in the lane
    assert d.status is Status.WAITING
    assert w.pay(("A", "x"), ("OUT", "m"), 9).status is Status.WAITING
    w.fund(*ASHA, 9)                                            # now it is vouched for, so it uses none of m's limit
    assert (d.status, d.vouched) == (Status.RELEASED, 9)
    w.g.tick(1)
    assert w.g.allowances["A"].drawn == 19


def test_the_gate_forgets_receivers_that_are_full_again():
    w = world(size=10, refill=10, cap=(10**6, 10**6), large=10)
    for i in range(500):
        w.pay(("A", "x"), ("OUT", f"m{i}"), 5)
    assert len(w.g._receivers) == 500
    w.g.tick(HOUR_MS)
    assert len(w.g._receivers) == 0 and not w.g._look


def test_restart_gives_the_same_state(tmp_path):
    p = str(tmp_path / "j")
    build = lambda: make(banks=("A",), receiver_limit={"A": (10, 3)})
    j = Journal(p, build, new=True)
    j.set_receiver(*bigger(j.gate, "shop", 50, 7))
    for i, (to, x) in enumerate([("shop", 40), ("m", 8), ("m", 8), ("shop", 20), ("m", 1)]):
        j.submit(Order("A", "x", "OUT", to, x, f"n{i}", HOUR_MS * 9), None, HOUR_MS * i // 2)
    j.tick(HOUR_MS * 4)
    again = Journal(p, build)
    assert again.gate.log_head == j.gate.log_head
    assert {k: (r.left, r.dust) for k, r in again.gate._receivers.items()} == {k: (r.left, r.dust) for k, r in j.gate._receivers.items()}


def test_bad_limits_are_refused():
    for bad in ((-1, 0), (1, -1), (1.5, 0), (True, 0)):
        with pytest.raises(ValueError):
            world(*bad)
    with pytest.raises(ValueError):
        Gate({"A": Allowance((5, 5), (flat(0), flat(0)))}, {"A": 5}, receiver_limit={"B": (1, 1)})


def test_a_payment_that_expires_gives_its_place_back():
    w = world(size=10, cap=(10, 10), large=10)
    w.pay(("A", "x"), ("OUT", "o"), 10)
    d = w.pay(("A", "x"), ("OUT", "m"), 10, until=5)            # holds all of m's limit, waits in the lane
    late = w.pay(("A", "x"), ("OUT", "m"), 10, until=5)         # waits at the receiver
    w.g.tick(10)
    assert (d.status, late.status) == (Status.EXPIRED, Status.EXPIRED)
    assert w.g._receivers.get(("A", "OUT", "m")) is None
