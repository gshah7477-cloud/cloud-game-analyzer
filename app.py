
import streamlit as st
import pandas as pd
import os
from datetime import datetime

st.set_page_config(
    page_title="Cloud AI Analyzer",
    page_icon="🎮",
    layout="wide"
)

st.title("🎮 Cloud AI Game Analyzer")
st.subheader("Aviator + KC Game")

FILE = "round_history.csv"

if os.path.exists(FILE):
    df = pd.read_csv(FILE)
else:
    df = pd.DataFrame(columns=["game", "multiplier", "time"])

st.sidebar.header("Game Selection")
game = st.sidebar.selectbox(
    "Select Game",
    ["Aviator", "KC Game"]
)

st.header("📊 Record New Round")

multiplier = st.number_input(
    "Enter Round Multiplier",
    min_value=1.0,
    max_value=100000.0,
    value=1.0,
    step=0.01
)

if st.button("Save Round"):
    new = pd.DataFrame([{
        "game": game,
        "multiplier": multiplier,
        "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }])
    df = pd.concat([df, new], ignore_index=True)
    df.to_csv(FILE, index=False)
    st.success("Round saved successfully!")
    st.rerun()

st.header("📈 Game Statistics")

selected = df[df["game"] == game].copy()

if len(selected) > 0:
    st.metric("Total Rounds", len(selected))
    st.metric(
        "Average Multiplier",
        f'{selected["multiplier"].mean():.2f}x'
    )
    st.metric(
        "Highest Multiplier",
        f'{selected["multiplier"].max():.2f}x'
    )

    st.line_chart(selected["multiplier"])
    
    st.subheader("Recent Rounds")
    st.dataframe(selected.tail(30), use_container_width=True)

    st.subheader("Statistical Analysis")
    st.write(
        "Rounds above 2x:",
        int((selected["multiplier"] >= 2).sum())
    )
    st.write(
        "Rounds below 2x:",
        int((selected["multiplier"] < 2).sum())
    )
else:
    st.info("Enter rounds to start analysis.")

st.warning(
    "Past rounds do not reliably predict future game results. "
    "This analyzer provides statistics, not guaranteed signals."
)

st.download_button(
    "Download Round History CSV",
    df.to_csv(index=False),
    file_name="round_history.csv",
    mime="text/csv"
)
