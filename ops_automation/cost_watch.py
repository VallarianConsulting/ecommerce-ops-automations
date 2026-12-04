"""Watch unit cost against a threshold without crying wolf.

The parts that are not obvious:
- One reading is not a trend. A single sample over the line is a measurement, not an alarm: it may be a
  rounding artefact, a re-quoted supplier, or a bad parse. An alarm needs the same reading twice.
- A missing reading is NOT_READ. Treating it as zero makes a dropped file look like a cost improvement,
  which is the most dangerous kind of quiet.
- The tool carries its own controls: one reading that must fire and one that must not. A zero count
  means nothing until the positive control has fired in the same run.
"""

from .outcomes import CONFIRMED, NO_MATCH, NOT_READ, describe


def watch(readings, threshold, control_positive, control_negative):
    if not readings:
        return 3, describe(3, "at least one reading", "the file was empty")

    pos_ok = len(control_positive) >= 2 and all(r["unit_cost"] > threshold for r in control_positive[-2:])
    neg_ok = not (len(control_negative) >= 2 and all(r["unit_cost"] > threshold for r in control_negative[-2:]))
    if not pos_ok or not neg_ok:
        return 3, describe(3, "both controls to behave",
                           f"positive fired={pos_ok}, negative stayed quiet={neg_ok} — every count below is UNTRUSTED")

    fired = []
    skipped = []
    for i, r in enumerate(readings):
        if r.get("unit_cost") is None:
            skipped.append(f"SKIPPED {r.get(period)}: no number, not zero")
            continue
        if r["unit_cost"] > threshold:
            prior = readings[i - 1] if i else None
            if prior and prior.get("unit_cost") and prior["unit_cost"] > threshold:
                fired.append(f"ALARM {r[period]}: {r[unit_cost]} over {threshold}, second reading in a row")
            else:
                fired.append(f"SINGLE OBSERVATION {r[period]}: {r[unit_cost]} over {threshold}, not an alarm")
    return CONFIRMED, ("controls: positive fired, negative quiet\n" +
                       "\n".join(fired + skipped) + f"\ncounted alarms={len([f for f in fired if f.startswith(ALARM)])}")
