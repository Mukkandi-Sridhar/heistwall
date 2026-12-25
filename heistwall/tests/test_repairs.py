"""One test per break found in research/09-breaks.md and research/12-second-review.md."""
import os
import pytest
from helpers import *
from heistwall import DamagedJournal, Journal, refill_message

T, H, far = key(1), key(2), ("B", "sink")
HOUR, DAY = 3_600_000, 24 * 3_600_000


def journal(path, **kw):
    return Journal(path, make, **kw)


def spend_all(j, name):
    o = Order("A", "x", *far, 100, name, j.now + 1000)
    return j.submit(o, None).status.value


def test_restart_does_not_refill_the_allowance(tmp_path):
    p = str(tmp_path / "j")
    j = journal(p, new=True)
    j.register_key(KeyChange("A", "h", pub(H), 0), None)
    j.arrive("A", "h", 70, "r1")
    assert spend_all(j, "1") == "released"
    head = j.log_head
    for n in range(4):
        j = journal(p)
        assert j.log_head == head or n
        assert spend_all(j, f"again{n}") == "waiting"
    assert j.vouched[("A", "h")] == 70
    with pytest.raises(ValueError):
        j.arrive("A", "h", 70, "r1")


def test_lost_or_changed_journal_stops_the_gate(tmp_path):
    p = str(tmp_path / "j")
    with pytest.raises(DamagedJournal):
        journal(p)
    j = journal(p, new=True)
    j.arrive("A", "h", 70, "r1")
    j.arrive("A", "h", 30, "r2")
    with pytest.raises(DamagedJournal):
        journal(p, new=True)
    raw = open(p, "rb").read()
    open(p, "wb").write(raw.replace(b"70", b"99"))
    with pytest.raises(DamagedJournal):
        journal(p)
    lines = raw.splitlines(keepends=True)
    open(p, "wb").write(lines[1])
    with pytest.raises(DamagedJournal):
        journal(p)
    open(p, "wb").write(raw[:-7])                 # power went out while the last line was being written
    j = journal(p)
    assert j.vouched[("A", "h")] == 70
    j.arrive("A", "h", 30, "r2")
    assert journal(p).vouched[("A", "h")] == 100


def test_money_that_can_come_back_does_not_count():
    w = World()
    w.enrol("A", "t", T)
    w.g.arrive("A", "t", 5000, "wire", final_at=2 * DAY)
    d = w.pay(("A", "t"), far, 5000, T)
    assert d.status.value == "needs_approval" and w.g.take_back("wire") and not w.g.take_back("wire")
    w.g.tick(3 * DAY)
    assert d.status.value == "needs_approval"
    w.g.arrive("A", "t", 5000, "wire2", final_at=4 * DAY)
    w.g.tick(4 * DAY)
    assert d.status.value == "released" and not w.g.take_back("wire2")


def test_old_vouched_money_goes_out_of_date():
    w = World(vouched_life=30 * DAY)
    w.enrol("A", "m", H)
    w.fund("A", "m", 300)
    w.g.tick(59 * DAY)
    assert w.pay(("A", "m"), far, 100, H).vouched == 100
    w.g.tick(60 * DAY)
    assert w.pay(("A", "m"), far, 100, H).vouched == 0


def test_moving_old_money_does_not_make_it_new():
    w = World(vouched_life=30 * DAY)
    w.enrol("A", "m", H)
    w.enrol("A", "n", T)
    w.fund("A", "m", 300)
    w.g.tick(45 * DAY)
    assert w.pay(("A", "m"), ("A", "n"), 300, H).vouched == 300
    w.g.tick(60 * DAY)
    assert w.pay(("A", "n"), far, 300, T).vouched == 0


def test_card_spending_lowers_what_is_vouched():
    w = World()
    w.enrol("A", "m", H)
    w.fund("A", "m", 300)
    w.g.spent_elsewhere("A", "m", 1000)
    assert w.pay(("A", "m"), far, 100, H).vouched == 0


