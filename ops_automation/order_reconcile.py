"""Match orders to fulfilment records and say what does not line up.

The parts that are not obvious:
- Every row is counted. A record that matches nothing is an ORPHAN, two records for one order is a
  DUPLICATE, and an order past the window with no record is STALE. None of these may be skipped because
  they are inconvenient.
- A partial match is not a match. Reporting "matched" when three lines and two records line up is the
  kind of green that hides a short shipment.
- Unreadable input is NOT_READ. A reconciliation that could not read a file is not a reconciliation that
  found nothing to report.
"""

from datetime import datetime, timezone

from .outcomes import CONFIRMED, NO_MATCH, NOT_READ, describe


def _day(value):
    """Accepts what a test passes (a datetime) and what a data file holds (an ISO string). Same fact,
    two shapes - normalising here keeps the check itself one expression."""
    if isinstance(value, datetime):
        return value.astimezone(timezone.utc)
    return datetime.fromisoformat(value).astimezone(timezone.utc)


def reconcile(orders, fulfilments, stale_days, as_of):
    if orders is None or fulfilments is None:
        missing = [n for n, v in (("orders", orders), ("fulfilments", fulfilments)) if v is None]
        return NOT_READ, describe(NOT_READ, "both lists", "could not read: " + ", ".join(missing))

    by_order = {}
    for f in fulfilments:
        by_order.setdefault(f.get("order_id"), []).append(f)

    counts = {"matched": 0, "partial": 0, "orphan": 0, "duplicate": 0, "stale": 0}
    lines = []
    for o in orders:
        recs = by_order.get(o.get("id"), [])
        if not recs:
            age = (_day(as_of) - _day(o.get("placed_at") or as_of)).days
            if age > stale_days:
                counts["stale"] += 1
                lines.append("STALE - order " + str(o.get("id")) + ", " + str(age)
                             + " days, no fulfilment record")
            continue
        if len(recs) > 1:
            counts["duplicate"] += len(recs)
            ids = ", ".join(str(r.get("id")) for r in recs)
            lines.append("DUPLICATE - order " + str(o.get("id")) + " has " + str(len(recs))
                         + " records: " + ids)
        covered = {l for r in recs for l in r.get("lines", [])}
        wanted = {l.get("sku") for l in o.get("lines", [])}
        if wanted == covered:
            counts["matched"] += 1
        else:
            counts["partial"] += 1
            missing = sorted(wanted - covered)
            extra = sorted(covered - wanted)
            # Naming the direction is the point: a short shipment and an over-fulfilment need different
            # replies from the operator, and "partial" alone does not say which one happened.
            parts = []
            if missing:
                parts.append(str(missing) + " have no record")
            if extra:
                parts.append(str(extra) + " were fulfilled but never ordered")
            lines.append("PARTIAL - order " + str(o.get("id")) + ": " + "; ".join(parts))

    seen = {o.get("id") for o in orders}
    for f in fulfilments:
        if f.get("order_id") not in seen:
            counts["orphan"] += 1
            lines.append("ORPHAN - record " + str(f.get("id")) + " points at " + repr(f.get("order_id"))
                         + ", no such order")

    summary = ", ".join(k + "=" + str(v) for k, v in counts.items())
    code = NO_MATCH if lines else CONFIRMED
    return code, (summary + "\n" + "\n".join(lines)) if lines else (summary + " - nothing to report")
