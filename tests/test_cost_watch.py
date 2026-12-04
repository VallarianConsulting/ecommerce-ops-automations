from ops_automation.cost_watch import watch
from ops_automation.outcomes import CONFIRMED, NOT_READ

THRESHOLD = 4.50
POS = [{"period": "p1", "unit_cost": 5.1}, {"period": "p2", "unit_cost": 5.4}]
NEG = [{"period": "p1", "unit_cost": 4.4}, {"period": "p2", "unit_cost": 4.2}]


def test_one_reading_over_the_line_is_not_an_alarm():
    code, out = watch([{"period": "p0", "unit_cost": 4.4}, {"period": "p1", "unit_cost": 5.2}],
                      THRESHOLD, POS, NEG)
    assert code == CONFIRMED and "SINGLE OBSERVATION" in out and "counted alarms=0" in out


def test_control_the_second_reading_in_a_row_is_an_alarm():
    code, out = watch(POS, THRESHOLD, POS, NEG)
    assert code == CONFIRMED and "ALARM p2" in out and "counted alarms=1" in out


def test_a_missing_number_is_skipped_and_named_not_read_as_zero():
    code, out = watch([{"period": "p1", "unit_cost": 4.4}, {"period": "p2", "unit_cost": None}],
                      THRESHOLD, POS, NEG)
    assert code == CONFIRMED and "SKIPPED p2" in out and "not zero" in out


def test_a_control_that_did_not_fire_makes_every_count_untrusted():
    code, out = watch(POS, THRESHOLD, POS, [POS[0]])
    assert code == NOT_READ and "UNTRUSTED" in out
    assert "counted alarms" not in out


def test_control_the_negative_control_stays_quiet():
    code, out = watch(NEG, THRESHOLD, POS, NEG)
    assert code == CONFIRMED and "positive fired, negative quiet" in out and "counted alarms=0" in out


def test_control_empty_readings_is_not_read_not_clean():
    code, out = watch([], THRESHOLD, POS, NEG)
    assert code == NOT_READ and "file was empty" in out
