from ops_automation.outcomes import CONFIRMED, NO_MATCH, NOT_READ, CODE_NAME, describe, worst


def test_the_two_facts_do_not_share_a_code():
    assert NO_MATCH != NOT_READ
    assert CONFIRMED == 0
    assert CODE_NAME[NOT_READ] != CODE_NAME[NO_MATCH]


def test_a_run_that_could_not_look_is_never_reported_as_clean():
    assert worst([CONFIRMED, NOT_READ]) == NOT_READ
    assert worst([CONFIRMED, NO_MATCH]) == NO_MATCH
    assert worst([CONFIRMED]) == CONFIRMED


def test_every_answer_names_what_it_looked_for_and_what_it_saw():
    line = describe(NOT_READ, "the count for SKU-7", "the source returned no record")
    assert "SKU-7" in line and "no record" in line and "NOT READ" in line


def test_an_unknown_code_is_reported_as_unknown_not_as_a_silent_zero():
    assert "UNKNOWN CODE" in describe(7, "nothing", "nothing")
