"""
IPL Data Analytics Dashboard
----------------------------
An end-to-end exploratory data analysis app on IPL match data.

Dataset expected (standard Kaggle "IPL Complete Dataset"):
    data/matches.csv
    data/deliveries.csv

Download from:
https://www.kaggle.com/datasets/patrickb1912/ipl-complete-csv-20082020

Run with:
    streamlit run app.py
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import streamlit as st

sns.set_style("darkgrid")

st.set_page_config(page_title="IPL Data Analytics", layout="wide")


# ----------------------------------------------------------------------
# DATA LOADING
# ----------------------------------------------------------------------
@st.cache_data
def load_data():
    matches = pd.read_csv("data/matches.csv")
    deliveries = pd.read_csv("data/deliveries.csv")

    # Basic cleaning
    matches["team1"] = matches["team1"].replace(
        "Delhi Daredevils", "Delhi Capitals"
    )
    matches["team2"] = matches["team2"].replace(
        "Delhi Daredevils", "Delhi Capitals"
    )
    matches["winner"] = matches["winner"].replace(
        "Delhi Daredevils", "Delhi Capitals"
    )
    return matches, deliveries


try:
    matches, deliveries = load_data()
except FileNotFoundError:
    st.error(
        "Data files not found. Please put `matches.csv` and `deliveries.csv` "
        "inside a `data/` folder in the project root. "
        "See README.md for the download link."
    )
    st.stop()


# ----------------------------------------------------------------------
# SIDEBAR FILTERS
# ----------------------------------------------------------------------
st.sidebar.title("🏏 IPL Analytics Filters")

seasons = sorted(matches["season"].unique().tolist())
selected_seasons = st.sidebar.multiselect(
    "Select Season(s)", seasons, default=seasons
)

teams = sorted(
    pd.unique(matches[["team1", "team2"]].values.ravel("K"))
)
selected_team = st.sidebar.selectbox("Focus Team (optional)", ["All"] + teams)

filtered_matches = matches[matches["season"].isin(selected_seasons)]
if selected_team != "All":
    filtered_matches = filtered_matches[
        (filtered_matches["team1"] == selected_team)
        | (filtered_matches["team2"] == selected_team)
    ]

st.title("🏏 IPL Data Analytics Dashboard")
st.caption(
    "End-to-end exploratory analysis of IPL matches — season trends, "
    "player stats, venues and toss impact."
)

tab1, tab2, tab3, tab4, tab5 = st.tabs(
    [
        "📅 Season-wise Win/Loss",
        "🏅 Top Batsmen & Bowlers",
        "📍 Venue Performance",
        "🪙 Toss Impact",
        "⚔️ Head-to-Head"
    ]
)


# ----------------------------------------------------------------------
# TAB 1: SEASON-WISE WIN/LOSS ANALYSIS
# ----------------------------------------------------------------------
with tab1:
    st.subheader("Season-wise Win/Loss Analysis")

    wins_per_season = (
        filtered_matches.groupby(["season", "winner"])
        .size()
        .reset_index(name="wins")
    )

    col1, col2 = st.columns([2, 1])

    with col1:
        fig, ax = plt.subplots(figsize=(10, 5))
        pivot = wins_per_season.pivot(
            index="season", columns="winner", values="wins"
        ).fillna(0)
        pivot.plot(kind="bar", stacked=True, ax=ax, colormap="tab20")
        ax.set_ylabel("Wins")
        ax.set_xlabel("Season")
        ax.legend(bbox_to_anchor=(1.02, 1), loc="upper left", fontsize=7)
        st.pyplot(fig)

    with col2:
        st.markdown("**Total titles-worth wins by team (filtered range)**")
        total_wins = (
            filtered_matches["winner"].value_counts().reset_index()
        )
        total_wins.columns = ["Team", "Wins"]
        st.dataframe(total_wins, width="stretch", hide_index=True)

    st.markdown("**Matches played per season**")
    matches_per_season = filtered_matches["season"].value_counts().sort_index()
    st.bar_chart(matches_per_season)


# ----------------------------------------------------------------------
# TAB 2: TOP BATSMEN & BOWLERS
# ----------------------------------------------------------------------
with tab2:
    st.subheader("Top Batsmen & Bowlers")

    match_ids_in_scope = filtered_matches["id"].unique()
    filt_deliveries = deliveries[deliveries["match_id"].isin(match_ids_in_scope)]

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("**🏏 Top 10 Run Scorers**")
        top_batsmen = (
            filt_deliveries.groupby("batsman")["batsman_runs"]
            .sum()
            .sort_values(ascending=False)
            .head(10)
        )
        fig, ax = plt.subplots(figsize=(6, 5))
        sns.barplot(x=top_batsmen.values, y=top_batsmen.index, ax=ax, palette="mako")
        ax.set_xlabel("Total Runs")
        st.pyplot(fig)

    with col2:
        st.markdown("**🎯 Top 10 Wicket Takers**")
        wickets = filt_deliveries[
            filt_deliveries["dismissal_kind"].notna()
            & ~filt_deliveries["dismissal_kind"].isin(
                ["run out", "retired hurt", "obstructing the field"]
            )
        ]
        top_bowlers = (
            wickets.groupby("bowler").size().sort_values(ascending=False).head(10)
        )
        fig, ax = plt.subplots(figsize=(6, 5))
        sns.barplot(x=top_bowlers.values, y=top_bowlers.index, ax=ax, palette="rocket")
        ax.set_xlabel("Wickets")
        st.pyplot(fig)

    st.markdown("**Batsman Strike Rate Explorer**")
    batsman_choice = st.selectbox(
        "Choose a batsman", sorted(filt_deliveries["batsman"].unique())
    )
    b_data = filt_deliveries[filt_deliveries["batsman"] == batsman_choice]
    balls_faced = b_data[~b_data["extra_runs"].gt(0) | b_data["batsman_runs"].gt(0)].shape[0]
    runs = b_data["batsman_runs"].sum()
    strike_rate = round((runs / balls_faced) * 100, 2) if balls_faced else 0
    fours = b_data[b_data["batsman_runs"] == 4].shape[0]
    sixes = b_data[b_data["batsman_runs"] == 6].shape[0]

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Total Runs", int(runs))
    m2.metric("Strike Rate", strike_rate)
    m3.metric("Fours", fours)
    m4.metric("Sixes", sixes)


# ----------------------------------------------------------------------
# TAB 3: VENUE PERFORMANCE HEATMAP
# ----------------------------------------------------------------------
with tab3:
    st.subheader("Venue Performance Heatmap")

    top_venues = filtered_matches["venue"].value_counts().head(15).index
    venue_data = filtered_matches[filtered_matches["venue"].isin(top_venues)]

    heat = (
        venue_data.groupby(["venue", "winner"])
        .size()
        .reset_index(name="wins")
        .pivot(index="venue", columns="winner", values="wins")
        .fillna(0)
    )

    fig, ax = plt.subplots(figsize=(14, 8))
    sns.heatmap(heat, cmap="YlOrRd", linewidths=0.5, ax=ax)
    ax.set_xlabel("Winning Team")
    ax.set_ylabel("Venue")
    st.pyplot(fig)

    st.markdown("**Matches hosted per venue**")
    st.bar_chart(filtered_matches["venue"].value_counts().head(15))


# ----------------------------------------------------------------------
# TAB 4: TOSS IMPACT ANALYSIS
# ----------------------------------------------------------------------
with tab4:
    st.subheader("Toss Impact Analysis")

    toss_win_match_win = filtered_matches[
        filtered_matches["toss_winner"] == filtered_matches["winner"]
    ].shape[0]
    total = filtered_matches.shape[0]
    pct = round((toss_win_match_win / total) * 100, 2) if total else 0

    col1, col2 = st.columns(2)
    col1.metric("Matches where toss winner also won", f"{toss_win_match_win} / {total}")
    col2.metric("Toss-win → Match-win %", f"{pct}%")

    fig, ax = plt.subplots(figsize=(5, 5))
    labels = ["Toss Winner Won", "Toss Winner Lost"]
    sizes = [toss_win_match_win, total - toss_win_match_win]
    ax.pie(sizes, labels=labels, autopct="%1.1f%%", colors=["#f77f00", "#003049"])
    ax.set_title("Does winning the toss help win the match?")
    st.pyplot(fig)

    st.markdown("**Toss decision trend (bat vs field) by season**")
    decision_trend = (
        filtered_matches.groupby(["season", "toss_decision"])
        .size()
        .reset_index(name="count")
        .pivot(index="season", columns="toss_decision", values="count")
        .fillna(0)
    )
    st.line_chart(decision_trend)


# ----------------------------------------------------------------------
# TAB 5 (BONUS): HEAD-TO-HEAD COMPARISON
# ----------------------------------------------------------------------
with tab5:
    st.subheader("Head-to-Head Team Comparison")

    c1, c2 = st.columns(2)
    team_a = c1.selectbox("Team A", teams, index=0)
    team_b = c2.selectbox("Team B", teams, index=1)

    h2h = matches[
        ((matches["team1"] == team_a) & (matches["team2"] == team_b))
        | ((matches["team1"] == team_b) & (matches["team2"] == team_a))
    ]

    if h2h.empty:
        st.info("These two teams have not played each other in this dataset.")
    else:
        a_wins = h2h[h2h["winner"] == team_a].shape[0]
        b_wins = h2h[h2h["winner"] == team_b].shape[0]
        no_result = h2h.shape[0] - a_wins - b_wins

        m1, m2, m3 = st.columns(3)
        m1.metric(f"{team_a} Wins", a_wins)
        m2.metric(f"{team_b} Wins", b_wins)
        m3.metric("No Result / Tie", no_result)

        fig, ax = plt.subplots(figsize=(5, 4))
        ax.bar([team_a, team_b, "No Result"], [a_wins, b_wins, no_result],
               color=["#00b4d8", "#f94144", "#adb5bd"])
        ax.set_ylabel("Matches")
        st.pyplot(fig)

        st.markdown("**Recent head-to-head matches**")
        st.dataframe(
            h2h[["season", "city", "venue", "winner", "win_by_runs", "win_by_wickets"]]
            .sort_values("season", ascending=False)
            .reset_index(drop=True),
            width="stretch",
        )


st.sidebar.markdown("---")
st.sidebar.caption("Built with Python, Pandas, Seaborn, Matplotlib & Streamlit.")
