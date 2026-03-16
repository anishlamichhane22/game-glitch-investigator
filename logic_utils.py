def get_range_for_difficulty(difficulty: str):
    """Return (low, high) inclusive range for the given difficulty."""
    if difficulty == "Easy":
        return 1, 20
    if difficulty == "Normal":
        return 1, 100
    if difficulty == "Hard":
        return 1, 500   # FIX: was 1-50 (easier than Normal); Hard should be wider
    return 1, 100


def parse_guess(raw: str):
    """Parse a raw string input into an integer guess.

    Returns (ok: bool, value: int | None, error: str | None).
    """
    if raw is None or raw == "":
        return False, None, "Enter a guess."
    try:
        value = int(float(raw)) if "." in raw else int(raw)
    except Exception:
        return False, None, "That is not a number."
    return True, value, None


def check_guess(guess: int, secret: int):
    """Compare guess to secret and return (outcome, message).

    outcome is one of: "Win", "Too High", "Too Low"
    """
    if guess == secret:
        return "Win", "🎉 Correct!"
    if guess > secret:
        return "Too High", "📉 Go LOWER!"    # FIX: was "📈 Go HIGHER!" — inverted
    return "Too Low", "📈 Go HIGHER!"         # FIX: was "📉 Go LOWER!"  — inverted


def update_score(current_score: int, outcome: str, attempt_number: int):
    """Update and return the new score based on the outcome."""
    if outcome == "Win":
        points = max(10, 100 - 10 * attempt_number)
        return current_score + points
    return current_score - 5
