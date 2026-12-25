import pytest
from heistwall.measure import main, measure


def rows(*xs, key=False):
    names = ("time", "account", "direction", "amount", "key")
    return [dict(zip(names if key else names[:4], x)) for x in xs]


def test_worked_example_from_the_paper():
    r = measure(rows(("2026-01-01T09:00", "asha", "in", "30000"), ("2026-01-02T09:00", "asha", "out", "12000"), ("2026-01-03T09:00", "asha", "out", "20000")), warm_up_days=0)
    assert r["funded share"] == 30000 / 32000 and r["payments counted"] == 2


def test_warm_up_fills_accounts_but_is_not_counted():
    r = measure(rows(("2026-01-01", "a", "in", "10.50"), ("2026-01-02", "a", "out", "4"), ("2026-02-01", "a", "out", "6.50")))
    assert r["money sent"] == 6.5 and r["funded share"] == 1


def test_keys_lower_the_vouched_share():
    r = measure(rows(("2026-01-01", "a", "in", "10", "1"), ("2026-01-01", "b", "in", "10", "0"), ("2026-01-02", "a", "out", "10", "1"), ("2026-01-02", "b", "out", "10", "0"), key=True), warm_up_days=0)
    assert r["funded share"] == 1 and r["vouched share"] == .5


def test_old_money_goes_out_of_date():
    x = lambda d: measure(rows(("2026-01-01", "a", "in", "10"), (d, "a", "out", "10")), warm_up_days=0)["funded share"]
    assert x("2026-03-31") == 1 and x("2026-04-01") == 0            # day 89 and day 90


@pytest.mark.parametrize("bad", [("x", "a", "in", "1"), ("2026-01-01", "a", "up", "1"), ("2026-01-01", "a", "in", "-1"), ("2026-01-01", "a", "in", "1.234"), ("2026-01-01", "a", "in", "nan"), ("2025-01-01", "a", "in", "1")])
def test_bad_lines_are_named(bad):
    with pytest.raises(ValueError, match="line 3"):
        measure(rows(("2026-01-01", "a", "in", "1"), bad))


def test_command_prints_totals_and_no_account(tmp_path, capsys):
    f = tmp_path / "p.csv"
    f.write_text("time,account,direction,amount\n2026-01-01,secret-7,in,10\n2026-02-01,secret-7,out,20\n")
    assert main([str(f)]) == 0
    out = capsys.readouterr().out
    assert "50.0%" in out and "secret" not in out
