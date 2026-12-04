"""Watch unit cost against a threshold without crying wolf.

The parts that are not obvious:
- One reading is not a trend. A single sample over the line is a measurement, not an alarm: it may be a
  rounding artefact, a re-quoted supplier, or a bad parse. An alarm needs the same reading twice.
- A missing reading is NOT_READ. Treating it as zero makes a dropped file look like a cost improvement,
  which is the most dangerous kind of quiet.
- The tool carries its own controls: one reading that must fire and one that must not. A zero count
  means nothing until the positive control has fired in the same run.
"""

from .outcomes import CONFIRMED, NOT_READ, describe


def is_over(reading, threshold):
    cost = reading.get("unit_cost")
    return isinstance(cost, (int, float)) and cost > threshold


def watch(readings, threshold, control_positive, control_negative):
    if not readings:
        return NOT_READ, describe(NOT_READ, "at least one reading", "the file was empty")

    pos_ok = len(control_positive) >= 2 and all(is_over(r, threshold) for r in control_positive[-2:])
    neg_ok = not (len(control_negative) >= 2 and all(is_over(r, threshold) for r in control_negative[-2:]))
    if not pos_ok or not neg_ok:
        return NOT_READ, describe(NOT_READ, "both controls to behave",
                                  "positive fired=" + str(pos_ok) + ", negative stayed quiet=" + str(neg_ok)
                                  + " - every count below is UNTRUSTED")

    out = []
    alarms = 0
    for i, r in enumerate(readings):
        if not isinstance(r.get("unit_cost"), (int, float)):
            out.append("SKIPPED " + str(r.get("period")) + ": no number, not zero")
            continue
        if is_over(r, threshold):
            prior = readings[i - 1] if i else None
            if prior and is_over(prior, threshold):
                alarms += 1
                out.append("ALARM " + str(r.get("period")) + ": " + str(r.get("unit_cost"))
                           + " over " + str(threshold) + ", second reading in a row")
            else:
                out.append("SINGLE OBSERVATION " + str(r.get("period")) + ": " + str(r.get("unit_cost"))
                           + " over " + str(threshold) + ", not an alarm")
    return CONFIRMED, ("controls: positive fired, negative quiet\n" + "\n".join(out)
                       + "\ncounted alarms=" + str(alarms))
