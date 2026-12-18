import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, timezone
from pathlib import Path

st.set_page_config(page_title="Cloud Game Analyzer", page_icon="📊", layout="wide")
st.title("📊 Cloud Game Analyzer")
st.caption("Aviator + KC Game • Round logging, descriptive statistics, and risk tracking")

DATA = Path("round_history.csv")
COLUMNS = ["timestamp_utc", "game", "multiplier"]

def load_data():
    if DATA.exists():
        try:
            df = pd.read_csv(DATA)
            df = df[COLUMNS]
            df["multiplier"] = pd.to_numeric(df["multiplier"], errors="coerce")
            df = df.dropna(subset=["multiplier"])
            return df
        except Exception:
            pass
    return pd.DataFrame(columns=COLUMNS)

if "history" not in st.session_state:
    st.session_state.history = load_data()

def save_data():
    st.session_state.history.to_csv(DATA, index=False)

with st.sidebar:
    st.header("Add a round")
    game = st.selectbox("Game", ["Aviator", "KC Game"])
    multiplier = st.number_input("Result multiplier (e.g. 1.42)", min_value=1.0, max_value=100000.0, value=1.50, step=0.01, format="%.2f")
    if st.button("Save round", type="primary", use_container_width=True):
        row = pd.DataFrame([{
            "timestamp_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "game": game,
            "multiplier": float(multiplier)
        }])
        st.session_state.history = pd.concat([st.session_state.history, row], ignore_index=True)
        save_data()
        st.success("Round saved.")
    st.divider()
    st.caption("You can also import a CSV with columns: game,multiplier (timestamp_utc optional).")
    upload = st.file_uploader("Import round history", type=["csv"])
    if upload is not None and st.button("Import CSV", use_container_width=True):
        incoming = pd.read_csv(upload)
        if not {"game", "multiplier"}.issubset(incoming.columns):
            st.error("CSV must contain game and multiplier columns.")
        else:
            if "timestamp_utc" not in incoming.columns:
                incoming["timestamp_utc"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
            incoming = incoming[COLUMNS]
            incoming["multiplier"] = pd.to_numeric(incoming["multiplier"], errors="coerce")
            incoming = incoming.dropna(subset=["multiplier"])
            incoming = incoming[incoming["game"].isin(["Aviator", "KC Game"])]
            st.session_state.history = pd.concat([st.session_state.history, incoming], ignore_index=True)
            save_data()
            st.success(f"Imported {len(incoming)} rounds.")

df = st.session_state.history.copy()
if df.empty:
    st.info("No rounds recorded yet. Add results from the sidebar or import a CSV to begin.")
else:
    chosen = st.selectbox("Choose game to analyze", ["Aviator", "KC Game", "Both"])
    view = df if chosen == "Both" else df[df.game == chosen]
    recent_n = st.select_slider("Analysis window", options=[20, 50, 100, 250, 500, 1000], value=100)
    recent = view.tail(recent_n)
    a, b, c, d = st.columns(4)
    a.metric("Rounds in window", len(recent))
    b.metric("Average multiplier", f"{recent.multiplier.mean():.2f}x" if len(recent) else "—")
    c.metric("Median multiplier", f"{recent.multiplier.median():.2f}x" if len(recent) else "—")
    d.metric("Highest observed", f"{recent.multiplier.max():.2f}x" if len(recent) else "—")

    st.subheader("Observed multiplier history")
    chart = recent.reset_index(drop=True)[["multiplier"]]
    st.line_chart(chart, height=240)

    st.subheader("Descriptive bands")
    if len(recent):
        bands = pd.cut(recent.multiplier, bins=[0, 1.5, 2, 5, 10, float("inf")],
                       labels=["1.00–1.49x", "1.50–1.99x", "2.00–4.99x", "5.00–9.99x", "10x+"],
                       right=False)
        counts = bands.value_counts(sort=False).rename_axis("Observed band").reset_index(name="Rounds")
        st.bar_chart(counts.set_index("Observed band"))
        low_share = (recent.multiplier < 2).mean() * 100
        st.write(f"Observed rounds below 2x in this window: **{low_share:.1f}%**")
        st.caption("These are historical descriptions only. They do not estimate or guarantee the next round.")
    st.subheader("Recent records")
    st.dataframe(view.tail(100).iloc[::-1], use_container_width=True, hide_index=True)
    st.download_button("Download all records (CSV)", df.to_csv(index=False).encode("utf-8"),
                       file_name="round_history.csv", mime="text/csv")
    if st.button("Clear all saved records"):
        st.session_state.history = pd.DataFrame(columns=COLUMNS)
        save_data()
        st.rerun()

st.divider()
st.warning("Important: Crash-game outcomes are designed to be unpredictable. Past multipliers do not reveal the next result. This app does not provide betting signals, guaranteed predictions, or an automatic game-control feature.")
st.caption("Prototype v1 • Manual entry / CSV import • Cloud hosting does not guarantee 24/7 uptime or permanent local-file storage.")
