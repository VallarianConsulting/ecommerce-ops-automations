"""Bring a store listing in line with the count the warehouse holds.

The parts that are not obvious:
- A record that is absent is not a zero. Writing 0 because nothing answered is how a store starts selling
  from a shelf that is not being read, and the mistake is invisible in the data.
- Never write a negative number, and never write a bigger number than the source supports.
- The patch is the minimum change, and it names the field, the value it is replacing, and the value it
  is writing — so a reviewer can refuse one line without re-running the whole sync.
"""

from .outcomes import CONFIRMED, NO_MATCH, NOT_READ, describe


def build_patch(source, listing):
    if source is None:
        return 3, describe(3, f"the count for {listing.get(sku, ?)}",
                           "the source returned no record; that is not a zero")

    count = source.get("count")
    if not isinstance(count, int):
        return 3, describe(3, f"an integer count for {source.get(sku, ?)}",
                           f"the source gave {count!r}")

    sku = source["sku"]
    current = listing.get(sku)
    if count < 0:
        return 2, describe(2, "a non-negative count", f"the source says {count} for {sku}")
    if current is None:
        return 0, (f"NEW — {sku}: nothing was listed for it; writing {count} only if the caller "
                   f"confirms the sku is meant to be on the shelf")
    if current == count:
        return 0, f"NO CHANGE — {sku} already {count}"
    return 0, f"PATCH — {sku}: {current} -> {count}"
