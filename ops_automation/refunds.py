"""Refund decision for a refused or returned delivery.

The parts that are not obvious:
- A refusal at the door and a return after delivery are different facts with different windows. Reading
  them as one policy refunds orders the operator never agreed to refund.
- Already-refunded must not refund twice. The second call answers with the reason it did nothing, not
  with a silent success — a caller that cannot tell the two cannot tell a duplicate from a real refund.
- Partial fulfilment: refusing one line of three is not a whole-order refund.
- A missing tracking record is NOT_READ, never "not eligible". Eligibility is a claim about the order,
  and nothing was seen about the order.
"""

from datetime import datetime, timezone

from .outcomes import CONFIRMED, NO_MATCH, NOT_READ, describe


def _day(value):
    return datetime.fromisoformat(value).astimezone(timezone.utc)


def decide(order, tracking, policy):
    """policy: {"refund_days_after_delivery": int, "refund_days_after_refusal": int,
               "min_amount_for_manual_review": number}"""
    if not order or not tracking:
        return 3, describe(3, f"order {order.get(id, ?) if order else ?}",
                            "no tracking record was supplied, so nothing is claimed about this delivery")

    amount = order.get("amount", 0)
    lines = order.get("lines", [])
    delivered = [l for l in lines if l.get("status") == "delivered"]
    refused = [l for l in lines if l.get("status") == "refused"]
    returned = [l for l in lines if l.get("status") == "returned"]
    kind = tracking.get("kind")

    if kind not in ("refusal", "return"):
        return 2, describe(2, "a refusal or a return", f"the record says kind={kind!r}")

    if tracking.get("refunded"):
        return 0, (f"NO ACTION — order {order[id]} was already refunded "
                   f"({tracking[refunded]}); the decision is idempotent, the second call names why it did nothing")

    window = policy["refund_days_after_refusal"] if kind == "refusal" else policy["refund_days_after_delivery"]
    event_day = _day(tracking["event_at"])
    today = _day(policy["as_of"])
    age = (today - event_day).days
    if age > window:
        return 2, describe(2, f"a {kind} within {window} days", f"the {kind} is {age} days old")

    share = (len(refused) + len(returned)) / len(lines) if lines else 0
    if share < 1 and kind == "return":
        return 0, (f"PARTIAL — order {order[id]}: {len(returned)} of {len(lines)} lines, "
                   f"refund {round(amount * share, 2)}; a whole-order refund would over-refund")
    if amount >= policy["min_amount_for_manual_review"]:
        return 0, (f"MANUAL REVIEW — order {order[id]}, {amount} over the auto line "
                   f"({policy[min_amount_for_manual_review]}); eligible, not auto-approved")
    return 0, f"REFUND — order {order[id]}, {amount}, {kind} within {window} days"
