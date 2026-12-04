"""Refund decision for a refused or returned delivery.

The parts that are not obvious:
- A refusal at the door and a return after delivery are different facts with different windows. Reading
  them as one policy refunds orders the operator never agreed to refund.
- Already-refunded must not refund twice. The second call answers with the reason it did nothing, not
  with a silent success - a caller that cannot tell the two cannot tell a duplicate from a real refund.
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
               "min_amount_for_manual_review": number, "as_of": ISO date}"""
    if not order or not tracking:
        looked = "order " + (order.get("id") or "?")
        return NOT_READ, describe(NOT_READ, looked,
                                  "no tracking record was supplied, so nothing is claimed about this delivery")

    amount = order.get("amount", 0)
    lines = order.get("lines", [])
    returned = [l for l in lines if l.get("status") == "returned"]
    refused = [l for l in lines if l.get("status") == "refused"]
    kind = tracking.get("kind")

    if kind not in ("refusal", "return"):
        return NO_MATCH, describe(NO_MATCH, "a refusal or a return", "the record says kind=" + repr(kind))

    if tracking.get("refunded"):
        return CONFIRMED, ("NO ACTION - order " + str(order.get("id")) + " was already refunded ("
                           + str(tracking["refunded"]) + "); the decision is idempotent, the second call "
                           "names why it did nothing")

    window = policy["refund_days_after_refusal"] if kind == "refusal" else policy["refund_days_after_delivery"]
    age = (_day(policy["as_of"]) - _day(tracking["event_at"])).days
    if age > window:
        return NO_MATCH, describe(NO_MATCH, "a " + kind + " within " + str(window) + " days",
                                  "the " + kind + " is " + str(age) + " days old")

    share = (len(returned) + len(refused)) / len(lines) if lines else 0
    if share < 1 and kind == "return":
        return CONFIRMED, ("PARTIAL - order " + str(order.get("id")) + ": " + str(len(returned))
                           + " of " + str(len(lines)) + " lines, refund " + str(round(amount * share, 2))
                           + "; a whole-order refund would over-refund")
    if amount >= policy["min_amount_for_manual_review"]:
        return CONFIRMED, ("MANUAL REVIEW - order " + str(order.get("id")) + ", " + str(amount)
                           + " over the auto line (" + str(policy["min_amount_for_manual_review"])
                           + "); eligible, not auto-approved")
    return CONFIRMED, ("REFUND - order " + str(order.get("id")) + ", " + str(amount)
                       + ", " + kind + " within " + str(window) + " days")
