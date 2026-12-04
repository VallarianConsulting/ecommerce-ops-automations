"""Bring a store listing in line with the count the warehouse holds.

The parts that are not obvious:
- A record that is absent is not a zero. Writing 0 because nothing answered is how a store starts selling
  from a shelf that is not being read, and the mistake is invisible in the data.
- Never write a negative number, and never write a bigger number than the source supports.
- The patch is the minimum change, and it names the field, the value it is replacing, and the value it is
  writing - so a reviewer can refuse one line without re-running the whole sync.
"""

from .outcomes import CONFIRMED, NO_MATCH, NOT_READ, describe


def build_patch(source, listing):
    if source is None:
        sku = listing.get("sku", "?")
        return NOT_READ, describe(NOT_READ, "the count for " + str(sku),
                                  "the source returned no record; that is not a zero")

    sku = source.get("sku", "?")
    count = source.get("count")
    if not isinstance(count, int):
        return NOT_READ, describe(NOT_READ, "an integer count for " + str(sku),
                                  "the source gave " + repr(count))

    current = listing.get(sku)
    if count < 0:
        return NO_MATCH, describe(NO_MATCH, "a non-negative count", "the source says " + str(count)
                                  + " for " + str(sku))
    if current is None:
        return CONFIRMED, ("NEW - " + str(sku) + ": nothing was listed for it; writing " + str(count)
                           + " only if the caller confirms the sku is meant to be on the shelf")
    if current == count:
        return CONFIRMED, "NO CHANGE - " + str(sku) + " already " + str(count)
    return CONFIRMED, "PATCH - " + str(sku) + ": " + str(current) + " -> " + str(count)
