"""The gate. It runs at the payment network and never believes the sending bank about money or orders."""
from __future__ import annotations

import hashlib
import heapq
import threading
from collections import defaultdict, deque
from dataclasses import dataclass
from enum import Enum

from .allowance import HOUR_MS, SIGNED, UNSIGNED, Allowance
from .orders import KeyChange, Order, receiver_message, refill_message, text, verify
from .receivers import ReceiverLimit, check_limit

DAY_MS = 24 * HOUR_MS
CLEAN_UP = 200          # finished orders forgotten per call, so one call can never stall the gate


class Status(str, Enum):
    RELEASED = "released"
    WAITING = "waiting"
    NEEDS_APPROVAL = "needs_approval"
    EXPIRED = "expired"
    REJECTED = "rejected"


@dataclass(slots=True)
class Decision:
    order: Order
    status: Status
    signed: bool = False
    vouched: int = 0
    unvouched: int = 0
    submitted: int = 0
    decided: int | None = None
    approved: bool = False
    held: int = 0                # what this payment holds of its receiver's limit while it waits in a lane
    at_receiver: bool = False    # waiting for its receiver's limit, not yet in a lane
    reason: str = ""


class Gate:
    def __init__(self, allowances: dict[str, Allowance], large: dict[str, int], approver: bytes | None = None, now: int = 0,
                 longest_validity: int = 7 * DAY_MS, key_wait: int = 7 * DAY_MS, vouched_life: int | None = 45 * DAY_MS,
                 open_unsigned: int = 100, open_per_account: int = 3, open_signed: int = 1000,
                 receiver_limit: dict[str, tuple[int, int]] | None = None):
        """`allowances` and `large` are per guarded bank. Banks not listed are treated as having no allowance at all.

        key_wait: after a first key, or a change the old key did not agree to, new money counts only after this long.
        vouched_life: vouched money not used for one to two of these periods stops counting. None keeps it for ever.
        open_unsigned, open_per_account: how many requests may wait for the outside approver, per bank and per signed account.
        open_signed: the same for all signed accounts of a bank together, because a hostile bank can open as many accounts as it likes.
        receiver_limit: per guarded bank, (size, refill per hour) of the unvouched money any one receiver may get from it. A bank not
        listed has no such limit. Payments above the size need approval. `set_receiver` gives known billers more.
        """
        for bank, a in allowances.items():
            if large[bank] > min(a.capacity):
                raise ValueError(f"{bank}: the large-payment size must fit inside each lane, or payments could wait for ever")
        self.receiver_limit = dict(receiver_limit or {})
        for bank, (size, refill) in self.receiver_limit.items():
            if bank not in allowances:
                raise ValueError(f"{bank}: a receiver limit needs a guarded bank")
            check_limit(size, refill)
        self._receivers: dict[tuple[str, str, str], ReceiverLimit] = {}      # only those in use or with their own limit
        self._own_limit: dict[tuple[str, str, str], tuple[int, int]] = {}
        self.receiver_count: dict[tuple[str, str, str], int] = defaultdict(int)
        self._look: list[tuple[int, tuple[str, str, str]]] = []              # when to look at a receiver again
        self.allowances, self.large, self.approver, self.now = allowances, large, approver, now
        self.vouched: dict[tuple[str, str], int] = defaultdict(int)
        self.keys: dict[tuple[str, str], bytes] = {}
        self.key_count: dict[tuple[str, str], int] = defaultdict(int)
        self.decisions: dict[str, Decision] = {}
        self._used: set[tuple[str, str, str]] = set()
        self._lanes: dict[str, tuple[list, deque]] = {b: ([], deque()) for b in allowances}   # signed is a heap: accounts take turns
        self._turn = {b: 0 for b in allowances}                                               # start tag of the last signed payment served
        self._account_turn: dict[tuple[str, str], int] = {}
        self._count = 0
        self._old: dict[tuple[str, str], int] = defaultdict(int)      # part of `vouched` that goes out of date at the next period
        self._period: dict[tuple[str, str], int] = {}
        self._trusted_from: dict[tuple[str, str], int] = {}
        self._later: list[list] = []                                  # money that does not count yet: [time, tie, account, amount, reference, old part, period it was moved in or None]
        self._later_by_ref: dict[str, list] = {}
        self.key_wait, self.vouched_life = key_wait, vouched_life
        self.open_unsigned, self.open_per_account, self.open_signed = open_unsigned, open_per_account, open_signed
        self._open: dict = defaultdict(int)
        self.refill_count: dict[str, int] = defaultdict(int)          # approved refill changes so far, per bank
        self._signed_waiting: dict[tuple[str, str], deque[Decision]] = {}
        self._fresh: deque[tuple[str, str]] = deque()        # accounts that just received vouched money
        self._forget: list[tuple[int, str, tuple[str, str, str]]] = []
        self.longest_validity = longest_validity
        self._head = b"\0" * 32
        self.log: list[tuple[int, str, str]] = []
        self._lock = threading.RLock()

    # ---- what callers use -------------------------------------------------
    def submit(self, order: Order, signature: bytes | None = None, now: int | None = None) -> Decision:
        with self._lock:
            self._tick(now)
            slot = (order.payer_bank, order.payer, order.number)
            if slot in self._used:
                return Decision(order, Status.REJECTED, submitted=self.now, reason="this order number was already used")
            if order.payer_bank not in self.allowances:
                return Decision(order, Status.REJECTED, submitted=self.now, reason="unknown sending bank")
            if self.now > order.valid_until:
                return Decision(order, Status.EXPIRED, submitted=self.now, reason="past its valid-until time")
            if order.valid_until - self.now > self.longest_validity:
                return Decision(order, Status.REJECTED, submitted=self.now, reason="valid for too long")
            payer = (order.payer_bank, order.payer)
            d = Decision(order, Status.WAITING, submitted=self.now, signed=verify(self.keys.get(payer), signature, order.message()))
            self._used.add(slot)
            self.decisions[order.digest()] = d
            heapq.heappush(self._forget, (order.valid_until, order.digest(), slot))
            if order.inside:
                self._inside(d)
            else:
                self._place(d)
                self._settle()
                self._pump(order.payer_bank)
            self._settle()
            return d

    def arrive(self, bank: str, account: str, amount: int, reference: str, now: int | None = None, final_at: int | None = None) -> None:
        """Settled money from a bank this gate does not guard. Only the network itself may call this, never the receiving bank.

        If the sender can still take the money back, pass the time that ends as `final_at`. Until then it does not count.
        """
        with self._lock:
            self._tick(now)
            text(bank, account, reference)
            if final_at is not None and type(final_at) is not int:
                raise ValueError("final_at must be a whole number of milliseconds")
            slot = ("arrival", "", reference)
            if type(amount) is not int or amount <= 0:
                raise ValueError("amount must be a positive whole number")
            if slot in self._used:
                raise ValueError("this arrival was already counted")
            self._used.add(slot)
            self._note("arrive", f"{(bank, account)} {amount} {reference}")
            self._credit((bank, account), amount, 0, final_at or 0, reference)
            self._settle()

    def take_back(self, reference: str, now: int | None = None) -> bool:
        """The sender reversed an arrival. True if it had not been counted yet. False means it was already final or unknown."""
        with self._lock:
            self._tick(now)
            text(reference)
            entry = self._later_by_ref.pop(reference, None)
            if entry is None:
                return False
            entry[3] = 0
            self._note("take_back", reference)
            return True

    def spent_elsewhere(self, bank: str, account: str, amount: int, now: int | None = None) -> None:
        """A card or cash network says this account spent money this gate did not see. It can only lower what is vouched for."""
        with self._lock:
            self._tick(now)
            text(bank, account)
            if type(amount) is not int or amount <= 0:
                raise ValueError("amount must be a positive whole number")
            who = (bank, account)
            self._spend(who, min(amount, self._held(who)))
            self._note("elsewhere", f"{who} {amount}")

    def register_key(self, change: KeyChange, old_signature: bytes | None = None, now: int | None = None) -> bool:
        """Returns True if the old key agreed. If not, the key still changes but nothing already vouched for carries over."""
        with self._lock:
            self._tick(now)
            who = (change.bank, change.account)
            if change.count != self.key_count[who]:
                raise ValueError("key change is out of order")
            if len(change.new_key) != 32:
                raise ValueError("not an Ed25519 public key")
            agreed = verify(self.keys.get(who), old_signature, change.message())
            if not agreed:
                self.vouched[who] = self._old[who] = 0
                self._trusted_from[who] = self.now + self.key_wait
                for entry in self._later:             # money on its way in was meant for the old key
                    if entry[2] == who:
                        entry[3] = 0
            # Orders signed with the outgoing key must not wait for tomorrow's money: that key may be the stolen one.
            for d in self._signed_waiting.pop(who, ()):
                if d.status in (Status.WAITING, Status.NEEDS_APPROVAL):
                    self._finish(d, Status.EXPIRED, "the key changed; please send it again")
            self.keys[who] = change.new_key
            self.key_count[who] += 1
            self._note("key", f"{who} agreed={agreed} {change.new_key.hex()}")
            return agreed

    def approve(self, digest: str, signature: bytes, now: int | None = None) -> bool:
        """Someone outside the bank looked at one large payment and vouches for it. It then does not use the allowance."""
        with self._lock:
            self._tick(now)
            d = self.decisions.get(digest)
            if d is None or d.status is not Status.NEEDS_APPROVAL:
                return False
            if not verify(self.approver, signature, d.order.approval_message()):
                return False
            if self.now > d.order.valid_until:
                self._finish(d, Status.EXPIRED, "past its valid-until time")
                return False
            d.approved = True
            self._release(d, self._unvouched(d))
            self._settle()
            return True

    def refuse(self, digest: str, signature: bytes, now: int | None = None) -> bool:
        """The approver says no. The payment is over: later money cannot revive it."""
        with self._lock:
            self._tick(now)
            d = self.decisions.get(digest)
            if d is None or d.status is not Status.NEEDS_APPROVAL or not verify(self.approver, signature, d.order.refusal_message()):
                return False
            self._finish(d, Status.REJECTED, "refused by the outside approver")
            return True

    def set_refill(self, bank: str, signed: list[int], unsigned: list[int], approval: bytes | None = None, now: int | None = None) -> bool:
        """New hourly refill for one bank. Growth is capped unless the outside approver signed `refill_message` for exactly these amounts."""
        with self._lock:
            self._tick(now)
            if bank not in self.allowances:
                raise ValueError("unknown bank")
            approved = approval is not None
            if approved and not verify(self.approver, approval, refill_message(bank, signed, unsigned, self.refill_count[bank])):
                raise ValueError("the outside approver did not sign this refill")
            self._pump(bank)                          # time up to now is paid out at the old rate
            self.allowances[bank].set_refill((signed, unsigned), approved)
            self.refill_count[bank] += approved
            self._note("refill", f"{bank} approved={approved} {signed} {unsigned}")
            return approved

    def set_receiver(self, bank: str, payee_bank: str, payee: str, capacity: int, refill: int, approval: bytes, now: int | None = None) -> None:
        """Give one receiver its own limit, up or down. Always needs the outside approver: the bank would vouch for its thieves."""
        with self._lock:
            self._tick(now)
            text(bank, payee_bank, payee)
            check_limit(capacity, refill)
            to = (bank, payee_bank, payee)
            if bank not in self.receiver_limit:
                raise ValueError("this bank has no receiver limits")
            if not verify(self.approver, approval, receiver_message(*to, capacity, refill, self.receiver_count[to])):
                raise ValueError("the outside approver did not sign this limit")
            self._receiver(to).change(capacity, refill)
            self._own_limit[to] = (capacity, refill)
            self.receiver_count[to] += 1
            heapq.heappush(self._look, (self.now, to))
            self._note("receiver", f"{to} {capacity} {refill}")

    def tick(self, now: int) -> None:
        """Let time pass, so waiting payments can leave. Call it at least once a minute."""
        with self._lock:
            self._tick(now)
            self._look_at_receivers()
            for bank in self.allowances:
                self._pump(bank)

    def waiting(self, bank: str) -> int:
        with self._lock:
            signed, unsigned = self._lanes[bank]
            here = sum(e[2].status is Status.WAITING for e in signed) + sum(d.status is Status.WAITING for d in unsigned)
            return here + sum(e[1].status is Status.WAITING for to, r in self._receivers.items() if to[0] == bank for e in r.queue)

    # ---- rules ------------------------------------------------------------
    def _tick(self, now: int | None) -> None:
        if now is None:
            return
        if type(now) is not int:
            raise ValueError("time must be a whole number of milliseconds")
        if now < self.now:
            raise ValueError("time cannot run backwards")
        self.now = now
        while self._later and self._later[0][0] <= now:
            _, _, who, amount, reference, old, moved_in = heapq.heappop(self._later)
            self._later_by_ref.pop(reference, None)
            if amount and moved_in is not None and self.vouched_life:      # money moved inside the bank aged while it waited
                periods = now // self.vouched_life - moved_in
                if periods:
                    amount = old = amount - old if periods == 1 else 0
            if amount:
                self._credit(who, amount, old)
        self._settle()
        # An order past its time can never be accepted again, so its number no longer needs remembering.
        for _ in range(CLEAN_UP):
            if not self._forget or self._forget[0][0] >= now:
                break
            _, digest, slot = self._forget[0]
            d = self.decisions[digest]
            if d.status in (Status.WAITING, Status.NEEDS_APPROVAL):
                self._finish(d, Status.EXPIRED, "past its valid-until time")
            heapq.heappop(self._forget)
            self.decisions.pop(digest)
            self._used.discard(slot)

    def _held(self, who: tuple[str, str]) -> int:
        """Vouched money that is still in date. Each period, whatever was already old at the last change of period is dropped."""
        if self.vouched_life:
            p = self.now // self.vouched_life
            last = self._period.get(who, p)
            if p > last:
                self.vouched[who] = self.vouched[who] - self._old[who] if p == last + 1 else 0
                self._old[who] = self.vouched[who]
            self._period[who] = p
        return self.vouched[who]

    def _spend(self, who: tuple[str, str], amount: int) -> int:
        """Takes the oldest first. Returns how much of it was old, so a transfer cannot make old money new."""
        self._held(who)
        old = min(amount, self._old[who])
        self._old[who] -= old
        self.vouched[who] -= amount
        return old

    def _credit(self, who: tuple[str, str], amount: int, old: int, counts_from: int = 0, reference: str | None = None, moved: bool = False) -> None:
        counts_from = max(counts_from, self._trusted_from.get(who, 0))
        if counts_from > self.now:
            self._count += 1
            moved_in = self.now // self.vouched_life if moved and self.vouched_life else None
            entry = [counts_from, self._count, who, amount, reference if reference is not None else ("moved", self._count), old, moved_in]
            heapq.heappush(self._later, entry)
            self._later_by_ref[entry[4]] = entry
            return
        self._held(who)
        self.vouched[who] += amount
        self._old[who] += old
        self._fresh.append(who)

    def _unvouched(self, d: Decision) -> int:
        return d.order.amount - (min(d.order.amount, self._held((d.order.payer_bank, d.order.payer))) if d.signed else 0)

    def _ask(self, d: Decision) -> None:
        """Too large to leave on the allowance. Open requests are limited, or a thief could bury the approver."""
        bank, payer = d.order.payer_bank, d.order.payer
        limits = {(bank, payer): self.open_per_account, (bank, SIGNED): self.open_signed} if d.signed else {(bank, UNSIGNED): self.open_unsigned}
        if any(self._open[slot] >= limit for slot, limit in limits.items()):
            self._finish(d, Status.REJECTED, "too many requests already wait for approval")
            return
        for slot in limits:
            self._open[slot] += 1
        d.status, d.reason = Status.NEEDS_APPROVAL, "large and not vouched for"

    def _inside(self, d: Decision) -> None:
        o = d.order
        moved = o.amount - self._unvouched(d)
        old = self._spend((o.payer_bank, o.payer), moved) if moved else 0
        d.vouched, d.unvouched = moved, o.amount - moved
        self._finish(d, Status.RELEASED, "inside one bank")
        if moved:
            self._credit((o.payee_bank, o.payee), moved, old, moved=True)

    def _place(self, d: Decision) -> None:
        bank = d.order.payer_bank
        u = self._unvouched(d)
        if u == 0:
            self._release(d, 0)
        elif u > self.large[bank]:
            self._ask(d)
        elif bank in self.receiver_limit:
            self._to_receiver(d, u)
        else:
            self._join(d, u)
        if d.signed and d.status in (Status.WAITING, Status.NEEDS_APPROVAL):
            self._signed_waiting.setdefault((bank, d.order.payer), deque()).append(d)

    def _receiver(self, to: tuple[str, str, str]) -> ReceiverLimit:
        r = self._receivers.get(to)
        if r is None:
            r = self._receivers[to] = ReceiverLimit(*self._own_limit.get(to, self.receiver_limit[to[0]]), self.now)
        r.advance(self.now)
        return r

    def _to_receiver(self, d: Decision, u: int) -> None:
        """A payment must fit in its receiver's limit before it may take a place in a lane. It keeps that much until it leaves."""
        to = (d.order.payer_bank, d.order.payee_bank, d.order.payee)
        r = self._receiver(to)
        if u > r.capacity:
            self._ask(d)
        elif r.queue or not r.take(u):
            self._count += 1
            d.at_receiver = True
            r.queue.append((self._count, d, u))
            if len(r.queue) == 1:
                self._look_later(to, r)
        else:
            d.held = u
            self._join(d, u)
        self._drop_if_idle(to, r)

    def _look_later(self, to: tuple[str, str, str], r: ReceiverLimit) -> None:
        when = r.ready_at(r.queue[0][2])
        if when is not None:
            heapq.heappush(self._look, (when, to))

    def _drop_if_idle(self, to: tuple[str, str, str], r: ReceiverLimit) -> None:
        if not r.queue and r.left == r.capacity:      # as good as new, so it need not be remembered
            self._receivers.pop(to, None)
        elif not r.queue and r.refill:                # look again when it is full, to forget it then
            heapq.heappush(self._look, (r.ready_at(r.capacity), to))

    def _look_at_receivers(self) -> None:
        """Payments whose receiver's limit has room again move on to the lanes, oldest first over all receivers."""
        due = set()
        while self._look and self._look[0][0] <= self.now:
            due.add(heapq.heappop(self._look)[1])
        work = []
        for to in due:
            r = self._receivers.get(to)
            if r is None:
                continue
            r.advance(self.now)
            if r.queue:
                work.append((r.queue[0][0], to))
            else:
                self._drop_if_idle(to, r)
        heapq.heapify(work)
        while work:
            _, to = heapq.heappop(work)
            r = self._receivers[to]
            _, d, u = r.queue[0]
            if d.at_receiver and self.now > d.order.valid_until:
                self._finish(d, Status.EXPIRED, "past its valid-until time")
            if not d.at_receiver:                     # it left another way
                r.queue.popleft()
            elif u > r.capacity:                      # the limit was lowered while it waited
                r.queue.popleft()
                d.at_receiver = False
                self._ask(d)
            elif r.take(u):
                r.queue.popleft()
                d.at_receiver, d.held = False, u
                self._join(d, u)
            else:
                self._look_later(to, r)
                continue
            if r.queue:
                heapq.heappush(work, (r.queue[0][0], to))
            else:
                self._drop_if_idle(to, r)

    def _join(self, d: Decision, u: int) -> None:
        bank = d.order.payer_bank
        if d.signed:
            # Accounts take turns by amount (start-time fair queueing): an account that asks for a lot waits behind those that ask for little.
            who = (bank, d.order.payer)
            start = max(self._turn[bank], self._account_turn.get(who, 0))
            self._account_turn[who] = start + u
            self._count += 1
            heapq.heappush(self._lanes[bank][SIGNED], (start, self._count, d))
        else:
            self._lanes[bank][UNSIGNED].append(d)

    def _pump(self, bank: str) -> None:
        a = self.allowances[bank]
        a.advance(self.now)
        for lane in (SIGNED, UNSIGNED):
            q = self._lanes[bank][lane]
            while q:
                d = q[0][2] if lane == SIGNED else q[0]
                u, again = 0, False
                if d.status is Status.WAITING:
                    if self.now > d.order.valid_until:
                        self._finish(d, Status.EXPIRED, "past its valid-until time")
                    else:
                        u = self._unvouched(d)
                        if u > self.large[bank]:      # the payer's vouched money went elsewhere while this one waited
                            self._give_back(d)
                            self._ask(d)
                        elif bank in self.receiver_limit and u > d.held:      # the same, but small: ask its receiver's limit again
                            again = True
                        elif u and not a.draw(lane, u):
                            break
                if lane == SIGNED:
                    self._turn[bank] = max(self._turn[bank], heapq.heappop(q)[0])
                else:
                    q.popleft()
                if again:
                    self._give_back(d)
                    self._to_receiver(d, u)
                elif d.status is Status.WAITING:
                    self._release(d, u)
                    self._settle()

    def _release(self, d: Decision, u: int) -> None:
        o = d.order
        v = o.amount - u
        if v:
            self._spend((o.payer_bank, o.payer), v)
        d.vouched, d.unvouched = v, u
        self._give_back(d, u)
        self._finish(d, Status.RELEASED, "")
        if o.payee_bank in self.allowances:
            self._credit((o.payee_bank, o.payee), o.amount, 0)      # real settlement money arrives with it

    def _settle(self) -> None:
        """New vouched money may cover signed payments its owner already has waiting, oldest first.

        A loop, not recursion: one release can set off a long chain. It stops at the first payment that is
        still not covered, so an account with a huge queue cannot slow the gate down.
        """
        while self._fresh:
            who = self._fresh.popleft()
            q = self._signed_waiting.get(who)
            while q:
                d = q[0]
                if d.status not in (Status.WAITING, Status.NEEDS_APPROVAL):
                    q.popleft()
                elif self.now <= d.order.valid_until and self._unvouched(d) == 0:
                    q.popleft()
                    self._release(d, 0)
                else:
                    break
            if q is not None and not q:
                self._signed_waiting.pop(who, None)

    def _give_back(self, d: Decision, used: int = 0) -> None:
        """What a payment held of its receiver's limit and did not use."""
        spare, d.held = d.held - used, 0
        if spare > 0:
            to = (d.order.payer_bank, d.order.payee_bank, d.order.payee)
            r = self._receiver(to)
            r.give_back(spare)
            if r.queue:
                heapq.heappush(self._look, (self.now, to))
            else:
                self._drop_if_idle(to, r)

    def _finish(self, d: Decision, status: Status, reason: str) -> None:
        self._give_back(d)
        if d.at_receiver:
            d.at_receiver = False
            heapq.heappush(self._look, (self.now, (d.order.payer_bank, d.order.payee_bank, d.order.payee)))
        if d.status is Status.NEEDS_APPROVAL:
            bank = d.order.payer_bank
            for slot in ((bank, d.order.payer), (bank, SIGNED)) if d.signed else ((bank, UNSIGNED),):
                self._open[slot] -= 1
        d.status, d.reason, d.decided = status, reason, self.now
        self._note(status.value, f"{d.order.digest()} v={d.vouched} u={d.unvouched}")

    def _note(self, kind: str, text: str) -> None:
        """Each log line is chained to the one before, so a changed or missing line shows."""
        self._head = hashlib.sha256(self._head + f"{self.now}|{kind}|{text}".encode()).digest()
        self.log.append((self.now, kind, text))

    @property
    def log_head(self) -> str:
        return self._head.hex()

    def log_is_intact(self, head: str) -> bool:
        h = b"\0" * 32
        for t, kind, text in self.log:
            h = hashlib.sha256(h + f"{t}|{kind}|{text}".encode()).digest()
        return h.hex() == head
