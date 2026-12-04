"""Every number that varies is read from the environment, not baked in.

The defaults are the values this operator uses; they are documented in .env.example so a second store can
run the same code with its own thresholds without editing a single file.
"""
import os


def policy():
    return {
        "refund_days_after_delivery": int(os.environ.get("REFUND_DAYS_AFTER_DELIVERY", "30")),
        "refund_days_after_refusal": int(os.environ.get("REFUND_DAYS_AFTER_REFUSAL", "14")),
        "min_amount_for_manual_review": float(os.environ.get("MIN_AMOUNT_FOR_MANUAL_REVIEW", "120")),
        "as_of": os.environ.get("AS_OF", "2026-01-01T00:00:00Z"),
    }


def reconcile_settings():
    return {"stale_days": int(os.environ.get("STALE_DAYS", "7"))}


def cost_settings():
    return {"threshold": float(os.environ.get("COST_THRESHOLD", "4.50"))}
