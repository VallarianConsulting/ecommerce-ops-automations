from ops_automation.outcomes import NO_MATCH, NOT_READ
from ops_automation.stock_sync import build_patch


def test_an_absent_record_is_not_a_zero():
    code, line = build_patch(None, {"SKU-7": 4})
    assert code == NOT_READ and "that is not a zero" in line
    # the same function, asked about a real zero: a different fact, a different answer
    code_zero, line_zero = build_patch({"sku": "SKU-7", "count": 0}, {"SKU-7": 4})
    assert code_zero == 0 and "SKU-7: 4 -> 0" in line_zero
    assert code_zero != code


def test_a_non_number_count_is_not_read_not_zero():
    code, line = build_patch({"sku": "SKU-8", "count": None}, {"SKU-8": 2})
    assert code == NOT_READ and "gave None" in line


def test_negative_is_refused_and_named():
    code, line = build_patch({"sku": "SKU-9", "count": -3}, {"SKU-9": 1})
    assert code == NO_MATCH and "-3" in line


def test_control_a_matching_count_changes_nothing():
    code, line = build_patch({"sku": "SKU-1", "count": 6}, {"SKU-1": 6})
    assert code == 0 and "NO CHANGE" in line


def test_patch_names_the_field_the_old_value_and_the_new_value():
    code, line = build_patch({"sku": "SKU-2", "count": 12}, {"SKU-2": 5})
    assert code == 0 and "SKU-2: 5 -> 12" in line


def test_a_sku_that_was_never_listed_is_not_silently_added():
    code, line = build_patch({"sku": "SKU-3", "count": 2}, {})
    assert code == 0 and "NEW" in line and "confirms" in line