def test_swapped_key_must_wait_for_new_money():
    w = World(key_wait=7 * DAY)
    w.enrol("A", "v", H)
    w.g.tick(7 * DAY)
    w.fund("A", "v", 500)
    w.enrol("A", "v", T)                      # the bank swaps in its own key, the old key did not agree
    w.fund("A", "v", 400)                     # payday
    w.g.tick(13 * DAY)
    d = w.pay(("A", "v"), far, 400, T)
    w.g.tick(14 * DAY - 1)
    assert d.status.value == "needs_approval"
    w.enrol("A", "v", H)                      # the customer notices and takes the account back
    w.g.tick(30 * DAY)
    assert d.status.value == "expired" and w.g.vouched[("A", "v")] == 0


def test_agreed_key_change_has_no_wait():
    w = World(key_wait=7 * DAY)
    w.enrol("A", "v", H)
    w.g.tick(7 * DAY)
    w.enrol("A", "v", T, old=H)
    w.fund("A", "v", 400)
    assert w.pay(("A", "v"), far, 400, T).vouched == 400


def test_a_flooding_account_waits_behind_a_quiet_one():
    w = World(refill=(100, 0))
    w.enrol("A", "t", T)
    w.enrol("A", "h", H)
    for _ in range(500):
        w.pay(("A", "t"), far, 10, T)
    d = w.pay(("A", "h"), far, 10, H)
    w.g.tick(HOUR)
    assert d.status.value == "released"


def test_approver_cannot_be_buried():
    w = World(open_unsigned=5, open_per_account=2)
    w.enrol("A", "t", T)
    w.enrol("A", "h", H)
    bad = [w.pay(("A", f"x{i}"), far, 101) for i in range(50)] + [w.pay(("A", "t"), far, 101, T) for _ in range(50)]
    assert sum(d.status.value == "needs_approval" for d in bad) == 7
    assert w.pay(("A", "h"), far, 101, H).status.value == "needs_approval"
    first = bad[0].order
    w.g.refuse(first.digest(), sign(APPROVER, first.refusal_message()))
    assert w.pay(("A", "x"), far, 101).status.value == "needs_approval"


def test_refill_cannot_be_trained_for_ever():
    a = Allowance((1000, 1000), (flat(1000), flat(1000)))
    for week in range(1, 60):
        a.advance(week * 7 * DAY)
        a.set_refill((flat(10**6), flat(10**6)))
    assert set(a.refill[0]) == {1250}
    a.set_refill((flat(2000), flat(2000)), approved=True)
    assert set(a.refill[0]) == {2000}


def test_clean_up_is_spread_out_but_expired_orders_never_leave():
    w = World(refill=(100, 100))
    ds = [w.pay(("A", f"x{i}"), far, 100, until=w.g.now + 1000) for i in range(1000)]
    w.g.tick(500 * HOUR)
    assert sum(d.status.value == "released" for d in ds) == 1
    assert len(w.g.decisions) >= 700


def test_journal_accepts_named_arguments(tmp_path):
    p = str(tmp_path / "j")
    j = journal(p, new=True)
    j.arrive(bank="A", account="h", amount=70, reference="r1", now=5, final_at=1000)
    assert j.vouched[("A", "h")] == 0
    j.tick(now=1000)
    assert journal(p).vouched[("A", "h")] == 70


# ---- second review, 25 December 2026 ----
def test_one_signature_cannot_pay_twice_as_text_and_number():
    w = World()
    w.enrol("A", "h", H)
    w.fund("A", "h", 500)
    w.pay(("A", "other"), far, 1, until=5)
    o = Order("A", "h", *far, 100, "7", 1000)
    assert w.g.submit(o, sign(H, o.message())).status.value == "released"
    for field in ("payer_bank", "payer", "payee_bank", "payee", "number"):
        with pytest.raises(ValueError):
            Order(**{**dict(payer_bank="A", payer="h", payee_bank="B", payee="sink", amount=100, number="7", valid_until=1000), field: 7})
    with pytest.raises(ValueError):
        w.g.arrive("A", "h", 5, 7)


