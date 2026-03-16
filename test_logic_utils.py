import pytest
from logic_utils import check_guess, parse_guess, get_range_for_difficulty, update_score


# ── check_guess ───────────────────────────────────────────────────────────────

def test_correct_guess():
    outcome, msg = check_guess(42, 42)
    assert outcome == "Win"

def test_guess_too_high():
    outcome, msg = check_guess(80, 50)
    assert outcome == "Too High"

def test_guess_too_low():
    outcome, msg = check_guess(20, 50)
    assert outcome == "Too Low"

def test_hint_says_lower_when_guess_is_high():
    _, msg = check_guess(99, 1)
    assert "LOWER" in msg

def test_hint_says_higher_when_guess_is_low():
    _, msg = check_guess(1, 99)
    assert "HIGHER" in msg

def test_hints_not_inverted():
    # Regression: original bug had these backwards
    outcome_high, msg_high = check_guess(70, 30)
    outcome_low,  msg_low  = check_guess(30, 70)
    assert outcome_high == "Too High" and "LOWER"  in msg_high
    assert outcome_low  == "Too Low"  and "HIGHER" in msg_low


# ── parse_guess ───────────────────────────────────────────────────────────────

def test_parse_valid_integer():
    ok, val, err = parse_guess("42")
    assert ok is True and val == 42 and err is None

def test_parse_float_string_truncates():
    ok, val, err = parse_guess("7.9")
    assert ok is True and val == 7

def test_parse_empty_string():
    ok, val, err = parse_guess("")
    assert ok is False and val is None

def test_parse_none():
    ok, val, err = parse_guess(None)
    assert ok is False

def test_parse_non_numeric():
    ok, val, err = parse_guess("abc")
    assert ok is False and "number" in err.lower()


# ── get_range_for_difficulty ──────────────────────────────────────────────────

def test_easy_range():
    low, high = get_range_for_difficulty("Easy")
    assert low == 1 and high == 20

def test_normal_range():
    low, high = get_range_for_difficulty("Normal")
    assert low == 1 and high == 100

def test_hard_is_harder_than_normal():
    _, normal_high = get_range_for_difficulty("Normal")
    _, hard_high   = get_range_for_difficulty("Hard")
    assert hard_high > normal_high, "Hard should have a wider range than Normal"


# ── update_score ──────────────────────────────────────────────────────────────

def test_win_increases_score():
    assert update_score(0, "Win", 1) > 0

def test_wrong_guess_decreases_score():
    assert update_score(50, "Too High", 3) < 50
    assert update_score(50, "Too Low",  3) < 50

def test_win_score_decreases_with_more_attempts():
    early = update_score(0, "Win", 1)
    late  = update_score(0, "Win", 8)
    assert early >= late
