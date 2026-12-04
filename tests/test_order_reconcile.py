from datetime import datetime, timezone

from ops_automation.order_reconcile import reconcile
from ops_automation.outcomes import CONFIRMED, NO_MATCH, NOT_READ

AS_OF = datetime(2026, 3, 1, tzinfo=timezone.utc)


def test_partial_is_not_reported_as_matched():
    orders = [{"id": "O-1", "placed_at": AS_OF, "lines": [{"sku": "A"}, {"sku": "B"}]}]
    ful = [{"id": "F-1", "order_id": "O-1", "lines": ["A"]}]
    code, out = reconcile(orders, ful, 7, AS_OF)
    assert "partial=1" in out and "PARTIAL" in out
    assert "matched=0" in out


def test_orphan_duplicate_and_stale_are_all_named():
    orders = [
        {"id": "O-2", "placed_at": AS_OF, "lines": [{"sku": "A"}]},
        {"id": "O-3", "placed_at": datetime(2026, 2, 1, tzinfo=timezone.utc), "lines": [{"sku": "A"}]},
    ]
    ful = [{"id": "F-2", "order_id": "O-9", "lines": ["A"]},
           {"id": "F-3", "order_id": "O-2", "lines": ["A"]},
           {"id": "F-4", "order_id": "O-2", "lines": ["A"]}]
    code, out = reconcile(orders, ful, 7, AS_OF)
    assert "orphan=1" in out and "duplicate=2" in out and "stale=1" in out
    assert "O-9" in out and "F-2" in out and "O-3" in out
    assert code == NO_MATCH  # it looked, and found things that do not line up - not a run that could not look


def test_control_a_clean_set_reports_nothing():
    orders = [{"id": "O-4", "placed_at": AS_OF, "lines": [{"sku": "A"}]}]
    ful = [{"id": "F-5", "order_id": "O-4", "lines": ["A"]}]
    code, out = reconcile(orders, ful, 7, AS_OF)
    assert code == CONFIRMED and "matched=1" in out and "nothing to report" in out


def test_unreadable_input_is_not_read_not_empty():
    code, out = reconcile(None, [], 7, AS_OF)
    assert code == NOT_READ and "could not read: orders" in out
    assert out != reconcile([], [], 7, AS_OF)[1]


def test_iso_strings_from_a_data_file_are_read_as_dates():
    # A data file holds strings, a test holds datetimes. Both are the same fact; the check must read both.
    orders = [{"id": "O-6", "placed_at": "2026-02-01T00:00:00Z", "lines": [{"sku": "A"}]}]
    code, out = reconcile(orders, [], 7, "2026-03-01T00:00:00Z")
    assert code == NO_MATCH and "stale=1" in out and "28 days" in out


def test_a_row_missing_a_field_is_counted_not_skipped():
    # An order with no lines cannot be matched to a record that has one; that is a partial, not silence.
    orders = [{"id": "O-5", "placed_at": AS_OF, "lines": []}]
    ful = [{"id": "F-6", "order_id": "O-5", "lines": ["A"]}]
    code, out = reconcile(orders, ful, 7, AS_OF)
    assert "partial=1" in out and "O-5" in out and "never ordered" in out
