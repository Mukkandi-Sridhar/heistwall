import dataclasses
import threading

import pytest
from helpers import APPROVER, World, flat, key, pub
from heistwall import HOUR_MS, WEEK_HOURS, Allowance, Gate, KeyChange, Order, Status, sign

A, B, OUT = ("A", "asha"), ("B", "bala"), ("B", "out")
K = key(1)


def funded(amount=500, **kw):
    w = World(**kw)
    w.enrol(*A, K)
    w.fund(*A, amount)
    return w


def test_signed_and_funded_leaves_at_once_without_touching_the_allowance():
    w = funded()
    d = w.pay(A, B, 400, K)
    assert (d.status, d.vouched, d.unvouched) == (Status.RELEASED, 400, 0)
    assert w.g.allowances["A"].drawn == 0 and w.g.vouched[A] == 100 and w.g.vouched[B] == 400


def test_invented_balance_is_held_to_the_allowance():
    """The Bhavnagar pattern: the thief has a key and a made-up balance, and sends 1,170 payments."""
    w = World(cap=(100, 100), large=50)
    w.enrol(*A, K)
    ds = [w.pay(A, OUT, 10, K) for _ in range(1170)]
    out = sum(d.order.amount for d in ds if d.status is Status.RELEASED)
    assert out == 100 and w.g.waiting("A") == 1160


def test_changed_destination_breaks_the_signature():
    """The Karnataka pattern: the bank swaps the account number after the customer signed."""
    w = funded(cap=(50, 50), large=50)
    o = w.order(A, B, 400)
    d = w.g.submit(dataclasses.replace(o, payee="thief"), sign(K, o.message()))
    assert not d.signed and d.status is Status.NEEDS_APPROVAL and w.g.vouched[A] == 500


@pytest.mark.parametrize("field,value", [("payer_bank", "B"), ("payer", "x"), ("payee_bank", "A"), ("payee", "x"),
                                         ("amount", 41), ("number", "z"), ("valid_until", 7)])
def test_every_field_is_covered_by_the_signature(field, value):
    o = Order("A", "asha", "B", "bala", 40, "1", 99)
    assert dataclasses.replace(o, **{field: value}).message() != o.message()


def test_fields_cannot_slide_into_each_other():
    a, b = Order("A", "ab", "B", "c", 1, "1", 9), Order("A", "a", "bB", "c", 1, "1", 9)
    assert a.message() != b.message()                      # glued together, both would read AabBc119
    assert Order("A", "a", "B", "b", 1, "11", 9).message() != Order("A", "a", "B", "b", 11, "1", 9).message()


def test_thief_cannot_spend_a_customers_vouched_money():
    w = funded(cap=(30, 30), large=30)
    assert w.pay(A, OUT, 30, key(7)).unvouched == 30
    assert w.pay(A, OUT, 30).status is Status.WAITING
    assert w.g.vouched[A] == 500


def test_same_order_number_twice_is_rejected():
    w = funded()
    o = w.order(A, B, 100)
    s = sign(K, o.message())
    assert w.g.submit(o, s).status is Status.RELEASED
    assert w.g.submit(o, s).status is Status.REJECTED
    assert w.g.vouched[A] == 400


def test_expired_order_cannot_come_back_after_it_is_forgotten():
    w = funded()
    o = w.order(A, B, 100, until=10)
    s = sign(K, o.message())
    w.g.submit(o, s)
    w.g.tick(20)
    assert not w.g.decisions and w.g.submit(o, s).status is Status.EXPIRED


def test_new_key_without_old_key_starts_from_nothing():
    w = funded()
    thief = key(6)
    assert w.enrol(*A, thief) is False
    assert w.g.vouched[A] == 0
    assert w.pay(A, OUT, 90, thief).unvouched == 90


def test_first_key_also_starts_from_nothing():
    w = World()
    w.fund(*A, 500)
    w.enrol(*A, K)
    assert w.g.vouched[A] == 0


def test_new_key_agreed_by_old_key_keeps_the_money():
    w = funded()
    assert w.enrol(*A, key(2), old=K) is True and w.g.vouched[A] == 500


def test_orders_waiting_on_a_stolen_key_die_when_the_key_is_replaced():
    w = World(cap=(10, 10), large=10)
    thief = key(6)
    w.enrol(*A, thief)
    w.pay(A, OUT, 10, thief)                 # empties the lane
    small, big = w.pay(A, OUT, 5, thief), w.pay(A, OUT, 300, thief)
    w.enrol(*A, K)
    w.fund(*A, 400)
    w.g.tick(1)
    assert small.status is big.status is Status.EXPIRED and w.g.vouched[A] == 400


def test_old_key_change_cannot_be_replayed():
    w = World()
    w.enrol(*A, K)
    with pytest.raises(ValueError):
        w.g.register_key(KeyChange("A", "asha", pub(K), 0))


def test_inside_transfer_moves_but_never_creates():
    w = funded(100)
    m = ("A", "mina")
    w.pay(A, m, 60, K)
    w.pay(A, m, 1000)          # unsigned: moves nothing
    w.pay(A, m, 1000, K)       # signed but only 40 left
    assert w.g.vouched[A] == 0 and w.g.vouched[m] == 100


def test_waiting_payment_leaves_when_real_money_arrives():
    w = World(cap=(10, 10), large=10)
    w.enrol(*A, K)
    big = w.pay(A, B, 80, K)
    assert big.status is Status.NEEDS_APPROVAL
    w.fund(*A, 80)
    assert big.status is Status.RELEASED and big.unvouched == 0