@pytest.mark.parametrize("moved_on,still_good_until", [(20, 90), (50, 90), (84, 90)])
def test_waiting_for_a_new_key_does_not_make_old_money_new(moved_on, still_good_until):
    w = World(vouched_life=45 * DAY, key_wait=7 * DAY)
    w.enrol("A", "m", H)
    w.g.tick(8 * DAY)
    w.fund("A", "m", 300)
    w.g.tick((moved_on - 1) * DAY)
    w.enrol("A", "n", T)
    w.g.tick(moved_on * DAY)
    assert w.pay(("A", "m"), ("A", "n"), 300, H).vouched == 300
    w.g.tick(still_good_until * DAY - 1)
    assert w.g._held(("A", "n")) == (300 if moved_on + 6 < still_good_until else 0)
    w.g.tick(still_good_until * DAY)
    assert w.g._held(("A", "n")) == 0


def test_fake_signed_accounts_cannot_bury_the_approver():
    w = World(open_per_account=2, open_signed=5)
    for i in range(20):
        w.enrol("A", f"fake{i}", T)
    ds = [w.pay(("A", f"fake{i}"), far, 101, T) for i in range(20)]
    assert sum(d.status.value == "needs_approval" for d in ds) == 5
    w.g.refuse(ds[0].order.digest(), sign(APPROVER, ds[0].order.refusal_message()))
    assert w.pay(("A", "fake19"), far, 101, T).status.value == "needs_approval"
    assert w.pay(("A", "x"), far, 101).status.value == "needs_approval"          # unsigned requests have their own room


def test_refill_change_survives_a_restart_and_needs_the_approver(tmp_path):
    p, build = str(tmp_path / "j"), lambda: make(refill=(10, 10))
    j = Journal(p, build, new=True)
    j.set_refill("A", flat(0), flat(0), now=7 * DAY)
    o = Order("A", "t", *far, 100, "1", 8 * DAY)
    assert j.submit(o).status.value == "released"
    j.tick(7 * DAY + 10 * HOUR)
    want = (flat(500), flat(500))
    with pytest.raises(ValueError):
        j.set_refill("A", *want, approval=sign(T, refill_message("A", *want, 0)))
    ok = sign(APPROVER, refill_message("A", *want, 0))
    assert j.set_refill("A", *want, approval=ok) and j.allowances["A"].refill[0][0] == 500
    with pytest.raises(ValueError):
        j.set_refill("A", *want, approval=ok)                                      # an approval works once
    with pytest.raises(ValueError):
        j.set_refill("A", flat(1), [1] * 167 + [-1])
    k = Journal(p, build)
    assert k.allowances["A"].left == j.allowances["A"].left == [100, 0]
    assert k.allowances["A"].refill == j.allowances["A"].refill and k.log_head == j.log_head


def test_bad_input_never_stops_a_restart(tmp_path):
    p = str(tmp_path / "j")
    j = journal(p, new=True)
    for bad in (lambda: j.arrive("A", ["h"], 5, "r"), lambda: j.arrive("A", "h", "5", "r"), lambda: j.tick("soon"), lambda: j.arrive("A", "h", 5, "r", final_at="x"),
                lambda: j.set_refill("A", 5, 5)):
        with pytest.raises((ValueError, TypeError)):
            bad()
    j.arrive("A", "h", 70, "r")
    assert journal(p).vouched[("A", "h")] == 70


def test_nothing_follows_a_failed_write(tmp_path):
    p = str(tmp_path / "j")
    j = journal(p, new=True)
    j.arrive("A", "h", 70, "r1")
    real = j._file

    class Full:
        def write(self, _):
            raise OSError("disk full")
    j._file = Full()
    with pytest.raises(OSError):
        j.arrive("A", "h", 30, "r2")
    j._file = real
    with pytest.raises(DamagedJournal):
        j.arrive("A", "h", 30, "r3")
    assert journal(p).vouched[("A", "h")] == 70
