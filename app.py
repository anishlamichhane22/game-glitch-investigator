import random
import streamlit as st
from logic_utils import check_guess, parse_guess, get_range_for_difficulty, update_score

st.set_page_config(page_title="Number Guesser", page_icon="🎮", layout="centered")

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    .big-title { font-size: 2.5rem; font-weight: 800; text-align: center; margin-bottom: 0; }
    .subtitle  { text-align: center; color: #888; margin-top: 0; margin-bottom: 1.5rem; }
    .stat-box  {
        background: #1e1e2e; border-radius: 12px; padding: 1rem;
        text-align: center; border: 1px solid #333;
    }
    .stat-label { font-size: 0.75rem; color: #888; text-transform: uppercase; letter-spacing: 1px; }
    .stat-value { font-size: 2rem; font-weight: 700; color: #cdd6f4; }
    .history-item {
        display: inline-block; margin: 3px; padding: 4px 12px;
        border-radius: 20px; font-weight: 600; font-size: 0.9rem;
    }
    .too-high { background: #f38ba820; color: #f38ba8; border: 1px solid #f38ba8; }
    .too-low  { background: #89b4fa20; color: #89b4fa; border: 1px solid #89b4fa; }
    .correct  { background: #a6e3a120; color: #a6e3a1; border: 1px solid #a6e3a1; }
    .range-bar-wrap {
        background: #313244; border-radius: 8px; height: 12px;
        position: relative; margin: 8px 0 4px 0;
    }
    .range-bar-fill {
        background: linear-gradient(90deg, #89b4fa, #cba6f7);
        border-radius: 8px; height: 12px;
    }
</style>
""", unsafe_allow_html=True)

# ── Sidebar ───────────────────────────────────────────────────────────────────
st.sidebar.header("⚙️ Settings")
difficulty = st.sidebar.selectbox("Difficulty", ["Easy", "Normal", "Hard"], index=1)

attempt_limit_map = {"Easy": 6, "Normal": 8, "Hard": 5}
attempt_limit = attempt_limit_map[difficulty]
low, high = get_range_for_difficulty(difficulty)

st.sidebar.markdown(f"**Range:** {low} – {high}")
st.sidebar.markdown(f"**Max attempts:** {attempt_limit}")
st.sidebar.divider()

with st.sidebar.expander("🛠 Developer Debug Info"):
    if "secret" in st.session_state:
        st.write("Secret:", st.session_state.secret)
        st.write("Attempts:", st.session_state.get("attempts", 0))
        st.write("Score:", st.session_state.get("score", 0))
        st.write("History:", st.session_state.get("history", []))

# ── Session state ─────────────────────────────────────────────────────────────
if "secret" not in st.session_state:
    st.session_state.secret = random.randint(low, high)
if "attempts" not in st.session_state:
    st.session_state.attempts = 0
if "score" not in st.session_state:
    st.session_state.score = 0
if "status" not in st.session_state:
    st.session_state.status = "playing"
if "history" not in st.session_state:
    st.session_state.history = []
# track (guess, outcome) pairs for coloured history
if "history_outcomes" not in st.session_state:
    st.session_state.history_outcomes = []
# narrowing range hints
if "current_low" not in st.session_state:
    st.session_state.current_low = low
if "current_high" not in st.session_state:
    st.session_state.current_high = high

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown('<p class="big-title">🎮 Number Guesser</p>', unsafe_allow_html=True)
st.markdown('<p class="subtitle">Can you find the secret number?</p>', unsafe_allow_html=True)

# ── Stats row ─────────────────────────────────────────────────────────────────
attempts_left = attempt_limit - st.session_state.attempts
c1, c2, c3 = st.columns(3)
with c1:
    st.markdown(f"""
    <div class="stat-box">
        <div class="stat-label">Attempts Left</div>
        <div class="stat-value">{'❌' if attempts_left == 0 else attempts_left}</div>
    </div>""", unsafe_allow_html=True)
with c2:
    st.markdown(f"""
    <div class="stat-box">
        <div class="stat-label">Score</div>
        <div class="stat-value">{st.session_state.score}</div>
    </div>""", unsafe_allow_html=True)
with c3:
    difficulty_emoji = {"Easy": "🟢", "Normal": "🟡", "Hard": "🔴"}
    st.markdown(f"""
    <div class="stat-box">
        <div class="stat-label">Difficulty</div>
        <div class="stat-value">{difficulty_emoji[difficulty]}</div>
    </div>""", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ── Narrowing range bar ───────────────────────────────────────────────────────
cl = st.session_state.current_low
ch = st.session_state.current_high
total_span = high - low or 1
fill_pct = max(5, int((ch - cl) / total_span * 100))
st.markdown(f"**Possible range: {cl} – {ch}**")
st.markdown(f"""
<div class="range-bar-wrap">
  <div class="range-bar-fill" style="width:{fill_pct}%"></div>
</div>
<small style="color:#888">{cl} &nbsp;{'─' * 30}&nbsp; {ch}</small>
""", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ── Game over states ──────────────────────────────────────────────────────────
if st.session_state.status == "won":
    st.success(f"🎉 You won! The secret was **{st.session_state.secret}**. Final score: **{st.session_state.score}**")
    st.balloons()
elif st.session_state.status == "lost":
    st.error(f"💀 Out of attempts! The secret was **{st.session_state.secret}**. Score: **{st.session_state.score}**")

# ── Input + buttons ───────────────────────────────────────────────────────────
with st.form("guess_form", clear_on_submit=True):
    raw_guess = st.text_input(
        f"Enter a number between {cl} and {ch}:",
        placeholder=f"{cl} – {ch}",
        disabled=(st.session_state.status != "playing"),
    )
    fc1, fc2 = st.columns([2, 1])
    with fc1:
        submit = st.form_submit_button(
            "Submit Guess 🚀",
            use_container_width=True,
            disabled=(st.session_state.status != "playing"),
        )
    with fc2:
        new_game = st.form_submit_button("New Game 🔁", use_container_width=True)

# ── New game ──────────────────────────────────────────────────────────────────
if new_game:
    st.session_state.secret = random.randint(low, high)
    st.session_state.attempts = 0
    st.session_state.score = 0
    st.session_state.status = "playing"
    st.session_state.history = []
    st.session_state.history_outcomes = []
    st.session_state.current_low = low
    st.session_state.current_high = high
    st.rerun()

# ── Submit guess ──────────────────────────────────────────────────────────────
if submit and st.session_state.status == "playing":
    ok, guess_int, err = parse_guess(raw_guess)

    if not ok:
        st.error(err)
    else:
        st.session_state.attempts += 1
        st.session_state.history.append(guess_int)

        secret = st.session_state.secret
        outcome, message = check_guess(guess_int, secret)

        st.session_state.history_outcomes.append((guess_int, outcome))

        # Narrow the range
        if outcome == "Too High":
            st.session_state.current_high = min(st.session_state.current_high, guess_int - 1)
        elif outcome == "Too Low":
            st.session_state.current_low = max(st.session_state.current_low, guess_int + 1)

        st.session_state.score = update_score(
            current_score=st.session_state.score,
            outcome=outcome,
            attempt_number=st.session_state.attempts,
        )

        if outcome == "Win":
            st.session_state.status = "won"
        elif st.session_state.attempts >= attempt_limit:
            st.session_state.status = "lost"
        else:
            if outcome == "Too High":
                st.info(message)
            else:
                st.info(message)

        st.rerun()

# ── Guess history ─────────────────────────────────────────────────────────────
if st.session_state.history_outcomes:
    st.markdown("**Guess history:**")
    badges = ""
    for g, o in st.session_state.history_outcomes:
        css = "correct" if o == "Win" else ("too-high" if o == "Too High" else "too-low")
        icon = "✓" if o == "Win" else ("↓" if o == "Too High" else "↑")
        badges += f'<span class="history-item {css}">{g} {icon}</span>'
    st.markdown(f'<div>{badges}</div>', unsafe_allow_html=True)

# ── Attempts progress bar ─────────────────────────────────────────────────────
st.markdown("<br>", unsafe_allow_html=True)
progress = st.session_state.attempts / attempt_limit
bar_color = "normal" if progress < 0.6 else ("warning" if progress < 0.9 else "error")
st.progress(min(progress, 1.0), text=f"Attempts used: {st.session_state.attempts} / {attempt_limit}")

st.divider()
st.caption("Challenge 4 — Enhanced Game UI")
