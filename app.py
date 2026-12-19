
import streamlit as st
import pandas as pd
import numpy as np
import os
from datetime import datetime

st.set_page_config(
    page_title="Cloud AI Game Analyzer V4",
    page_icon="🎮",
    layout="wide"
)

st.title("🎮 Cloud AI Game Analyzer V4")
st.subheader("Aviator + KC Game | Advanced Analytics")

FILE = "round_history.csv"

# Load database
def load_history():
    if os.path.exists(FILE):
        try:
            df = pd.read_csv(FILE)
            required = ["Game", "Multiplier", "Date"]
            if all(c in df.columns for c in required):
                df["Multiplier"] = pd.to_numeric(
                    df["Multiplier"], errors="coerce"
                )
                df = df.dropna(subset=["Multiplier"])
                df = df[df["Game"].isin(["Aviator", "KC Game"])]
                return df[required].to_dict("records")
        except Exception:
            pass
    return []

def save_history(data):
    if data:
        temp = FILE + ".tmp"
        pd.DataFrame(data).to_csv(temp, index=False)
        os.replace(temp, FILE)

if "history" not in st.session_state:
    st.session_state.history = load_history()

# Game selection
game = st.selectbox(
    "Select Game",
    ["Aviator", "KC Game"]
)

game_data = [
    x for x in st.session_state.history
    if x["Game"] == game
]

values = [float(x["Multiplier"]) for x in game_data]

st.divider()

# Dashboard
st.header("📊 Advanced Dashboard")

c1, c2, c3, c4 = st.columns(4)

c1.metric("Total Rounds", len(values))

if values:
    c2.metric("Average", f"{np.mean(values):.2f}x")
    c3.metric("Highest", f"{max(values):.2f}x")
    c4.metric("Lowest", f"{min(values):.2f}x")
else:
    c2.metric("Average", "N/A")
    c3.metric("Highest", "N/A")
    c4.metric("Lowest", "N/A")

st.divider()

# Record rounds
st.header("📝 Record Actual Round")

with st.form("round_form"):
    multiplier = st.number_input(
        "Enter actual multiplier",
        min_value=1.00,
        max_value=10000.00,
        value=2.00,
        step=0.01
    )

    submitted = st.form_submit_button(
        "💾 Save Round",
        use_container_width=True
    )

if submitted:
    record = {
        "Game": game,
        "Multiplier": float(multiplier),
        "Date": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }

    updated = st.session_state.history + [record]

    try:
        save_history(updated)
        st.session_state.history = updated
        st.success("Round saved successfully!")
        st.rerun()
    except Exception as e:
        st.error(f"Save failed: {e}")

st.divider()

# Statistical analysis
st.header("🔬 Advanced Statistical Analysis")

window = st.selectbox(
    "Analysis Window",
    [10, 20, 50, 100],
    index=1
)

recent = values[-window:]

if len(recent) >= 2:

    median = float(np.median(recent))
    average = float(np.mean(recent))
    std = float(np.std(recent))

    low = float(np.percentile(recent, 25))
    high = float(np.percentile(recent, 75))

    a, b, c = st.columns(3)

    a.metric("Median", f"{median:.2f}x")
    b.metric("Average", f"{average:.2f}x")
    c.metric("Std Deviation", f"{std:.2f}")

    st.write("### 📈 Multiplier History")

    trend = pd.DataFrame({
        "Round": range(1, len(recent) + 1),
        "Multiplier": recent
    }).set_index("Round")

    st.line_chart(trend)

    st.write("### Multiplier Distribution")

    buckets = {
        "Below 2x": sum(v < 2 for v in recent),
        "2x to 5x": sum(2 <= v < 5 for v in recent),
        "5x to 10x": sum(5 <= v < 10 for v in recent),
        "10x+": sum(v >= 10 for v in recent)
    }

    bucket_df = pd.DataFrame(
        {"Rounds": buckets}
    )

    st.bar_chart(bucket_df)

    st.divider()

    # Pattern detection
    st.header("🔍 Pattern Detection")

    last_10 = recent[-10:]

    low_count = sum(v < 2 for v in last_10)
    high_count = sum(v >= 5 for v in last_10)

    st.write(f"Below 2x in last 10 rounds: {low_count}")
    st.write(f"5x or above in last 10 rounds: {high_count}")

    def streak(data, condition):
        count = 0
        for value in reversed(data):
            if condition(value):
                count += 1
            else:
                break
        return count

    low_streak = streak(recent, lambda v: v < 2)
    high_streak = streak(recent, lambda v: v >= 5)

    st.metric("Current Below 2x Streak", low_streak)
    st.metric("Current 5x+ Streak", high_streak)

    st.divider()

    # Historical reference
    st.header("🔮 Historical Baseline")

    st.metric("Historical Median", f"{median:.2f}x")

    st.write(
        f"Middle 50% range: {low:.2f}x – {high:.2f}x"
    )

    st.info(
        "This is a historical statistical reference, "
        "not a prediction of the next round."
    )

else:
    st.info("Record at least 2 rounds to start analysis.")

st.divider()

# Round history
st.header("📚 Round History")

if game_data:
    history_df = pd.DataFrame(game_data)

    st.dataframe(
        history_df.iloc[::-1].head(100),
        use_container_width=True
    )

    st.download_button(
        "📥 Download Game History",
        data=history_df.to_csv(index=False).encode("utf-8"),
        file_name=f"{game.replace(' ', '_')}_history.csv",
        mime="text/csv",
        use_container_width=True
    )

    if st.button("↩️ Delete Last Round"):
        updated = st.session_state.history[:-1]
        try:
            save_history(updated)
            st.session_state.history = updated
            st.rerun()
        except Exception as e:
            st.error(str(e))

else:
    st.info("No recorded rounds yet.")

st.divider()

# Complete database
st.header("🗂️ Complete Database")

all_df = pd.DataFrame(st.session_state.history)

if not all_df.empty:
    st.write(f"Total stored records: {len(all_df)}")

    st.download_button(
        "📥 Download Complete History",
        data=all_df.to_csv(index=False).encode("utf-8"),
        file_name="complete_game_history.csv",
        mime="text/csv",
        use_container_width=True
    )

st.warning(
    "Aviator and KC Game outcomes may be random. "
    "Past results cannot guarantee future results. "
    "Never use statistics as guaranteed betting signals."
)

st.caption("Cloud AI Game Analyzer V4 | Advanced Analytics")