def test_long_chain_does_not_overflow():
    w = World(cap=(1, 1), large=1, open_signed=3000)      # 1,500 requests per bank are meant to wait here
    names = [("A" if i % 2 else "B", f"a{i}") for i in range(3000)]
    for n in names:
        w.enrol(*n, K)
    ds = [w.pay(names[i], names[i + 1], 5, K) for i in range(2999)]
    w.fund(*names[0], 5)
    assert all(d.status is Status.RELEASED for d in ds) and w.g.vouched[names[-1]] == 5


def test_large_payment_needs_the_outside_approver():
    w = World(cap=(50, 50), large=50)
    d = w.pay(A, B, 51)
    dig = d.order.digest()
    assert not w.g.approve(dig, sign(K, d.order.approval_message()))
    assert not w.g.approve(dig, sign(APPROVER, d.order.message()))   # an ordinary signature is not an approval
    assert w.g.approve(dig, sign(APPROVER, d.order.approval_message()))
    assert d.status is Status.RELEASED and w.g.allowances["A"].drawn == 0
    assert not w.g.approve(dig, sign(APPROVER, d.order.approval_message()))


def test_refused_payment_stays_dead_even_when_money_arrives():
    w = World(cap=(50, 50), large=50)
    w.enrol(*A, K)
    d = w.pay(A, B, 80, K)
    dig = d.order.digest()
    assert not w.g.refuse(dig, sign(APPROVER, d.order.approval_message()))
    assert w.g.refuse(dig, sign(APPROVER, d.order.refusal_message()))
    w.fund(*A, 80)
    assert d.status is Status.REJECTED and w.g.vouched[A] == 80
    assert not w.g.approve(dig, sign(APPROVER, d.order.approval_message()))


def test_unsigned_flood_does_not_touch_the_signed_lane():
    w = World(cap=(40, 40), large=40)
    w.enrol(*A, K)
    for _ in range(100):
        w.pay(("A", "thief"), OUT, 10)
    assert w.pay(A, B, 40, K).status is Status.RELEASED


def test_refill_lets_waiting_payments_out_and_full_lane_spills_over():
    w = World(cap=(10, 10), refill=(10, 10), large=10)
    ds = [w.pay(A, B, 10) for _ in range(4)]
    assert [d.status for d in ds].count(Status.RELEASED) == 1
    w.g.tick(HOUR_MS)       # 10 of its own; the 10 spilled from the full signed lane do not fit on top
    w.g.tick(HOUR_MS + HOUR_MS // 2)
    assert [d.status for d in ds].count(Status.RELEASED) == 3


def test_allowance_never_passes_its_capacity():
    a = Allowance((10, 20), (flat(1000), flat(1000)))
    a.advance(100 * HOUR_MS)
    assert a.left == [10, 20]


def test_refill_loses_nothing_to_rounding():
    a, b = (Allowance((10**6, 10**6), (flat(7), flat(3))) for _ in range(2))
    a.draw(0, 10**6), a.draw(1, 10**6), b.draw(0, 10**6), b.draw(1, 10**6)
    a.advance(50 * HOUR_MS)
    for t in range(0, 50 * HOUR_MS + 1, 104729):
        b.advance(t)
    b.advance(50 * HOUR_MS)
    assert a.left == b.left == [350, 150]


def test_refill_growth_is_capped_and_zero_hours_stay_zero():
    a = Allowance((10, 10), (flat(1000), flat(0)))
    want = (flat(9999), flat(9999))
    a.set_refill(want)
    assert a.refill[0][0] == 1000                      # too soon
    a.advance(WEEK_HOURS * HOUR_MS)
    a.set_refill(want)
    assert a.refill[0][0] == 1050 and a.refill[1][0] == 0
    a.set_refill(want)
    assert a.refill[0][0] == 1050                      # once a week
    a.set_refill(want, approved=True)
    assert a.refill[1][0] == 9999


def test_time_cannot_run_backwards():
    w = World()
    w.g.tick(5)
    with pytest.raises(ValueError):
        w.g.tick(4)


def test_bad_amounts_and_bad_setup_are_refused():
    for bad in (0, -5, 1.5, True):
        with pytest.raises(ValueError):
            Order("A", "a", "B", "b", bad, "1", 1)
    with pytest.raises(ValueError):
        Gate({"A": Allowance((10, 5), (flat(0), flat(0)))}, {"A": 6})


def test_log_shows_any_change():
    w = funded()
    w.pay(A, B, 10, K)
    head = w.g.log_head
    assert w.g.log_is_intact(head)
    t, k, x = w.g.log[1]
    w.g.log[1] = (t, k, x + " ")
    assert not w.g.log_is_intact(head)


def test_many_threads_never_overspend():
    w = funded(1000, cap=(200, 200), large=200)
    orders = [Order("A", "asha", "B", "out", 10, f"t{i}", 1000) for i in range(400)]
    sigs = [sign(K, o.message()) for o in orders]
    res = [None] * 400

    def go(part):
        for i in range(part, 400, 8):
            res[i] = w.g.submit(orders[i], sigs[i])
    ts = [threading.Thread(target=go, args=(p,)) for p in range(8)]
    [t.start() for t in ts], [t.join() for t in ts]
    assert sum(d.order.amount for d in res if d.status is Status.RELEASED) == 1200
