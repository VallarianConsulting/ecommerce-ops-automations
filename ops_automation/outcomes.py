"""The one rule these four checks share: two different facts must not answer with the same code.

A lookup that ran and found nothing is not the same fact as a lookup that could not run. Collapsing them
into one exit code is how an operator learns to distrust the report: "no record" and "cannot look" both
read as failure, and only one of them is a fact about the order.

  CONFIRMED = 0  the record exists, it matches, and the state we needed is reached
  NO_MATCH  = 2  we looked, and there is nothing for what we asked for
  NOT_READ  = 3  we could not look, so nothing is claimed about the thing we could not see
"""

CONFIRMED, NO_MATCH, NOT_READ = 0, 2, 3

CODE_NAME = {CONFIRMED: "CONFIRMED", NO_MATCH: "NO MATCH", NOT_READ: "NOT READ"}


def worst(states):
    """Report the weakest fact the run produced: a run that could not look cannot be reported as clean."""
    if NOT_READ in states:
        return NOT_READ
    if NO_MATCH in states:
        return NO_MATCH
    return CONFIRMED


def describe(code, looked_for, showed):
    """Every answer names what it looked for and what it actually saw. That is the part the next reader needs."""
    name = CODE_NAME.get(code, "UNKNOWN CODE")
    return f"{name} — looked for {looked_for}; the data showed: {showed}"
