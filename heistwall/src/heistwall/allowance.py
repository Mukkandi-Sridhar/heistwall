"""The allowance for money nobody can vouch for. Two lanes, one shared total, whole numbers only."""
from __future__ import annotations

HOUR_MS = 3_600_000
WEEK_HOURS = 168
WEEK_MS = HOUR_MS * WEEK_HOURS
SIGNED, UNSIGNED = 0, 1


class Allowance:
    """`capacity` and `refill` are per lane: (signed, unsigned). `refill` holds 168 hourly amounts, one per hour of the week.

    When one lane is full its refill spills into the other, so nothing is wasted. A lane never takes what
    the other has saved: otherwise a flood in one lane would empty both.
    """

    def __init__(self, capacity: tuple[int, int], refill: tuple[list[int], list[int]], now: int = 0):
        if any(type(c) is not int or c < 0 for c in capacity):
            raise ValueError("capacity must be whole and not negative")
        if any(len(r) != WEEK_HOURS or any(type(x) is not int or x < 0 for x in r) for r in refill):
            raise ValueError("refill needs 168 whole hourly amounts per lane")
        self.capacity = tuple(capacity)
        self.refill = (list(refill[0]), list(refill[1]))
        self.left = [capacity[0], capacity[1]]
        self.granted = 0          # everything refill has ever offered, kept or not
        self.drawn = 0
        self.now = now
        self._dust = [0, 0]       # parts of a paisa, in paisa-milliseconds per hour
        self._last_growth = now
        self._approved = (list(refill[0]), list(refill[1]))     # what someone outside the bank last agreed to

    def advance(self, now: int) -> None:
        while self.now < now:
            hour_end = (self.now // HOUR_MS + 1) * HOUR_MS
            step = min(now, hour_end) - self.now
            h = (self.now // HOUR_MS) % WEEK_HOURS
            spill = [0, 0]
            for lane in (SIGNED, UNSIGNED):
                add, self._dust[lane] = divmod(self._dust[lane] + self.refill[lane][h] * step, HOUR_MS)
                self.granted += add
                room = self.capacity[lane] - self.left[lane]
                self.left[lane] += min(add, room)
                spill[1 - lane] = max(0, add - room)
            for lane in (SIGNED, UNSIGNED):
                self.left[lane] = min(self.capacity[lane], self.left[lane] + spill[lane])
            self.now += step

    def draw(self, lane: int, amount: int) -> bool:
        if amount < 0:
            raise ValueError("cannot draw a negative amount")
        if self.left[lane] < amount:
            return False
        self.left[lane] -= amount
        self.drawn += amount
        return True

    def set_refill(self, wanted: tuple[list[int], list[int]], approved: bool = False) -> None:
        """Without outside approval each hour may grow by at most 5 percent, once a week, and never past 25 percent over
        the last approved level, or a patient thief could train it upward for a year. Falling is always allowed.

        An hour at zero therefore stays at zero until someone outside the bank approves a start.
        """
        for lane in (SIGNED, UNSIGNED):          # look at everything first, so a bad value changes nothing
            if len(wanted[lane]) != WEEK_HOURS:
                raise ValueError("refill needs 168 hourly amounts per lane")
            if any(type(x) is not int or x < 0 for x in wanted[lane]):
                raise ValueError("refill must be whole and not negative")
        may_grow = approved or self.now - self._last_growth >= WEEK_MS
        grew = False
        for lane in (SIGNED, UNSIGNED):
            for h, new in enumerate(wanted[lane]):
                old = self.refill[lane][h]
                if new > old:
                    if not may_grow:
                        continue
                    if not approved:
                        new = max(old, min(new, old * 105 // 100, self._approved[lane][h] * 125 // 100))
                    grew = grew or new > old
                self.refill[lane][h] = new
        if approved:
            self._approved = (list(self.refill[0]), list(self.refill[1]))
        if grew:
            self._last_growth = self.now
