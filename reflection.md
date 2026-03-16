# Reflection — Game Glitch Investigator

## What is the purpose of this app?
This is a number guessing game built with Streamlit. The player tries to guess a secret random number within a limited number of attempts. After each guess, the game gives a "Go Higher" or "Go Lower" hint. A score is tracked based on how few attempts it takes to find the number.

## What bugs did you find, and how did you find them?

**Bug 1 — Inverted hints**
The `check_guess()` function returned "Go HIGHER!" when the guess was too high, and "Go LOWER!" when it was too low — the exact opposite of correct. I found this by playing the game: following the hints always moved me further away from the answer.

**Bug 2 — Type confusion (the "impossible win" bug)**
On every even-numbered attempt, the secret number was cast to a string (`str(secret)`) before being compared to the integer guess. This caused an int-vs-string comparison that could never equal `True`, making it literally impossible to win on attempt 2, 4, 6, or 8. I found this by reading the code carefully and noticing the `if attempts % 2 == 0` branch.

**Bug 3 — New Game didn't fully reset state**
Clicking "New Game" only reset `attempts` and `secret`, but left `status` ("won"/"lost") and `history` unchanged. So after losing, clicking New Game immediately showed "Game over" again. I found this by losing a game and trying to start a new one.

**Bug 4 — Hard difficulty was easier than Normal**
`get_range_for_difficulty("Hard")` returned `1–50`, which is a smaller range than Normal's `1–100`, making Hard actually easier. Fixed by changing Hard to `1–500`.

**Bug 5 — Attempts off-by-one**
`st.session_state.attempts` was initialised to `1` instead of `0`, so the first guess was counted as attempt #2 and the attempts-left counter was wrong from the start.

## What fixes did you apply?

- Swapped the return values in `check_guess()` so hints point the right direction
- Removed the `str()` cast so the secret is always compared as an integer
- Added `st.session_state.status = "playing"` and `st.session_state.history = []` to the New Game handler
- Changed Hard range to `1–500`
- Changed attempts initialisation from `1` to `0`
- Fixed the info message to show the actual difficulty range instead of hardcoded "1 and 100"

## What did you learn from this exercise?

- **Streamlit reruns the entire script on every interaction** — any variable not stored in `st.session_state` resets on every button click. This is the root cause of most Streamlit state bugs.
- **Type mismatches are silent killers** — comparing `50 == "50"` returns `False` in Python with no error, which made the bug very hard to spot just by playing the game.
- **Reading code is as important as running it** — the type confusion bug was invisible during play but obvious when reading the source.
- **Refactoring into pure functions makes testing easy** — once the logic was moved into `logic_utils.py`, writing pytest tests was straightforward and the tests caught all the logic bugs automatically.

## Stretch — Challenge 4: Enhanced UI
Added a dark-themed enhanced UI with stat cards (attempts left, score, difficulty), a narrowing range bar that shrinks as guesses close in, a coloured guess history showing each guess as a badge with direction arrows, and an attempts progress bar.
