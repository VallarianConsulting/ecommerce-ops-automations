# ecommerce-ops-automations

Four small operational checks an online store actually needs, written so that a fact and the inability to
measure a fact never answer with the same code.

That is the whole point of this repo. Every one of these checks runs on a schedule, and a schedule that
prints "no change" for both "I looked and there was nothing" and "I could not look" trains the operator to
stop reading the report. The exit codes are:

| code | meaning | what a caller can safely conclude |
|---|---|---|
| 0 | CONFIRMED | a record exists, it matches, and the state we needed is reached |
| 2 | NO MATCH | we looked, and there is nothing for what we asked for |
| 3 | NOT READ | we could not look, so nothing is claimed about what we could not see |

## What each check does

**`ops_automation/refunds.py`** — decides whether a refused or returned delivery is refundable, and says
which of three answers it gave: refund, partial refund (the share, not the whole order), or no action
because it was already refunded. A refusal at the door and a return after delivery have different windows;
one policy would refund orders the operator never agreed to refund.

**`ops_automation/stock_sync.py`** — compares the count the warehouse holds with the number on the store
listing and produces the minimum patch. It refuses to write a negative number, and it never treats an
absent record as a zero: that is how a store starts selling from a shelf nobody is reading. Every patch
names the field, the value it replaces, and the value it writes, so a reviewer can refuse one line without
re-running the whole sync.

**`ops_automation/order_reconcile.py`** — matches orders to fulfilment records and reports what does not
line up: partial (with the direction named, because a short shipment and an over-fulfilment need different
replies), orphan, duplicate, stale. Nothing is skipped because it is inconvenient, and the counts are
printed even when they are zero.

**`ops_automation/cost_watch.py`** — watches unit cost against a threshold. One reading over the line is a
measurement, not an alarm; an alarm needs the same reading twice. The check carries its own controls — one
reading that must fire and one that must not — and if either control fails, every count it prints is marked
UNTRUSTED. A missing reading is skipped and named, never read as a zero cost.

## Hard parts it handles

- Two facts that read the same in the data and mean different things (absent record vs a real zero;
  looked-and-found-nothing vs could-not-look; single observation vs a trend).
- Idempotency: a second call about an already-refunded order reports why it did nothing.
- Partial states: one line of three, or a record that covers a line nobody ordered.
- Dates from two shapes: tests pass `datetime`, data files hold ISO strings. Both are read the same way.
- Self-trust: no zero count means anything until the positive control has fired in the same run.

## Layout

```
ops_automation/   outcomes.py (the shared code contract) refunds.py stock_sync.py
                  order_reconcile.py cost_watch.py config.py
run.py            reads JSON files, prints what each check says, exits with the weakest fact it saw
data/             synthetic sample data, the only inputs the CLI reads
tests/            pytest, fixtures inline and synthetic, no network
conftest.py       puts the repo root on sys.path so a clean clone runs without an install step
```

## Run it

```
pip install -e .        # optional; the tests run without it
python3 -m pytest -q
python3 run.py data/    # prints each check's answer; the exit code names which fact fired
```

Every number that varies comes from the environment (see `.env.example`). Nothing here contacts a storefront
API, a database, or the network.

## Test results

```
$ python3 -m pytest -q
28 passed in 0.05s
```

Run from a clean clone on 2026-12-04. Every test asserts a decision, not a format: the two facts that must
not share a code, the partial that is not a whole order, the single observation that is not an alarm, the
control that must fire before any zero count means anything.

## What it is not

It is not a storefront integration. There is no payment provider, no shipping API, no queue and no database:
the inputs are files, and the interesting part is what the checks say about them and how they say it.

MIT licensed.
