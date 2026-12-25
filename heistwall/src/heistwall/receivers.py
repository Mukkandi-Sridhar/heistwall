"""How much money that nobody can vouch for one receiver may get from one bank.

A hostile bank can invent any number of senders. It cannot invent receivers: those are accounts at other banks, which check people.
"""
from __future__ import annotations

from collections import deque

from .allowance import HOUR_MS


def check_limit(capacity: int, refill: int) -> None:
    if any(type(x) is not int or x < 0 for x in (capacity, refill)):
        raise ValueError("a receiver's limit needs a whole size and a whole hourly refill, not negative")


class ReceiverLimit:
    __slots__ = ("capacity", "refill", "left", "dust", "now", "queue")

    def __init__(self, capacity: int, refill: int, now: int):
        self.capacity, self.refill, self.left, self.dust, self.now = capacity, refill, capacity, 0, now
        self.queue: deque = deque()          # payments waiting for this limit, oldest first: [number, decision, amount wanted]

    def advance(self, now: int) -> None:
        add, self.dust = divmod(self.dust + self.refill * (now - self.now), HOUR_MS)
        self.left, self.now = self.left + add, now
        self._full()

    def _full(self) -> None:
        if self.left >= self.capacity:       # a full limit forgets its dust, so it does not matter how often it is looked at
            self.left, self.dust = self.capacity, 0

    def take(self, amount: int) -> bool:
        if self.left < amount:
            return False
        self.left -= amount
        return True

    def give_back(self, amount: int) -> None:
        self.left += amount
        self._full()

    def ready_at(self, amount: int) -> int | None:
        """When `amount` will be there if nothing else happens. None: never."""
        short = amount - self.left
        if short <= 0:
            return self.now
        if not self.refill or amount > self.capacity:
            return None
        return self.now - (-(short * HOUR_MS - self.dust) // self.refill)

    def change(self, capacity: int, refill: int) -> None:
        """Money already used stays used: a new size never hands out a fresh full limit."""
        self.left = max(0, self.left + capacity - self.capacity)
        self.capacity, self.refill = capacity, refill
        self._full()
