# 🎮 Game Glitch Investigator: The Impossible Guesser

## 🚨 The Situation

You asked an AI to build a simple "Number Guessing Game" using Streamlit.
It wrote the code, ran away, and now the game is unplayable.

- You can't win.
- The hints lie to you.
- The secret number seems to have commitment issues.

## 🛠️ Setup

1. Install dependencies: `pip install -r requirements.txt`
2. Run the app: `python -m streamlit run app.py`
3. Run tests: `pytest`

---

## 📝 Document Your Experience

### Game Purpose
A number guessing game where the player tries to guess a randomly chosen secret number within a limited number of attempts. The game gives "Higher" or "Lower" hints after each guess and tracks a score based on how quickly you find the number.

### Bugs Found

| # | Bug | Where |
|---|-----|--------|
| 1 | **Inverted hints** — guessing too high said "Go HIGHER!", guessing too low said "Go LOWER!" | `check_guess()` |
| 2 | **Type confusion** — on every even attempt, the secret was cast to a `str`, making `int` vs `string` comparison fail silently (impossible to win on those turns) | `app.py` line 158 |
| 3 | **New Game didn't reset `status` or `history`** — game stayed permanently "lost"/"won" after ending | `app.py` line 134 |
| 4 | **Hard difficulty range was 1–50** — actually easier than Normal (1–100); should be a wider range | `get_range_for_difficulty()` |
| 5 | **Attempts initialised to 1** instead of 0, causing an off-by-one in the attempts counter | `app.py` line 96 |
| 6 | **Info message hardcoded "1 and 100"** regardless of selected difficulty | `app.py` line 110 |
| 7 | **New Game used hardcoded `1, 100`** instead of the selected difficulty range | `app.py` line 136 |

### Fixes Applied

- **Inverted hints**: Swapped the return values — `guess > secret` now returns "Go LOWER!", `guess < secret` returns "Go HIGHER!"
- **Type confusion**: Removed the `str()` cast; always compare `int` vs `int`
- **New Game reset**: Added `st.session_state.status = "playing"` and `st.session_state.history = []` to the New Game handler
- **Hard range**: Changed Hard to `1–500` so it is genuinely harder than Normal
- **Off-by-one**: Changed attempts init from `1` to `0`
- **Hardcoded range text**: Replaced `"1 and 100"` with `f"{low} and {high}"`
- **Refactored logic**: Moved `check_guess`, `parse_guess`, `get_range_for_difficulty`, and `update_score` into `logic_utils.py`
- **Tests**: Added 17 pytest tests in `test_logic_utils.py` covering all logic functions — all pass

---

## 📸 Demo

### Fixed Winning Game
![Fixed winning game](demo_win.png)

---

## 🚀 Stretch Features — Challenge 4: Enhanced Game UI

### What was added
- **Stat cards** — Attempts Left, Score, and Difficulty shown as styled dashboard boxes
- **Narrowing range bar** — A visual gradient bar that shrinks as guesses close in on the answer
- **Coloured guess history** — Each past guess shown as a badge: 🔴 Too High (↓), 🔵 Too Low (↑), 🟢 Correct (✓)
- **Attempts progress bar** — Visual bar showing attempts used out of the limit
- **Input disables on game over** — Can't accidentally submit after winning or losing
- **Form with auto-clear** — Input box clears automatically after each submit
- **Dark-themed custom CSS** — Clean, modern dark UI

### Enhanced UI Screenshot
![Enhanced Game UI](demo_challenge4.png)
