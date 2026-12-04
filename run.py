#!/usr/bin/env python3
"""Read JSON files, run each check, print what it says. Exit code names which fact fired.

  0 CONFIRMED  every check reported a fact
  2 NO MATCH   a check looked and found nothing it could report
  3 NOT READ   a check could not look, so nothing is claimed about what it could not see

Nothing here touches the network. The inputs are files; the tests use the same functions directly.
"""
import json
import sys

from ops_automation import cost_watch, order_reconcile, refunds, stock_sync
from ops_automation.config import cost_settings, policy, reconcile_settings
from ops_automation.outcomes import NOT_READ, worst


def load(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, json.JSONDecodeError) as e:
        return None


def main(argv):
    if len(argv) < 2:
        print("usage: run.py <data-dir>  (needs order.json, tracking.json, source.json, listing.json, readings.json)")
        return 3
    d = argv[1]
    states = []
    for name, call in (
        ("refund", lambda: refunds.decide(load(f"{d}/order.json"), load(f"{d}/tracking.json"), policy())),
        ("stock", lambda: stock_sync.build_patch(load(f"{d}/source.json"), load(f"{d}/listing.json"))),
        ("reconcile", lambda: order_reconcile.reconcile(load(f"{d}/orders.json"), load(f"{d}/fulfilments.json"),
                                                        reconcile_settings()["stale_days"], policy()["as_of"])),
        ("cost", lambda: cost_watch.watch(load(f"{d}/readings.json"), cost_settings()["threshold"],
                                          load(f"{d}/control_positive.json"), load(f"{d}/control_negative.json"))),
    ):
        try:
            code, line = call()
        except Exception as e:
            code, line = NOT_READ, f"{name}: could not run ({e.__class__.__name__}); nothing is claimed"
        states.append(code)
        print(f"[{name}] {line}")
    return worst(states)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
