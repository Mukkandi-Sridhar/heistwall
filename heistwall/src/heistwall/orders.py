"""What people sign. Every field is length-prefixed so two different orders can never produce the same bytes."""
from __future__ import annotations

import hashlib
from dataclasses import dataclass

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey


def _pack(tag: str, *parts) -> bytes:
    out = [tag.encode()]
    for p in parts:
        raw = p if isinstance(p, bytes) else str(p).encode()
        out.append(len(raw).to_bytes(4, "big") + raw)
    return b"".join(out)


def text(*names) -> None:
    if any(type(n) is not str for n in names):
        raise ValueError("banks, accounts, numbers and references must be text")


def refill_message(bank: str, signed: list[int], unsigned: list[int], count: int) -> bytes:
    """What the outside approver signs to let the refill grow freely once. `count` stops an old approval being replayed."""
    return _pack("heistwall/refill/1|", bank, ",".join(map(str, signed)), ",".join(map(str, unsigned)), count)


def receiver_message(bank: str, payee_bank: str, payee: str, capacity: int, refill: int, count: int) -> bytes:
    """What the outside approver signs to give one receiver, such as a biller, its own limit. `count` stops an old approval being replayed."""
    return _pack("heistwall/receiver/1|", bank, payee_bank, payee, capacity, refill, count)


@dataclass(frozen=True, slots=True)
class Order:
    """One payment. Amounts are whole paise (or cents). `number` must never repeat for the same payer."""
    payer_bank: str
    payer: str
    payee_bank: str
    payee: str
    amount: int
    number: str
    valid_until: int  # milliseconds; a held-back order dies instead of being used months later

    def __post_init__(self):
        # 7 and "7" would sign as the same bytes but count as two different numbers, so one signature could pay twice.
        text(self.payer_bank, self.payer, self.payee_bank, self.payee, self.number)
        if type(self.amount) is not int or self.amount <= 0:
            raise ValueError("amount must be a positive whole number")
        if type(self.valid_until) is not int:
            raise ValueError("valid_until must be a whole number of milliseconds")

    def message(self) -> bytes:
        return _pack("heistwall/order/1|", self.payer_bank, self.payer, self.payee_bank, self.payee,
                     self.amount, self.number, self.valid_until)

    def approval_message(self) -> bytes:
        return _pack("heistwall/approve/1|", self.message())

    def refusal_message(self) -> bytes:
        return _pack("heistwall/refuse/1|", self.message())

    def digest(self) -> str:
        return hashlib.sha256(self.message()).hexdigest()

    @property
    def inside(self) -> bool:
        return self.payer_bank == self.payee_bank


@dataclass(frozen=True, slots=True)
class KeyChange:
    bank: str
    account: str
    new_key: bytes
    count: int  # how many keys this account has had; stops an old change being replayed

    def __post_init__(self):
        text(self.bank, self.account)
        if type(self.new_key) is not bytes or type(self.count) is not int:
            raise ValueError("a key change needs a key in bytes and a whole count")

    def message(self) -> bytes:
        return _pack("heistwall/key/1|", self.bank, self.account, self.new_key, self.count)


def sign(key: Ed25519PrivateKey, message: bytes) -> bytes:
    return key.sign(message)


def verify(public: bytes | None, signature: bytes | None, message: bytes) -> bool:
    if not public or not signature:
        return False
    try:
        Ed25519PublicKey.from_public_bytes(public).verify(signature, message)
        return True
    except (InvalidSignature, ValueError):
        return False
