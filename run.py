#!/usr/bin/env python3
"""Read JSON files, run each check, print what each one says. The exit code names the weakest fact printed.

  0 CONFIRMED  every check reported a fact
  2 NO MATCH   a check looked and found nothing it could report
  3 NOT READ   a check could not look, so nothing is claimed about what it could not see

The rule that matters here: what the run prints and what it exits with must be the same fact. Every fact
goes into one list, the list is printed, and the exit is the weakest fact in that list. A check that cannot
look reports the absence instead of raising, because a crash does not name which fact was missing.

Nothing here touches the network: the inputs are files, and the tests call the same functions directly.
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
    except (OSError, json.JSONDecodeError):
        return None


def ask(name, call):
    try:
        code, line = call()
    except Exception as exc:
        code, line = (NOT_READ, name + ": cannot be answered (" + exc.__class__.__name__
                      + "); nothing is claimed about what it could not read")
    return name, code, line


def main(argv):
    if len(argv) < 2:
        print("usage: run.py <data-dir>  (order.json tracking.json source.json listing.json "
              "orders.json fulfilments.json readings.json control_positive.json control_negative.json)")
        return NOT_READ
    d = argv[1]
    p = policy()

    facts = [
        ask("refund", lambda: refunds.decide(load(d + "/order.json"), load(d + "/tracking.json"), p)),
        ask("stock", lambda: stock_sync.build_patch(load(d + "/source.json"), load(d + "/listing.json"))),
        ask("reconcile", lambda: order_reconcile.reconcile(load(d + "/orders.json"),
                                                           load(d + "/fulfilments.json"),
                                                           reconcile_settings()["stale_days"], p["as_of"])),
        ask("cost", lambda: cost_watch.watch(load(d + "/readings.json"), cost_settings()["threshold"],
                                            load(d + "/control_positive.json"),
                                            load(d + "/control_negative.json"))),
    ]

    for name, code, line in facts:
        print("[" + name + "] " + line)
    return worst([c for _, c, _ in facts])


if __name__ == "__main__":
    sys.exit(main(sys.argv))
