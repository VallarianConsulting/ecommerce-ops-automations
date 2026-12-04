from ops_automation.outcomes import NO_MATCH, NOT_READ
from ops_automation.refunds import decide

POLICY = {"refund_days_after_delivery": 30, "refund_days_after_refusal": 14,
          "min_amount_for_manual_review": 120, "as_of": "2026-03-01T00:00:00Z"}
EVENT = "2026-02-10T00:00:00Z"  # 19 days before as_of: inside the delivery window, outside the refusal window


def order(lines, amount=50.0):
    return {"id": "O-1", "amount": amount, "lines": lines}


def test_the_same_event_answers_differently_under_the_two_windows():
    code_return, line_return = decide(order([{"sku": "S1", "status": "returned"}]),
                                      {"kind": "return", "event_at": EVENT}, POLICY)
    assert code_return == 0 and "REFUND" in line_return

    code_refusal, line_refusal = decide(order([{"sku": "S1", "status": "refused"}]),
                                        {"kind": "refusal", "event_at": EVENT}, POLICY)
    assert code_refusal == NO_MATCH and "19 days old" in line_refusal
    assert code_refusal != code_return


def test_already_refunded_names_why_it_did_nothing():
    code, line = decide(order([{"sku": "S1", "status": "refused"}]),
                        {"kind": "refusal", "event_at": "2026-02-20T00:00:00Z", "refunded": "2026-02-21"}, POLICY)
    assert code == 0 and "NO ACTION" in line and "already refunded" in line


def test_partial_return_refunds_the_share_not_the_whole_order():
    lines = [{"sku": "S1", "status": "delivered"}, {"sku": "S2", "status": "delivered"},
             {"sku": "S3", "status": "returned"}]
    code, line = decide(order(lines, 90.0), {"kind": "return", "event_at": "2026-02-25T00:00:00Z"}, POLICY)
    assert code == 0 and "PARTIAL" in line and "30.0" in line
    assert "whole-order refund would over-refund" in line


def test_missing_tracking_is_not_eligibility_it_is_not_read():
    code, line = decide({"id": "O-2", "amount": 10, "lines": []}, None, POLICY)
    assert code == NOT_READ and "nothing is claimed" in line
    assert code != NO_MATCH


def test_control_amount_over_the_auto_line_is_eligible_not_auto_approved():
    code, line = decide(order([{"sku": "S1", "status": "refused"}], 200.0),
                        {"kind": "refusal", "event_at": "2026-02-25T00:00:00Z"}, POLICY)
    assert code == 0 and "MANUAL REVIEW" in line


def test_control_an_in_window_refusal_is_a_refund():
    code, line = decide(order([{"sku": "S1", "status": "refused"}]),
                        {"kind": "refusal", "event_at": "2026-02-25T00:00:00Z"}, POLICY)
    assert code == 0 and "REFUND" in line
