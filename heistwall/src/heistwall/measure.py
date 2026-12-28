"""How much of a bank's outgoing money could be vouched for? Reads payments, prints totals only. Nothing leaves this computer.

    python -m heistwall.measure payments.csv --warm-up-days 28

The file needs a header and these columns, sorted by time:
    time       ISO date and time, for example 2026-11-02T09:30:00
    account    any stable code; a scrambled one is fine
    direction  "in"  for settled money from another bank, "out" for money sent to another bank
    amount     for example 1250.00
    key        optional: 1 if the customer could sign with a key held outside the bank, otherwise 0

Without `key` the answer is the funded share: the best case, as if every customer had a key.
Leave cash, loans and transfers inside the bank out: the network cannot see them. Vouched money goes out of date as in the gate.
"""
from __future__ import annotations

import argparse
import csv
import sys
from collections import defaultdict
from datetime import datetime
from decimal import Decimal, InvalidOperation

DAY = 86400


def measure(rows, warm_up_days: int = 28, life_days: int = 45) -> dict:
    vouched, old, period = defaultdict(int), defaultdict(int), {}
    start = last = None
    sent = funded = vouchable = payments = 0
    has_key = None
    for line, row in enumerate(rows, 2):
        try:
            when = datetime.fromisoformat(row["time"])
            who, way = row["account"], row["direction"].strip().lower()
            exact = Decimal(row["amount"]) * 100
            amount = int(exact)
            if amount != exact or amount <= 0 or way not in ("in", "out"):
                raise ValueError
            if has_key is None:
                has_key = row.get("key") is not None
            key = row["key"].strip() == "1" if has_key else True
            if has_key and row["key"].strip() not in ("0", "1"):
                raise ValueError
            if last is not None and when < last:
                raise ValueError
        except (KeyError, AttributeError, TypeError, ValueError, InvalidOperation, OverflowError):
            raise ValueError(f"line {line}: need time (in order), account, direction in/out, a positive amount with at most two decimals, and key 0/1 if used") from None
        start, last = start or when, when
        day = (when - start).total_seconds() / DAY
        p = int(day // life_days)
        gone = p - period.get(who, p)
        if gone:                                             # the same rule as Gate._held
            vouched[who] = old[who] = vouched[who] - old[who] if gone == 1 else 0
        period[who] = p
        if way == "in":
            vouched[who] += amount
            continue
        covered = min(amount, vouched[who])
        old[who] -= min(covered, old[who])
        vouched[who] -= covered
        if day >= warm_up_days:
            payments += 1
            sent += amount
            funded += covered
            vouchable += covered if key else 0
    if not sent:
        raise ValueError("no outgoing payments after the warm-up; use more weeks or a shorter warm-up")
    out = {"payments counted": payments, "money sent": sent / 100, "funded share": funded / sent}
    if has_key:
        out["vouched share"] = vouchable / sent
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Share of outgoing money that could be vouched for. Prints totals only.")
    ap.add_argument("file")
    ap.add_argument("--warm-up-days", type=int, default=28, help="days used to fill accounts, not counted (default 28)")
    ap.add_argument("--life-days", type=int, default=45, help="as vouched_life in the gate (default 45)")
    a = ap.parse_args(argv)
    if a.life_days < 1 or a.warm_up_days < 0:
        ap.error("days must be positive")
    try:
        with open(a.file, newline="", encoding="utf-8-sig") as f:
            r = measure(csv.DictReader(f), a.warm_up_days, a.life_days)
    except (OSError, ValueError) as e:
        print(e, file=sys.stderr)
        return 1
    for k, v in r.items():
        print(f"{k:17} {v:.1%}" if "share" in k else f"{k:17} {v:,}")
    s = r.get("vouched share", r["funded share"])
    print("Under about 37% a plain limit is simpler and about as good." if s < .37 else "In our simulation this share gives a gain of roughly 1.5 times or more over a plain limit.")
    if "vouched share" not in r:
        print("Best case only: it assumes every customer has a key registered outside the bank.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
