"""Random histories run through the library and through a deliberately plain second version, written from the rules alone.

The plain version keeps full lists, uses exact fractions and rescans everything. Any difference is a bug in one of them.
The loss bound is then checked on the library's own numbers.
"""
import dataclasses
import random
from fractions import Fraction

import pytest
from helpers import APPROVER, FAR, World, key
from heistwall import HOUR_MS, Order, Status, receiver_message, sign

ACCTS = [("A", "a1"), ("A", "a2"), ("A", "victim"), ("B", "b1"), ("B", "b2")]
KEYS = {a: key(i + 1) for i, a in enumerate(ACCTS)}


class Plain:
    def __init__(self, cap, refill, large, life, wait, open_unsigned, open_each, open_signed, person=None):
        self.cap, self.refill, self.large, self.life, self.wait = cap, refill, large, life, wait
        self.open_unsigned, self.open_each, self.open_signed = open_unsigned, open_each, open_signed
        self.lots = {a: [] for a in ACCTS}        # every piece of vouched money with the period it arrived in
        self.trust = {a: 0 for a in ACCTS}
        self.later = []                           # [time, account, amount, reference, period it is dated by, or None for the period it starts to count in]
        self.tok = {b: [Fraction(cap[0]), Fraction(cap[1])] for b in "AB"}
        self.turn, self.mine = {b: 0 for b in "AB"}, {a: 0 for a in ACCTS}
        self.person = person                      # what one receiver may get without evidence: (size, per hour), or None
        self.lim, self.rtok, self.rq = {}, {}, {}
        self.t, self.q = 0, []                    # q: dicts, in order of arrival

    def limit(self, to):
        return self.lim.get(to, self.person)

    def room(self, to):
        return self.rtok.setdefault(to, Fraction(self.limit(to)[0]))

    def back(self, p, used=0):
        if p["held"]:
            self.rtok[p["to"]] = min(Fraction(self.limit(p["to"])[0]), self.room(p["to"]) + p["held"] - used)
            p["held"] = 0

    def enter(self, p, u):
        """Into a lane, or first past its receiver's limit."""
        if self.person:
            if u > self.limit(p["to"])[0]:
                return self.ask(p)
            if self.rq.get(p["to"]) or self.room(p["to"]) < u:
                p.update(at=True, want=u)
                self.rq.setdefault(p["to"], []).append(p)
                p["line"] = self.n = getattr(self, "n", 0) + 1
                return
            self.rtok[p["to"]] -= u
            p["held"] = u
        self.join(p, u)

    def join(self, p, u):
        p["queued"], p["at"] = True, False
        p["pos"] = self.pos = getattr(self, "pos", 0) + 1
        if p["signed"]:
            p["start"] = max(self.turn[p["who"][0]], self.mine[p["who"]])
            self.mine[p["who"]] = p["start"] + u

    def receivers(self):
        held_up = set()
        for p in sorted((p for q in self.rq.values() for p in q), key=lambda p: p["line"]):
            if p["to"] in held_up:
                continue
            if p["at"] and p["state"] == "waiting":
                if p["want"] > self.limit(p["to"])[0]:
                    p["at"] = False
                    self.ask(p)
                elif self.room(p["to"]) >= p["want"]:
                    self.rtok[p["to"]] -= p["want"]
                    p["held"] = p["want"]
                    self.join(p, p["want"])
                else:
                    held_up.add(p["to"])
                    continue
            self.rq[p["to"]].remove(p)

    def set_receiver(self, to, size, refill):
        self.rtok[to] = min(Fraction(size), max(Fraction(0), self.room(to) + size - self.limit(to)[0]))
        self.lim[to] = (size, refill)

    def period(self):
        return self.t // self.life if self.life else 0

    def V(self, a):
        self.lots[a] = [x for x in self.lots[a] if x[0] > 0 and self.period() - x[1] < 2]
        return sum(x[0] for x in self.lots[a])

    def take(self, a, amount):
        self.V(a)
        got = []
        for x in sorted(self.lots[a], key=lambda x: x[1]):
            n = min(amount, x[0])
            x[0] -= n
            amount -= n
            if n:
                got.append([n, x[1]])
        assert amount == 0
        return got

    def give(self, a, pieces, not_before=0, ref=None, moved=False):
        start = max(not_before, self.trust[a])
        if start > self.t:
            self.later += [[start, a, n, ref, born if moved else None] for n, born in pieces]
        else:
            self.lots[a] += [list(x) for x in pieces]
            self.cover([a])

    def need(self, p):
        return p["o"].amount - (min(p["o"].amount, self.V(p["who"])) if p["signed"] else 0)

    def out(self, p, u):
        self.back(p, u)
        self.take(p["who"], p["o"].amount - u)
        p.update(state="released", v=p["o"].amount - u, u=u)
        self.give(p["to"], [[p["o"].amount, self.period()]])

    def ask(self, p):
        same = [x for x in self.q if x["state"] == "needs_approval" and x["signed"] == p["signed"]
                and (x["who"] == p["who"] if p["signed"] else x["who"][0] == p["who"][0])]
        bank = [x for x in self.q if x["state"] == "needs_approval" and x["signed"] and x["who"][0] == p["who"][0]]
        full = len(same) >= self.open_each or len(bank) >= self.open_signed if p["signed"] else len(same) >= self.open_unsigned
        p["state"] = "rejected" if full else "needs_approval"

    def cover(self, whos):
        for w in whos:
            for p in self.q:
                if p["who"] == w and p["signed"] and p["state"] in ("waiting", "needs_approval"):
                    if self.need(p) > 0:
                        break
                    self.out(p, 0)

    def pump(self, bank):
        for lane in (0, 1):
            while True:
                w = [p for p in self.q if p["queued"] and p["who"][0] == bank and p["signed"] == (lane == 0)]
                if not w:
                    break
                p = min(w, key=lambda p: (p["start"], p["pos"]) if lane == 0 else p["pos"])
                u = self.need(p) if p["state"] == "waiting" else 0
                again = self.person and p["state"] == "waiting" and p["held"] < u <= self.large
                if p["state"] == "waiting" and u <= self.large and not again and int(self.tok[bank][lane]) < u:
                    break
                p["queued"] = False
                if lane == 0:
                    self.turn[bank] = max(self.turn[bank], p["start"])
                if p["state"] != "waiting":
                    continue
                if u > self.large or again:
                    self.back(p)
                    self.enter(p, u) if again else self.ask(p)
                    continue
                self.tok[bank][lane] -= u
                self.out(p, u)

    def tick(self, now):
        # time moves in whole hours in these histories, so refill is exact
        for _ in range((now - self.t) // HOUR_MS):
            for b in "AB":
                add = [Fraction(x) for x in self.refill]
                room = [self.cap[i] - self.tok[b][i] for i in (0, 1)]
                spill = [max(0, add[1] - room[1]), max(0, add[0] - room[0])]
                self.tok[b] = [min(Fraction(self.cap[i]), self.tok[b][i] + min(add[i], room[i]) + spill[i]) for i in (0, 1)]
            for to in self.rtok:
                self.rtok[to] = min(Fraction(self.limit(to)[0]), self.rtok[to] + self.limit(to)[1])
        self.t = now
        due = sorted((x for x in self.later if x[0] <= now), key=lambda x: x[0])
        self.later = [x for x in self.later if x[0] > now]
        for _, a, n, _, born in due:
            self.lots[a].append([n, self.period() if born is None else born])
        self.cover([x[1] for x in due])
        self.receivers()
        for b in "AB":
            self.pump(b)

    def swap_key(self, a):
        self.lots[a], self.trust[a] = [], self.t + self.wait
        self.later = [x for x in self.later if x[1] != a]
        for p in self.q:
            if p["who"] == a and p["signed"] and p["state"] in ("waiting", "needs_approval"):
                p["state"] = "expired"
                self.back(p)

    def submit(self, o, signed):
        p = dict(o=o, who=(o.payer_bank, o.payer), to=(o.payee_bank, o.payee), signed=signed, state="waiting", v=0, u=0, queued=False, start=0, held=0, at=False)
        if o.inside:
            v = o.amount - self.need(p)
            p.update(state="released", v=v, u=o.amount - v)
            self.q.append(p)
            if v:
                self.give(p["to"], self.take(p["who"], v), moved=True)
            return p
        u = self.need(p)
        if u == 0:
            self.q.append(p)
            self.out(p, 0)
        elif u > self.large:
            self.ask(p)
            self.q.append(p)
        else:
            self.q.append(p)
            self.enter(p, u)
        self.pump(o.payer_bank)
        return p


def history(seed, steps=120):
    r = random.Random(seed)
    cap, refill = (r.randint(20, 60), r.randint(20, 60)), (r.randint(0, 15), r.randint(0, 15))
    large = min(cap)
    life, wait = r.choice([None, 6 * HOUR_MS, 20 * HOUR_MS]), r.choice([0, 5 * HOUR_MS])
    limits = r.choice([(100, 100, 100), (2, 1, 100), (2, 2, 3)])
    person = r.choice([None, (r.randint(5, large), r.randint(0, 9))])
    w = World(receiver_limit={b: person for b in "AB"} if person else None, cap=cap, refill=refill, large=large, vouched_life=life, key_wait=wait, open_unsigned=limits[0], open_per_account=limits[1], open_signed=limits[2])
    m = Plain(cap, refill, large, life, wait, *limits, person)
    changed, start = set(), w.g.now
    for a in ACCTS:
        w.enrol(*a, KEYS[a])
        m.swap_key(a)
    pairs, came, refs = [], {a: 0 for a in ACCTS}, []
    for i in range(steps):
        c = r.random()
        if c < .15:
            w.g.tick(w.g.now + HOUR_MS * r.randint(1, 3))
            m.tick(w.g.now)
        elif c < .28:
            a, x = r.choice(ACCTS), r.randint(1, 80)
            final = r.choice([0, w.g.now + HOUR_MS * r.randint(1, 6)])
            w.g.arrive(*a, x, f"in{i}", final_at=final)
            refs.append(f"in{i}")
            came[a] += x
            m.give(a, [[x, m.period()]], final, f"in{i}")
        elif c < .3 and refs:
            ref = r.choice(refs)
            held = [x for x in m.later if x[3] == ref]
            m.later = [x for x in m.later if x[3] != ref]
            assert w.g.take_back(ref) == bool(held) or not held
        elif c < .32:
            a = r.choice(ACCTS)
            w.enrol(*a, KEYS[a])
            m.swap_key(a)
        elif c < .33 and person:
            to, size, more = r.choice([(b, *a) for b in "AB" for a in ACCTS if a[0] != b]), r.randint(0, 80), r.randint(0, 20)
            w.g.set_receiver(*to, size, more, sign(APPROVER, receiver_message(*to, size, more, w.g.receiver_count[to])))
            m.set_receiver(to[1:], size, more)
            changed.add(to)
        elif c < .34:
            a, x = r.choice(ACCTS), r.randint(1, 30)
            w.g.spent_elsewhere(*a, x)
            m.take(a, min(x, m.V(a)))
        else:
            s, d = r.sample(ACCTS, 2)
            o = Order(*s, *d, r.randint(1, 90), f"m{i}", w.g.now + FAR)
            can = s[1] != "victim" and r.random() < .6
            pairs.append((w.g.submit(o, sign(KEYS[s], o.message()) if can else None), m.submit(o, can)))
        for d, p in pairs:
            assert (d.status.value, d.vouched, d.unvouched) == (p["state"], p["v"], p["u"]), (seed, i)
        assert {a: w.g._held(a) for a in ACCTS} == {a: m.V(a) for a in ACCTS}, (seed, i)
        for b in "AB":
            assert w.g.allowances[b].left == [int(x) for x in m.tok[b]], (seed, i)
            # T1: what left this bank unvouched never passes the allowance and its refill
            al = w.g.allowances[b]
            left = sum(d.unvouched for d, _ in pairs if d.status is Status.RELEASED and not d.order.inside and d.order.payer_bank == b)
            assert left == al.drawn <= sum(al.capacity) + al.granted
            # T3: nor does what one receiver got pass that receiver's own limit and refill
            for a in ACCTS if person else ():
                if a[0] != b and (b, *a) not in changed:
                    got = sum(d.unvouched for d, _ in pairs if d.status is Status.RELEASED and not d.approved and (d.order.payer_bank, d.order.payee_bank, d.order.payee) == (b, *a))
                    assert got <= person[0] + person[1] * ((w.g.now - start) // HOUR_MS), (seed, i)
    out = sum(d.order.amount for d, _ in pairs if d.status is Status.RELEASED and not d.order.inside and d.order.payer_bank == "A")
    back = sum(d.order.amount for d, _ in pairs if d.status is Status.RELEASED and not d.order.inside and d.order.payer_bank == "B")
    al = w.g.allowances["A"]
    assert out - back - sum(came[a] for a in ACCTS if a[0] == "A") <= sum(al.capacity) + al.granted


@pytest.mark.parametrize("block", range(20))
def test_library_matches_plain_version(block):
    for s in range(block * 100, block * 100 + 100):
        history(s)
