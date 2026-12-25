"""Remember everything across a restart. Each input is on disk before the gate acts on it; starting again replays them in order."""
from __future__ import annotations

import hashlib
import inspect
import json
import os
import threading
from dataclasses import asdict

from .gate import Gate
from .orders import KeyChange, Order


class DamagedJournal(Exception):
    """The record is missing, cut in the middle or changed. A person must look before the gate runs again."""


class Journal:
    """Wraps a gate. `build` must create it exactly as it was created the first time."""

    CALLS = ("submit", "arrive", "register_key", "approve", "refuse", "take_back", "spent_elsewhere", "set_refill", "set_receiver", "tick")

    def __init__(self, path: str, build, new: bool = False, sync: bool = True):
        if new and os.path.exists(path):
            raise DamagedJournal("a journal is already there; refusing to start over it")
        if not new and not os.path.exists(path):
            raise DamagedJournal("no journal found; starting with a full allowance would hand a thief a second one")
        self.gate: Gate = build()
        self._head, self._sync, good, self._lock, self._stuck = "", sync, 0, threading.Lock(), False
        if not new:
            raw = open(path, "rb").read()
            for line in raw.splitlines(keepends=True):
                if not line.endswith(b"\n"):          # the machine stopped while writing the last line, so the gate never acted on it
                    break
                head, _, body = line[:-1].partition(b" ")
                if head.decode() != self._next(body):
                    raise DamagedJournal(f"line starting at byte {good} does not follow from the one before")
                self._head, good = head.decode(), good + len(line)
                name, args = json.loads(body)
                try:
                    getattr(self.gate, name)(*[self._read(a) for a in args])
                except (ValueError, TypeError):       # it was refused the first time too
                    pass
        self._file = open(path, "ab")
        if not new:
            self._file.truncate(good)

    def __getattr__(self, name):
        if name not in self.CALLS:
            return getattr(self.gate, name)

        def call(*given, **named):
            bound = inspect.signature(getattr(Gate, name)).bind(self.gate, *given, **named)
            bound.apply_defaults()
            args = bound.args[1:]
            body = json.dumps([name, [self._write(a) for a in args]], separators=(",", ":")).encode()
            with self._lock:
                if self._stuck:
                    raise DamagedJournal("an earlier write failed; start the gate again from its journal")
                self._stuck = True                    # until this line is safely down, nothing else may follow it
                self._head = self._next(body)
                self._file.write(self._head.encode() + b" " + body + b"\n")
                self._file.flush()
                if self._sync:
                    os.fsync(self._file.fileno())
                self._stuck = False
                return getattr(self.gate, name)(*args)
        return call

    def _next(self, body: bytes) -> str:
        return hashlib.sha256(self._head.encode() + body).hexdigest()

    @staticmethod
    def _write(a):
        if isinstance(a, bytes):
            return {"hex": a.hex()}
        if isinstance(a, Order):
            return {"order": asdict(a)}
        if isinstance(a, KeyChange):
            return {"key": {**asdict(a), "new_key": a.new_key.hex()}}
        return a

    @staticmethod
    def _read(a):
        if not isinstance(a, dict):
            return a
        if "hex" in a:
            return bytes.fromhex(a["hex"])
        if "order" in a:
            return Order(**a["order"])
        return KeyChange(**{**a["key"], "new_key": bytes.fromhex(a["key"]["new_key"])})
