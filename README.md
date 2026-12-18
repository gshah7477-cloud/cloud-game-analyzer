# Cloud Game Analyzer (Prototype v1)

A small Streamlit dashboard for recording Aviator and KC Game multipliers and viewing historical descriptive statistics.

## What it does
- Add rounds manually for Aviator or KC Game.
- Import CSV history (`game,multiplier`, optional `timestamp_utc`).
- View recent history, average, median, maximum, observed multiplier bands.
- Export recorded data as CSV.

## What it does NOT do
- It cannot know or reliably predict the next crash multiplier.
- It does not connect to game accounts, bypass protections, automate bets, or claim 90–99% accuracy.
- It does not capture a phone screen while hosted in the cloud. Screen capture would need a separate Android-side app and explicit permission.

## Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Free cloud deployment
1. Create/sign in to GitHub and create a new repository.
2. Upload `app.py` and `requirements.txt` to the repository.
3. Open https://share.streamlit.io/ and sign in.
4. Choose **Create app**, select your repository, branch, and `app.py`, then deploy.

Official instructions: https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app

## Data persistence warning
The prototype writes to `round_history.csv`. On a hosted free app, local files may not be durable across restarts/redeployments. Download your CSV regularly. For persistent cloud history, the next version can connect to a database such as Supabase Free (which has quotas and may pause after inactivity).

## CSV example
```csv
game,multiplier
Aviator,1.24
Aviator,2.15
KC Game,1.67
```
