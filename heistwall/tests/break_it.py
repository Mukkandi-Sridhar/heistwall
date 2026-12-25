"""Breaks the library on purpose, one rule at a time, and checks that the tests notice. Run: python tests/break_it.py"""
import os, pathlib, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
ROOT = pathlib.Path(__file__).resolve().parent.parent
B = [("gate.py", *x) for x in [
 ("        self.vouched[who] -= amount\n", "", "vouched money is not used up"),
 ("self._credit((o.payee_bank, o.payee), moved, old, moved=True)", "self._credit((o.payee_bank, o.payee), o.amount, old, moved=True)", "inside transfer creates money"),
 ("self._credit((o.payee_bank, o.payee), moved, old, moved=True)", "self._credit((o.payee_bank, o.payee), moved, 0, moved=True)", "moving old money makes it new"),
 ("self._trusted_from[who] = self.now + self.key_wait", "pass", "no wait after a key change"),
 ("counts_from > self.now", "False", "reversible money counts at once"),
 ("self._old[who] = self.vouched[who]\n", "pass\n", "old money never goes out of date"),
 ("if any(self._open[slot] >= limit for slot, limit in limits.items()):", "if False:", "no limit on requests"),
 ("self._open[slot] -= 1", "pass", "closed requests still count"),
 ("self._account_turn[who] = start + u", "pass", "accounts do not take turns"),
 ("self._finish(d, Status.REJECTED, \"refused by the outside approver\")", "pass", "a refusal is ignored"),
 (" if d.signed else 0)", ")", "unsigned payments count as vouched"),
 ("elif u and not a.draw(lane, u):", "elif u and not a.draw(lane, 0):", "allowance is not charged"),
 ("self.vouched[who] = self._old[who] = 0", "pass", "new key keeps old money"),
 ("if slot in self._used:\n                return", "if False:\n                return", "repeats are accepted"),
 ("elif u > self.large[bank]:", "elif False:", "large payments skip approval"),
 ("verify(self.approver, signature, d.order.approval_message())", "True", "anyone can approve"),
 ("elif u and not a.draw(lane, u):", "elif u and not a.draw(1, u):", "one lane for all"),
 ("if self.now > order.valid_until:", "if False:", "expired orders accepted"),
 ("if now < self.now:", "if False:", "time may run backwards"),
 ("self._signed_waiting.pop(who, ()):", "():", "stolen-key orders survive"),
 ("moved_in = self.now // self.vouched_life if moved and self.vouched_life else None", "moved_in = None", "money gets younger while it waits"),
 ("(bank, SIGNED): self.open_signed}", "(bank, SIGNED): 10**9}", "fake accounts bury the approver"),
 ("if approved and not verify(self.approver, approval,", "if approved and not verify(self.approver, approval, b'') and False and (", "anyone can raise the refill"),
 ("o.amount, 0)      # real", "v, 0)      # real", "receiver is not credited in full"),
]] + [("allowance.py", *x) for x in [
 ("self.left[lane] = min(self.capacity[lane], self.left[lane] + spill[lane])", "self.left[lane] += spill[lane]", "allowance overfills"),
 ("spill[1 - lane] = max(0, add - room)", "spill[1 - lane] = add", "refill counted twice"),
 ("old * 105 // 100", "old * 300 // 100", "refill grows too fast"),
 ("self._approved[lane][h] * 125 // 100", "10**18", "refill can be trained for ever"),
 ("self._dust[lane] = divmod(self._dust[lane] + ", "self._dust[lane] = divmod(", "rounding loses money"),
]] + [("journal.py", *x) for x in [
 ("if head.decode() != self._next(body):", "if False:", "changed journal accepted"),
 ("self._file.truncate(good)", "pass", "half-written line kept"),
 ("\"set_refill\", ", "", "refill changes are forgotten at restart"),
 ("self._stuck = True ", "self._stuck = False ", "writing goes on after a failed write"),
 ("\"set_receiver\", ", "", "a receiver's own limit is forgotten at restart"),
]] + [("receivers.py", *x) for x in [
 ("self.left -= amount", "pass", "a receiver's limit is never used up"),
 ("self.left, self.dust = self.capacity, 0", "pass", "a receiver's limit overfills"),
 ("max(0, self.left + capacity - self.capacity)", "capacity", "a new limit starts full"),
 ("divmod(self.dust + self.refill", "divmod(2 * self.refill", "a receiver's limit refills twice as fast"),
 ("(-(short * HOUR_MS - self.dust) // self.refill)", "HOUR_MS * -9", "a waiting payment is looked at too late"),
]] + [("gate.py", *x) for x in [
 ("spare, d.held = d.held - used, 0", "spare, d.held = d.held, 0", "used receiver money is given back"),
 ("spare, d.held = d.held - used, 0", "spare, d.held = 0, 0", "unused receiver money is lost"),
 ("elif r.queue or not r.take(u):", "elif not r.take(u):", "a small payment pushes in at the receiver"),
 ("elif bank in self.receiver_limit and u > d.held:", "elif False:", "a payment leaves with more than it held"),
 ("elif u > r.capacity:                      #", "elif False:  #", "a lowered limit leaves payments stuck"),
 ("receiver_message(*to, capacity, refill, self.receiver_count[to])", "receiver_message(*to, capacity, refill, 0)", "an old receiver approval works again"),
 ("if not verify(self.approver, approval, receiver_message", "if False and not verify(self.approver, approval, receiver_message", "the bank sets its thieves' limits"),
 ("work.append((r.queue[0][0], to))", "work.append((0, to))", "receivers are not served oldest first"),
]] + [("orders.py", *x) for x in [
 ("text(self.payer_bank, self.payer, self.payee_bank, self.payee, self.number)", "pass", "7 and \"7\" pay twice"),
 ("self.payee_bank, self.payee,\n", "self.payee_bank, '',\n", "destination not signed"),
 ("out.append(len(raw).to_bytes(4, \"big\") + raw)", "out.append(raw)", "fields can slide"),
]]
only = sys.argv[1:]
B = [b for b in B if not only or b[3] in only]


def noticed(b):
    f, old, new, name = b
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t)
        for d in ("src", "tests"):
            shutil.copytree(ROOT / d, t / d, ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copy(ROOT / "pyproject.toml", t)
        p = t / "src/heistwall" / f
        p.write_text(p.read_text().replace(old, new, 1))
        r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider"], cwd=t, capture_output=True, text=True, timeout=1800)
        print("noticed" if r.returncode == 1 else f"MISSED ({r.returncode})", "-", name, flush=True)
        return r.returncode == 1


for f, old, new, name in B:
    assert old in (ROOT / "src/heistwall" / f).read_text(), name
with ThreadPoolExecutor(max(1, (os.cpu_count() or 2) - 1)) as pool:
    good = sum(pool.map(noticed, B))
print(f"{good} of {len(B)} noticed")
sys.exit(good < len(B))
