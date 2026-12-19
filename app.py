
import streamlit as st
import pandas as pd
import numpy as np
import os
from datetime import datetime

st.set_page_config(
    page_title="Cloud AI Game Analyzer",
    page_icon="🎮",
    layout="wide"
)

st.title("🎮 Cloud AI Game Analyzer")
st.subheader("Aviator + KC Game")

FILE = "round_history.csv"

# Initialize session data
if "history" not in st.session_state:
    if os.path.exists(FILE):
        try:
            old = pd.read_csv(FILE)
            st.session_state.history = old.to_dict("records")
        except Exception:
            st.session_state.history = []
    else:
        st.session_state.history = []

if "last_guess" not in st.session_state:
    st.session_state.last_guess = {}

# Game selection
game = st.selectbox(
    "Select Game",
    ["Aviator", "KC Game"]
)

# Get game history
game_data = [
    x for x in st.session_state.history
    if x["Game"] == game
]

values = [float(x["Multiplier"]) for x in game_data]

st.divider()
st.header("🔮 Next Round Estimate")

st.caption(
    "Experimental statistical estimate only. "
    "It cannot predict random game results reliably."
)

if st.button("🎯 Generate Next Round Guess", use_container_width=True):

    recent = values[-20:]

    if len(recent) >= 3:
        estimate = float(np.median(recent))
        low = float(np.percentile(recent, 25))
        high = float(np.percentile(recent, 75))
        confidence = "Low"
        reason = "Based on the median and quartiles of recent rounds."

    elif len(recent) > 0:
        estimate = float(np.median(recent))
        low = min(recent)
        high = max(recent)
        confidence = "Very Low"
        reason = "Not enough historical data."

    else:
        estimate = 1.50
        low = 1.00
        high = 2.00
        confidence = "Very Low"
        reason = "No recorded rounds. Showing a neutral example estimate."

    st.session_state.last_guess[game] = {
        "estimate": estimate,
        "low": low,
        "high": high,
        "confidence": confidence,
        "reason": reason,
        "time": datetime.now().strftime("%H:%M:%S")
    }

guess = st.session_state.last_guess.get(game)

if guess:
    st.success("Your experimental estimate is ready!")

    col1, col2 = st.columns(2)

    with col1:
        st.metric(
            "Estimated Multiplier",
            f"{guess['estimate']:.2f}x"
        )

    with col2:
        st.metric(
            "Estimated Range",
            f"{guess['low']:.2f}x – {guess['high']:.2f}x"
        )

    st.write("Confidence:", guess["confidence"])
    st.info(guess["reason"])

st.divider()
st.header("📝 Record Actual Round")

with st.form("round_form"):
    multiplier = st.number_input(
        "Enter actual round multiplier",
        min_value=1.00,
        max_value=10000.00,
        value=2.00,
        step=0.01
    )

    submitted = st.form_submit_button(
        "Save Round",
        use_container_width=True
    )

if submitted:
    record = {
        "Game": game,
        "Multiplier": float(multiplier),
        "Date": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }

    st.session_state.history.append(record)

    try:
        pd.DataFrame(
            st.session_state.history
        ).to_csv(FILE, index=False)
    except Exception:
        pass

    st.success(f"Saved: {multiplier:.2f}x")
    st.rerun()

st.divider()
st.header("📊 Game Statistics")

if values:
    df = pd.DataFrame({"Multiplier": values})

    c1, c2, c3 = st.columns(3)

    c1.metric("Total Rounds", len(values))
    c2.metric("Average", f"{np.mean(values):.2f}x")
    c3.metric("Highest", f"{max(values):.2f}x")

    st.subheader("Multiplier History")
    st.line_chart(df)

    st.subheader("Recent Rounds")
    st.dataframe(
        pd.DataFrame(game_data[::-1][:30]),
        use_container_width=True
    )

    st.subheader("Multiplier Distribution")
    st.write("Below 2x:", sum(v < 2 for v in values))
    st.write("2x or Above:", sum(v >= 2 for v in values))

else:
    st.info("Record some rounds to start statistical analysis.")

st.divider()

if st.session_state.history:
    all_data = pd.DataFrame(st.session_state.history)

    st.download_button(
        "📥 Download All Round History",
        data=all_data.to_csv(index=False).encode("utf-8"),
        file_name="game_history.csv",
        mime="text/csv",
        use_container_width=True
    )

st.warning(
    "Important: Aviator and KC Game outcomes may be random. "
    "Historical results do not guarantee future results. "
    "Never use these estimates as guaranteed betting signals."
)
