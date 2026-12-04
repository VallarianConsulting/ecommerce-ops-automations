from datetime import datetime, timezone

from ops_automation.order_reconcile import reconcile
from ops_automation.outcomes import CONFIRMED, NOT_READ

AS_OF = datetime(2026, 3, 1, tzinfo=timezone.utc)


def test_partial_is_not_reported_as_matched():
    orders = [{"id": "O-1", "placed_at": AS_OF, "lines": [{"sku": "A"}, {"sku": "B"}]}]
    ful = [{"id": "F-1", "order_id": "O-1", "lines": ["A"]}]
    code, out = reconcile(orders, ful, 7, AS_OF)
    assert "partial=1" in out and "PARTIAL" in out
    assert "matched=0" in out


def test_orphan_duplicate_and_stale_are_all_named():
    orders = [{"id": "O-2", "placed_at": datetime(2026, 2, 1, tzinfo=timezone.utc), "lines": [{"sku": "A"}]}]
    ful = [{"id": "F-2", "order_id": "O-9", "lines": ["A"]},
           {"id": "F-3", "order_id": "O-2", "lines": ["A"]},
           {"id": "F-4", "order_id": "O-2", "lines": ["A"]}]
    code, out = reconcile(orders, ful, 7, AS_OF)
    assert "orphan=1" in out and "duplicate=2" in out and "stale=1" in out
    assert "O-9" in out and "F-2" in out


def test_control_a_clean_set_reports_nothing():
    orders = [{"id": "O-3", "placed_at": AS_OF, "lines": [{"sku": "A"}]}]
    ful = [{"id": "F-5", "order_id": "O-3", "lines": ["A"]}]
    code, out = reconcile(orders, ful, 7, AS_OF)
    assert code == CONFIRMED and "matched=1" in out and "nothing to report" in out


def test_unreadable_input_is_not_read_not_empty():
    code, out = reconcile(None, [], 7, AS_OF)
    assert code == NOT_READ and "could not read: orders" in out
