"""The CLI's exit code must name the weakest fact it printed. A report that says NOT READ and exits 0
is the same defect this repo exists to prevent, moved into the process itself.

The fixtures are written to a temp directory; nothing here touches the network or the real data folder.
"""
import json
import os

import run
from ops_automation.outcomes import CONFIRMED, NO_MATCH, NOT_READ


def write(tmp, name, value):
    path = os.path.join(str(tmp), name)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(value, fh)


def base(tmp, monkeypatch):
    monkeypatch.setenv("AS_OF", "2026-03-01T00:00:00Z")
    monkeypatch.setenv("REFUND_DAYS_AFTER_DELIVERY", "30")
    monkeypatch.setenv("REFUND_DAYS_AFTER_REFUSAL", "14")
    monkeypatch.setenv("MIN_AMOUNT_FOR_MANUAL_REVIEW", "120")
    monkeypatch.setenv("STALE_DAYS", "7")
    monkeypatch.setenv("COST_THRESHOLD", "4.50")
    write(tmp, "order.json", {"id": "O-1", "amount": 50.0, "lines": [{"sku": "S1", "status": "refused"}]})
    write(tmp, "tracking.json", {"kind": "refusal", "event_at": "2026-02-25T00:00:00Z"})
    write(tmp, "source.json", {"sku": "SKU-1", "count": 3})
    write(tmp, "listing.json", {"SKU-1": 5})
    write(tmp, "orders.json", [{"id": "O-2", "placed_at": "2026-02-25T00:00:00Z", "lines": [{"sku": "A"}]}])
    write(tmp, "fulfilments.json", [{"id": "F-1", "order_id": "O-2", "lines": ["A"]}])
    write(tmp, "readings.json", [{"period": "p1", "unit_cost": 4.4}, {"period": "p2", "unit_cost": 4.2}])
    write(tmp, "control_positive.json", [{"period": "c1", "unit_cost": 5.0}, {"period": "c2", "unit_cost": 5.5}])
    write(tmp, "control_negative.json", [{"period": "c3", "unit_cost": 4.4}, {"period": "c4", "unit_cost": 4.1}])


def test_control_every_fact_present_exits_zero(tmp_path, monkeypatch, capsys):
    base(tmp_path, monkeypatch)
    code = run.main(["run.py", str(tmp_path)])
    out = capsys.readouterr().out
    assert code == CONFIRMED
    assert "REFUND" in out and "SKU-1: 5 -> 3" in out


def test_a_refused_fact_exits_two(tmp_path, monkeypatch, capsys):
    base(tmp_path, monkeypatch)
    write(tmp_path, "orders.json", [{"id": "O-3", "placed_at": "2026-02-25T00:00:00Z", "lines": [{"sku": "B"}]}])
    write(tmp_path, "fulfilments.json", [{"id": "F-2", "order_id": "O-9", "lines": ["B"]}])
    code = run.main(["run.py", str(tmp_path)])
    out = capsys.readouterr().out
    assert code == NO_MATCH and "ORPHAN" in out


def test_an_unmeasurable_fact_exits_three_even_when_another_fact_is_clean(tmp_path, monkeypatch, capsys):
    base(tmp_path, monkeypatch)
    os.remove(os.path.join(str(tmp_path), "tracking.json"))  # a missing file is not "nothing to refund"
    code = run.main(["run.py", str(tmp_path)])
    out = capsys.readouterr().out
    assert code == NOT_READ and "nothing is claimed" in out
    assert "REFUND" not in out.split("\n")[0]  # the refund line is the absence, not a decision


def test_the_weakest_fact_wins_when_both_are_present(tmp_path, monkeypatch, capsys):
    base(tmp_path, monkeypatch)
    write(tmp_path, "orders.json", [{"id": "O-4", "placed_at": "2026-02-25T00:00:00Z", "lines": [{"sku": "B"}]}])
    write(tmp_path, "fulfilments.json", [{"id": "F-3", "order_id": "O-9", "lines": ["B"]}])
    os.remove(os.path.join(str(tmp_path), "source.json"))
    code = run.main(["run.py", str(tmp_path)])
    out = capsys.readouterr().out
    assert code == NOT_READ and "that is not a zero" in out and "ORPHAN" in out
    assert code != NO_MATCH


def test_no_arguments_is_not_read_not_zero(tmp_path, monkeypatch):
    assert run.main(["run.py"]) == NOT_READ
