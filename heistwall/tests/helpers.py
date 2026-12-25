from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from heistwall import Allowance, Gate, KeyChange, Order, WEEK_HOURS, sign

FAR = 10**9 // 2


def key(n: int) -> Ed25519PrivateKey:
    return Ed25519PrivateKey.from_private_bytes(n.to_bytes(32, "big"))


def pub(k) -> bytes:
    return k.public_key().public_bytes_raw()


APPROVER = key(99)


def flat(x):
    return [x] * WEEK_HOURS


def make(cap=(100, 100), refill=(0, 0), large=100, banks=("A", "B"), key_wait=0, vouched_life=None, **kw):
    return Gate({b: Allowance(cap, (flat(refill[0]), flat(refill[1]))) for b in banks}, {b: large for b in banks}, pub(APPROVER),
                key_wait=key_wait, vouched_life=vouched_life, **kw)


class World:
    """Small helper so tests read like stories."""

    def __init__(self, **kw):
        self.g = make(**kw)
        self.n = 0

    def enrol(self, bank, acct, k, old=None):
        c = KeyChange(bank, acct, pub(k), self.g.key_count[(bank, acct)])
        return self.g.register_key(c, sign(old, c.message()) if old else None)

    def fund(self, bank, acct, amount):
        self.n += 1
        self.g.arrive(bank, acct, amount, f"ref{self.n}")

    def order(self, src, dst, amount, until=None):
        self.n += 1
        return Order(*src, *dst, amount, f"n{self.n}", self.g.now + FAR if until is None else until)

    def pay(self, src, dst, amount, k=None, now=None, until=None):
        if now is not None:
            self.g.tick(now)
        o = self.order(src, dst, amount, until)
        return self.g.submit(o, sign(k, o.message()) if k else None)
