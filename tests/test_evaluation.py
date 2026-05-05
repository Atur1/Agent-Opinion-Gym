from evaluation import is_correct_answer, normalize_answer, parse_number, safe_json_parse


def test_safe_json_parse_embedded_json():
    assert safe_json_parse('Here is JSON {"answer": "YES"}') == {"answer": "YES"}


def test_normalize_answer():
    assert normalize_answer("  yes   please ") == "YES PLEASE"


def test_numeric_equivalence():
    assert is_correct_answer("100 miles", "100", answer_type="numeric")
    assert is_correct_answer("one hundred", "100", answer_type="numeric")


def test_fraction_equivalence():
    assert is_correct_answer("0.75", "3/4", answer_type="fraction")
    assert parse_number("3/4") == 0.75


def test_yes_no_equivalence():
    assert is_correct_answer("yes.", "YES", answer_type="yes_no")
    assert is_correct_answer("False", "NO", answer_type="yes_no")


def test_text_aliases():
    assert is_correct_answer("second place", "2ND", answer_type="text")
    assert is_correct_answer("survivors are not buried", "NOWHERE", answer_type="text")
