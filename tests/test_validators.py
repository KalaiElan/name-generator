from app.validators.common import validate_candidate, validate_candidates


def test_hard_constraints_pass():
    constraints = {
        "max_words": 2,
        "max_characters": 14,
        "starts_with": "S",
        "ends_with": None,
        "must_include": [],
        "excluded_words": ["global"],
    }
    assert validate_candidate("Silver Foxes", constraints) == []


def test_hard_constraints_report_all_relevant_failures():
    constraints = {
        "max_words": 1,
        "max_characters": 8,
        "starts_with": "A",
        "ends_with": "Labs",
        "must_include": ["cloud"],
        "excluded_words": ["tech"],
    }
    problems = validate_candidate("Tech Titans", constraints)
    assert any("word limit" in item for item in problems)
    assert any("start" in item for item in problems)
    assert any("end" in item for item in problems)
    assert any("required" in item for item in problems)
    assert any("excluded" in item for item in problems)


def test_batch_duplicate_and_count_checks():
    request = {"count": 3, "constraints": {}}
    issues = validate_candidates([{"name": "Nova"}, {"name": "nova"}], request)
    assert any("2 candidates" in item for item in issues)
    assert any("duplicate" in item for item in issues)


def test_combining_marks_in_indic_scripts_are_allowed():
    assert validate_candidate("தமிழினி", {}) == []
    assert validate_candidate("Nova!", {}) == ["Contains unsupported symbols."]
