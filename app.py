import streamlit as st
import pandas as pd
import json
import os

# --- APP CONFIG ---
st.set_page_config(page_title="Office Cup 2026", page_icon="⚽", layout="wide")

# --- DATABASE SIMULATION (Local JSON) ---
# In a production cloud environment, you'd connect this to a Google Sheet or SQL.
DATA_FILE = "data.json"

def load_data():
    if os.path.exists(DATA_FILE):
        return json.load(load_data_from_file())
    return {"users": {}, "matches": [
        {"id": 1, "t1": "USA", "f1": "🇺🇸", "t2": "Mexico", "f2": "🇲🇽", "result": None},
        {"id": 2, "t1": "France", "f1": "🇫🇷", "t2": "England", "f2": "🏴󠁧󠁢󠁥󠁮󠁧󠁿", "result": None},
        {"id": 3, "t1": "Argentina", "f1": "🇦🇷", "t2": "Brazil", "f2": "🇧🇷", "result": None},
    ], "predictions": {}}

# Initial Data
if 'db' not in st.session_state:
    st.session_state.db = {
        "users": {}, 
        "matches": [
            {"id": 1, "t1": "Brazil", "f1": "🇧🇷", "t2": "Croatia", "f2": "🇭🇷", "res": "Pending"},
            {"id": 2, "t1": "France", "f1": "🇫🇷", "t2": "Morocco", "f2": "🇲🇦", "res": "Pending"},
            {"id": 3, "t1": "Argentina", "f1": "🇦🇷", "t2": "Netherlands", "f2": "🇳🇱", "res": "Pending"},
        ],
        "votes": {} # Format: {username: {match_id: "Brazil"}}
    }

db = st.session_state.db

# --- STYLING ---
st.markdown("""
    <style>
    .main { background-color: #f5f7f9; }
    .stButton>button { width: 100%; border-radius: 10px; height: 3em; font-weight: bold; }
    .match-card { padding: 20px; border-radius: 15px; background: white; box-shadow: 0 4px 6px rgba(0,0,0,0.1); margin-bottom: 20px; }
    </style>
    """, unsafe_allow_html=True)

# --- SIDEBAR: LOGIN ---
st.sidebar.title("⚽ Office Cup")
user = st.sidebar.text_input("Enter your Name to Play", "").strip()

if not user:
    st.info("Please enter your name in the sidebar to start!")
    st.stop()

st.sidebar.success(f"Logged in as: {user}")
menu = st.sidebar.radio("Menu", ["🏠 Predict Matches", "🏆 Leaderboard", "⚙️ Admin (Results)"])

# --- TAB 1: PREDICTIONS ---
if menu == "🏠 Predict Matches":
    st.title(f"Welcome, {user}!")
    st.write("Pick who you think will win. It's that simple!")

    for i, m in enumerate(db["matches"]):
        with st.container():
            st.markdown(f"### Match {i+1}")
            col1, col2, col3 = st.columns([2, 1, 2])
            
            # Get current vote
            current_vote = db["votes"].get(user, {}).get(m["id"], "None")
            
            with col1:
                btn_label = f"{m['f1']} {m['t1']}"
                if st.button(btn_label, key=f"t1_{m['id']}"):
                    if user not in db["votes"]: db["votes"][user] = {}
                    db["votes"][user][m["id"]] = m["t1"]
                    st.toast(f"Voted for {m['t1']}!")
            
            with col2:
                if st.button("🤝 Draw", key=f"draw_{m['id']}"):
                    if user not in db["votes"]: db["votes"][user] = {}
                    db["votes"][user][m["id"]] = "Draw"
                    st.toast("Voted for a Draw!")
            
            with col3:
                btn_label = f"{m['t2']} {m['f2']}"
                if st.button(btn_label, key=f"t2_{m['id']}"):
                    if user not in db["votes"]: db["votes"][user] = {}
                    db["votes"][user][m['id']] = m['t2']
                    st.toast(f"Voted for {m['t2']}!")
            
            st.caption(f"Your Current Pick: **{current_vote}**")
            st.divider()

# --- TAB 2: LEADERBOARD ---
elif menu == "🏆 Leaderboard":
    st.title("Top Predictors")
    
    # Logic to calculate scores
    scores = []
    for player, p_votes in db["votes"].items():
        points = 0
        for m in db["matches"]:
            if m["res"] != "Pending" and p_votes.get(m["id"]) == m["res"]:
                points += 3
        scores.append({"Collaborator": player, "Points": points})
    
    df = pd.DataFrame(scores).sort_values(by="Points", ascending=False)
    if not df.empty:
        st.table(df)
    else:
        st.write("No scores yet! Wait for the first match result.")

# --- TAB 3: ADMIN ---
elif menu == "⚙️ Admin (Results)":
    st.title("Update Match Results")
    st.write("Only the organizer should use this page!")
    
    for i, m in enumerate(db["matches"]):
        col1, col2 = st.columns(2)
        with col1:
            st.write(f"{m['f1']} {m['t1']} vs {m['t2']} {m['f2']}")
        with col2:
            res = st.selectbox("Actual Result", ["Pending", m["t1"], m["t2"], "Draw"], key=f"admin_{m['id']}")
            db["matches"][i]["res"] = res

    if st.button("Save Results"):
        st.success("Leaderboard Updated!")
