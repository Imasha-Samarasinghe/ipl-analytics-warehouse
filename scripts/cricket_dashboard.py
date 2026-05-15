import streamlit as st
import psycopg2
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(
    page_title="IPL Analytics",
    page_icon="🏏",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
  /* Hide default streamlit chrome */
  #MainMenu, footer, header { visibility: hidden; }
  .block-container { 
    padding-top: 1rem; 
    padding-bottom: 2rem;
    background: #0e1117;
  }

  /* Main background */
  .stApp {
    background: #0e1117;
  }

  /* Hero banner */
  .hero {
    background: linear-gradient(135deg, #1f2937 0%, #111827 50%, #0f172a 100%);
    border-radius: 16px;
    padding: 2.5rem 2rem;
    margin-bottom: 1.5rem;
    position: relative;
    overflow: hidden;
    border: 1px solid #374151;
  }
  .hero::before {
    content: "";
    position: absolute;
    top: -40px; right: -40px;
    width: 200px; height: 200px;
    border-radius: 50%;
    background: rgba(229, 57, 53, 0.15);
  }
  .hero::after {
    content: "";
    position: absolute;
    bottom: -60px; left: 30%;
    width: 300px; height: 300px;
    border-radius: 50%;
    background: rgba(255, 193, 7, 0.07);
  }
  .hero-title {
    font-size: 2.4rem; font-weight: 800;
    color: #ffffff; margin: 0 0 0.3rem;
    letter-spacing: -0.5px;
  }
  .hero-title span { color: #e53935; }
  .hero-sub {
    font-size: 1rem; color: rgba(255,255,255,0.7);
    margin: 0 0 1.2rem;
  }
  .hero-badge {
    display: inline-block;
    background: rgba(255,255,255,0.1);
    border: 1px solid rgba(255,255,255,0.2);
    color: rgba(255,255,255,0.85);
    font-size: 0.75rem; font-weight: 500;
    padding: 4px 12px; border-radius: 20px;
    margin-right: 8px;
  }

  /* KPI cards */
  .kpi-grid {
    display: grid;
    grid-template-columns: repeat(5, 1fr);
    gap: 12px; margin-bottom: 1.5rem;
  }
  .kpi-card {
    background: #1f2937;
    border: 1px solid #374151;
    border-radius: 14px;
    padding: 1.2rem 1rem;
    position: relative; overflow: hidden;
  }
  .kpi-card::before {
    content: "";
    position: absolute; top: 0; left: 0;
    right: 0; height: 3px;
    border-radius: 14px 14px 0 0;
  }
  .kpi-card.red::before   { background: #e53935; }
  .kpi-card.gold::before  { background: #f9a825; }
  .kpi-card.blue::before  { background: #1565c0; }
  .kpi-card.green::before { background: #2e7d32; }
  .kpi-card.purple::before{ background: #6a1b9a; }
  .kpi-icon {
    font-size: 1.6rem; margin-bottom: 0.5rem;
  }
  .kpi-value {
    font-size: 1.7rem; font-weight: 800;
    color: #ffffff; line-height: 1;
    margin-bottom: 0.3rem;
  }
  .kpi-label {
    font-size: 0.75rem; color: #9ca3af;
    font-weight: 500; text-transform: uppercase;
    letter-spacing: 0.5px;
  }

  /* Section headers */
  .section-header {
    display: flex; align-items: center;
    gap: 10px; margin: 1.5rem 0 1rem;
  }
  .section-dot {
    width: 12px; height: 12px;
    border-radius: 50%; flex-shrink: 0;
  }
  .section-title {
    font-size: 1.1rem; font-weight: 700;
    color: #ffffff; margin: 0;
  }
  .section-sub {
    font-size: 0.82rem; color: #9ca3af;
    margin: 0; margin-left: auto;
  }

  /* Leaderboard rows */
  .lb-row {
    display: flex; align-items: center;
    gap: 12px; padding: 10px 14px;
    border-radius: 10px; margin-bottom: 6px;
    background: #1f2937;
    border: 1px solid #374151;
    transition: background 0.15s;
  }
  .lb-row:hover { background: #2d3748; }
  .lb-rank {
    font-size: 0.78rem; font-weight: 700;
    color: #9ca3af; min-width: 22px;
    text-align: center;
  }
  .lb-rank.gold   { color: #f9a825; font-size: 1rem; }
  .lb-rank.silver { color: #90a4ae; font-size: 1rem; }
  .lb-rank.bronze { color: #a1887f; font-size: 1rem; }
  .lb-avatar {
    width: 34px; height: 34px; border-radius: 50%;
    display: flex; align-items: center; justify-content: center;
    font-weight: 700; font-size: 0.78rem; flex-shrink: 0;
    color: white;
  }
  .lb-name { font-size: 0.9rem; font-weight: 600; color: #ffffff; }
  .lb-team { font-size: 0.75rem; color: #9ca3af; }
  .lb-stat { margin-left: auto; text-align: right; }
  .lb-stat-val { font-size: 1rem; font-weight: 800; color: #ffffff; }
  .lb-stat-sub { font-size: 0.72rem; color: #9ca3af; }

  /* Pill badges */
  .pill {
    display: inline-block;
    font-size: 0.72rem; font-weight: 600;
    padding: 2px 10px; border-radius: 20px;
    margin-right: 4px;
  }
  .pill-red    { background: #450a0a; color: #f87171; }
  .pill-gold   { background: #422006; color: #fbbf24; }
  .pill-blue   { background: #082f49; color: #60a5fa; }
  .pill-green  { background: #064e3b; color: #34d399; }
  .pill-purple { background: #2e1065; color: #c084fc; }

  /* Tab styling */
  .stTabs [data-baseweb="tab-list"] {
    background: #1f2937;
    border-radius: 12px; padding: 4px;
    gap: 2px;
  }
  .stTabs [data-baseweb="tab"] {
    border-radius: 10px; font-weight: 600;
    font-size: 0.85rem; padding: 8px 20px;
    color: #9ca3af;
  }
  .stTabs [aria-selected="true"] {
    background: #374151 !important;
    color: #ffffff !important;
    box-shadow: 0 1px 4px rgba(0,0,0,0.3);
  }

  /* Chart container */
  .chart-card {
    background: #1f2937; border-radius: 14px;
    border: 1px solid #374151;
    padding: 1.2rem; margin-bottom: 1rem;
  }
  .chart-title {
    font-size: 0.9rem; font-weight: 700;
    color: #ffffff; margin-bottom: 1rem;
  }

  /* Season trophy row */
  .trophy-row {
    display: flex; align-items: center;
    gap: 10px; padding: 10px 14px;
    border-radius: 10px; margin-bottom: 6px;
    border-left: 3px solid #f9a825;
    background: #1f2937;
  }
  .trophy-season {
    font-size: 0.8rem; font-weight: 700;
    color: #9ca3af; min-width: 60px;
  }
  .trophy-team {
    font-size: 0.92rem; font-weight: 700; color: #ffffff;
  }
  .trophy-record {
    margin-left: auto;
    font-size: 0.8rem; color: #9ca3af;
  }

  /* Dataframe styling */
  .stDataFrame {
    background: #1f2937;
  }
  
  /* Selectbox styling */
  .stSelectbox label {
    color: #ffffff !important;
  }
  
  /* Warning message styling */
  .stAlert {
    background-color: #1f2937;
    border: 1px solid #374151;
    color: #ffffff;
  }
</style>
""", unsafe_allow_html=True)

# ── Data loading ──────────────────────────────────────────────────────────────


@st.cache_data(ttl=300)
def load(query):
    conn = psycopg2.connect(
        host="localhost", port=5432, dbname="ipl_analytics",
        user="ipl_user", password="ipl_pass"
    )
    df = pd.read_sql(query, conn)
    conn.close()
    return df


batting = load(
    "SELECT * FROM analytics.dim_batting_records ORDER BY runs_rank")
bowling = load(
    "SELECT * FROM analytics.dim_bowling_records  ORDER BY wickets_rank")
team_seas = load(
    "SELECT * FROM analytics.fct_team_season_stats ORDER BY season, season_rank")
bat_season = load(
    "SELECT * FROM analytics.fct_batting_by_season ORDER BY season")

SEASONS = sorted(bat_season["season"].unique())

# ── Hero ──────────────────────────────────────────────────────────────────────

total_runs = int(batting["career_runs"].sum())
total_wickets = int(bowling["career_wickets"].sum())
total_players = len(batting)
total_matches = int(team_seas["matches_played"].sum() // 2)
total_seasons = len(SEASONS)

st.markdown(f"""
<div class="hero">
  <p class="hero-title">IPL <span>Analytics</span></p>
  <p class="hero-sub">16 seasons · 1,095 matches · 260,920 deliveries analysed</p>
  <span class="hero-badge">dbt warehouse</span>
  <span class="hero-badge">PostgreSQL</span>
  <span class="hero-badge">Cricsheet data</span>
  <span class="hero-badge">Built by Imasha Samarasinghe</span>
</div>
""", unsafe_allow_html=True)

# ── KPI cards ─────────────────────────────────────────────────────────────────

st.markdown(f"""
<div class="kpi-grid">
  <div class="kpi-card red">
    <div class="kpi-icon">🏏</div>
    <div class="kpi-value">{total_matches:,}</div>
    <div class="kpi-label">Matches played</div>
  </div>
  <div class="kpi-card gold">
    <div class="kpi-icon">🏆</div>
    <div class="kpi-value">{total_seasons}</div>
    <div class="kpi-label">IPL seasons</div>
  </div>
  <div class="kpi-card blue">
    <div class="kpi-icon">⚡</div>
    <div class="kpi-value">{total_runs:,}</div>
    <div class="kpi-label">Runs scored</div>
  </div>
  <div class="kpi-card green">
    <div class="kpi-icon">🎯</div>
    <div class="kpi-value">{total_wickets:,}</div>
    <div class="kpi-label">Wickets taken</div>
  </div>
  <div class="kpi-card purple">
    <div class="kpi-icon">👤</div>
    <div class="kpi-value">{total_players:,}</div>
    <div class="kpi-label">Players tracked</div>
  </div>
</div>
""", unsafe_allow_html=True)

# ── Tabs ──────────────────────────────────────────────────────────────────────

tab1, tab2, tab3, tab4 = st.tabs([
    "🏏  Batting",
    "🎯  Bowling",
    "🏆  Teams",
    "📈  Player spotlight"
])

# ═══════════════════════════════════════════════════════
# TAB 1 — BATTING
# ═══════════════════════════════════════════════════════
AVATAR_COLORS = [
    "#e53935", "#8e24aa", "#1e88e5", "#00897b",
    "#f4511e", "#6d4c41", "#3949ab", "#039be5"
]

with tab1:
    col_lb, col_chart = st.columns([1, 1.6])

    with col_lb:
        st.markdown("""
        <div class="section-header">
          <div class="section-dot" style="background:#e53935"></div>
          <p class="section-title">All-time run scorers</p>
          <p class="section-sub">Top 12</p>
        </div>""", unsafe_allow_html=True)

        rank_icons = {1: "🥇", 2: "🥈", 3: "🥉"}
        rank_classes = {1: "gold", 2: "silver", 3: "bronze"}

        for i, row in batting.head(12).iterrows():
            rank = int(row["runs_rank"])
            icon = rank_icons.get(rank, str(rank))
            cls = rank_classes.get(rank, "")
            color = AVATAR_COLORS[rank % len(AVATAR_COLORS)]
            initials = "".join([p[0]
                               for p in str(row["player_name"]).split()[:2]])
            st.markdown(f"""
            <div class="lb-row">
              <div class="lb-rank {cls}">{icon}</div>
              <div class="lb-avatar" style="background:{color}">{initials}</div>
              <div>
                <div class="lb-name">{row['player_name']}</div>
                <div class="lb-team">
                  <span class="pill pill-blue">SR {row['career_strike_rate']}</span>
                  <span class="pill pill-gold">{row['centuries']} tons</span>
                </div>
              </div>
              <div class="lb-stat">
                <div class="lb-stat-val">{int(row['career_runs']):,}</div>
                <div class="lb-stat-sub">runs</div>
              </div>
            </div>
            """, unsafe_allow_html=True)

    with col_chart:
        st.markdown("""
        <div class="section-header">
          <div class="section-dot" style="background:#e53935"></div>
          <p class="section-title">Strike rate vs runs</p>
          <p class="section-sub">bubble size = sixes hit</p>
        </div>""", unsafe_allow_html=True)

        fig = px.scatter(
            batting,
            x="career_runs", y="career_strike_rate",
            size="career_sixes", hover_name="player_name",
            color="centuries",
            color_continuous_scale=[
                [0, "#fce4ec"], [0.3, "#ef9a9a"],
                [0.7, "#e53935"], [1, "#b71c1c"]
            ],
            size_max=50,
            labels={
                "career_runs": "Career runs",
                "career_strike_rate": "Career strike rate",
                "centuries": "Centuries"
            },
        )
        fig.update_layout(
            plot_bgcolor="#1f2937", paper_bgcolor="#1f2937",
            font=dict(family="Inter, sans-serif", size=12, color="#ffffff"),
            coloraxis_colorbar=dict(
                title="100s", thickness=12, len=0.6,
                title_font_color="#ffffff", tickfont_color="#ffffff"
            ),
            margin=dict(t=10, b=40, l=40, r=20),
            xaxis=dict(showgrid=True, gridcolor="#374151",
                       zeroline=False, tickformat=",", color="#ffffff"),
            yaxis=dict(showgrid=True, gridcolor="#374151",
                       zeroline=False, color="#ffffff"),
        )
        fig.update_traces(
            marker=dict(line=dict(width=0.5, color="#1f2937"))
        )
        st.plotly_chart(fig, use_container_width=True)

        st.markdown("""
        <div class="section-header" style="margin-top:0.5rem">
          <div class="section-dot" style="background:#1e88e5"></div>
          <p class="section-title">Centuries & fifties comparison</p>
        </div>""", unsafe_allow_html=True)

        top15 = batting.head(15)
        fig2 = go.Figure()
        fig2.add_trace(go.Bar(
            name="Centuries",
            y=top15["player_name"], x=top15["centuries"],
            orientation="h", marker_color="#e53935",
        ))
        fig2.add_trace(go.Bar(
            name="Fifties",
            y=top15["player_name"], x=top15["half_centuries"],
            orientation="h", marker_color="#ef9a9a",
        ))
        fig2.update_layout(
            barmode="stack",
            plot_bgcolor="#1f2937", paper_bgcolor="#1f2937",
            font=dict(family="Inter, sans-serif", size=11, color="#ffffff"),
            legend=dict(orientation="h", y=1.08, font_color="#ffffff"),
            margin=dict(t=20, b=20, l=10, r=10),
            xaxis=dict(showgrid=True, gridcolor="#374151",
                       zeroline=False, color="#ffffff"),
            yaxis=dict(autorange="reversed", color="#ffffff"),
            height=300,
        )
        st.plotly_chart(fig2, use_container_width=True)


# ═══════════════════════════════════════════════════════
# TAB 2 — BOWLING
# ═══════════════════════════════════════════════════════

with tab2:
    col_lb2, col_chart2 = st.columns([1, 1.6])

    with col_lb2:
        st.markdown("""
        <div class="section-header">
          <div class="section-dot" style="background:#1e88e5"></div>
          <p class="section-title">All-time wicket takers</p>
          <p class="section-sub">Top 12</p>
        </div>""", unsafe_allow_html=True)

        for i, row in bowling.head(12).iterrows():
            rank = int(row["wickets_rank"])
            icon = rank_icons.get(rank, str(rank))
            cls = rank_classes.get(rank, "")
            color = AVATAR_COLORS[(rank + 3) % len(AVATAR_COLORS)]
            initials = "".join([p[0]
                               for p in str(row["player_name"]).split()[:2]])
            eco = f"{row['avg_economy_rate']:.2f}" if row['avg_economy_rate'] else "—"
            avg = f"{row['bowling_average']:.1f}" if row['bowling_average'] else "—"
            st.markdown(f"""
            <div class="lb-row">
              <div class="lb-rank {cls}">{icon}</div>
              <div class="lb-avatar" style="background:{color}">{initials}</div>
              <div>
                <div class="lb-name">{row['player_name']}</div>
                <div class="lb-team">
                  <span class="pill pill-blue">Eco {eco}</span>
                  <span class="pill pill-green">Avg {avg}</span>
                </div>
              </div>
              <div class="lb-stat">
                <div class="lb-stat-val">{int(row['career_wickets'])}</div>
                <div class="lb-stat-sub">wickets</div>
              </div>
            </div>
            """, unsafe_allow_html=True)

    with col_chart2:
        st.markdown("""
        <div class="section-header">
          <div class="section-dot" style="background:#1e88e5"></div>
          <p class="section-title">Economy rate vs wickets</p>
          <p class="section-sub">bubble size = dot ball %</p>
        </div>""", unsafe_allow_html=True)

        fig3 = px.scatter(
            bowling,
            x="career_wickets", y="avg_economy_rate",
            size="avg_dot_ball_pct", hover_name="player_name",
            color="bowling_average",
            color_continuous_scale=[
                [0, "#e3f2fd"], [0.4, "#42a5f5"],
                [0.8, "#1565c0"], [1, "#0d47a1"]
            ],
            size_max=40,
            labels={
                "career_wickets": "Career wickets",
                "avg_economy_rate": "Avg economy rate",
                "bowling_average": "Bowl avg"
            },
        )
        fig3.update_layout(
            plot_bgcolor="#1f2937", paper_bgcolor="#1f2937",
            font=dict(family="Inter, sans-serif", size=12, color="#ffffff"),
            margin=dict(t=10, b=40, l=40, r=20),
            xaxis=dict(showgrid=True, gridcolor="#374151",
                       zeroline=False, color="#ffffff"),
            yaxis=dict(showgrid=True, gridcolor="#374151",
                       zeroline=False, color="#ffffff"),
        )
        fig3.update_traces(
            marker=dict(line=dict(width=0.5, color="#1f2937"))
        )
        st.plotly_chart(fig3, use_container_width=True)

        st.markdown("""
        <div class="section-header" style="margin-top:0.5rem">
          <div class="section-dot" style="background:#00897b"></div>
          <p class="section-title">Top 10 — dot ball %</p>
          <p class="section-sub">min. 10 matches</p>
        </div>""", unsafe_allow_html=True)

        best_dot = bowling.nlargest(10, "avg_dot_ball_pct")
        fig4 = px.bar(
            best_dot,
            x="avg_dot_ball_pct", y="player_name",
            orientation="h", text="avg_dot_ball_pct",
            color="avg_dot_ball_pct",
            color_continuous_scale=["#e0f2f1", "#00897b", "#004d40"],
            labels={"avg_dot_ball_pct": "Dot %", "player_name": ""}
        )
        fig4.update_traces(
            texttemplate="%{text:.1f}%", textposition="outside"
        )
        fig4.update_layout(
            plot_bgcolor="#1f2937", paper_bgcolor="#1f2937",
            coloraxis_showscale=False,
            font=dict(family="Inter, sans-serif", size=11, color="#ffffff"),
            margin=dict(t=10, b=20, l=10, r=60),
            xaxis=dict(showgrid=False, zeroline=False, visible=False),
            yaxis=dict(autorange="reversed", color="#ffffff"),
            height=300,
        )
        st.plotly_chart(fig4, use_container_width=True)


# ═══════════════════════════════════════════════════════
# TAB 3 — TEAMS
# ═══════════════════════════════════════════════════════

with tab3:
    col_t1, col_t2 = st.columns([1, 1.4])

    with col_t1:
        st.markdown("""
        <div class="section-header">
          <div class="section-dot" style="background:#f9a825"></div>
          <p class="section-title">Season winners</p>
        </div>""", unsafe_allow_html=True)

        winners = team_seas[team_seas["season_rank"] == 1].sort_values(
            "season", ascending=False
        )
        for _, row in winners.iterrows():
            st.markdown(f"""
            <div class="trophy-row">
              <div class="trophy-season">{row['season']}</div>
              <div>
                <div class="trophy-team">🏆 {row['team']}</div>
              </div>
              <div class="trophy-record">
                {int(row['wins'])}W / {int(row['matches_played'])} matches
                &nbsp;·&nbsp; {row['win_rate_pct']}%
              </div>
            </div>
            """, unsafe_allow_html=True)

    with col_t2:
        st.markdown("""
        <div class="section-header">
          <div class="section-dot" style="background:#f9a825"></div>
          <p class="section-title">All-time win rate by franchise</p>
        </div>""", unsafe_allow_html=True)

        team_overall = (
            team_seas.groupby("team")
            .agg(wins=("wins", "sum"), matches=("matches_played", "sum"))
            .reset_index()
        )
        team_overall["win_rate"] = round(
            team_overall["wins"] / team_overall["matches"] * 100, 1
        )
        team_overall = team_overall.sort_values("win_rate", ascending=True)

        fig5 = px.bar(
            team_overall,
            x="win_rate", y="team",
            orientation="h", text="win_rate",
            color="win_rate",
            color_continuous_scale=[
                [0, "#fff8e1"], [0.5, "#f9a825"], [1, "#e65100"]
            ],
            labels={"win_rate": "Win rate %", "team": ""}
        )
        fig5.update_traces(
            texttemplate="%{text}%", textposition="outside"
        )
        fig5.update_layout(
            plot_bgcolor="#1f2937", paper_bgcolor="#1f2937",
            coloraxis_showscale=False,
            font=dict(family="Inter, sans-serif", size=11, color="#ffffff"),
            margin=dict(t=10, b=20, l=10, r=60),
            xaxis=dict(showgrid=False, zeroline=False,
                       visible=False, range=[0, 90]),
            yaxis=dict(color="#ffffff"),
            height=420,
        )
        st.plotly_chart(fig5, use_container_width=True)


# ═══════════════════════════════════════════════════════
# TAB 4 — PLAYER SPOTLIGHT
# ═══════════════════════════════════════════════════════

with tab4:
    players = sorted(bat_season["player_name"].unique())
    default = players.index("V Kohli") if "V Kohli" in players else 0

    col_sel, _ = st.columns([1, 2])
    with col_sel:
        selected = st.selectbox("Choose a player", players, index=default)

    pdf = bat_season[bat_season["player_name"]
                     == selected].sort_values("season")

    if pdf.empty:
        st.warning("No data found.")
    else:
        total = int(pdf["season_runs"].sum())
        best = int(pdf["season_runs"].max())
        tons = int(pdf["centuries"].sum())
        avg_sr = round(float(pdf["avg_strike_rate"].mean()), 1)
        seas_ct = len(pdf)
        sixes = int(pdf["sixes"].sum())

        st.markdown(f"""
        <div class="kpi-grid" style="grid-template-columns: repeat(6,1fr); margin-top:1rem">
          <div class="kpi-card red">
            <div class="kpi-icon">⚡</div>
            <div class="kpi-value">{total:,}</div>
            <div class="kpi-label">Career runs</div>
          </div>
          <div class="kpi-card gold">
            <div class="kpi-icon">🏅</div>
            <div class="kpi-value">{best}</div>
            <div class="kpi-label">Best season</div>
          </div>
          <div class="kpi-card blue">
            <div class="kpi-icon">💯</div>
            <div class="kpi-value">{tons}</div>
            <div class="kpi-label">Centuries</div>
          </div>
          <div class="kpi-card green">
            <div class="kpi-icon">🎯</div>
            <div class="kpi-value">{avg_sr}</div>
            <div class="kpi-label">Avg strike rate</div>
          </div>
          <div class="kpi-card purple">
            <div class="kpi-icon">📅</div>
            <div class="kpi-value">{seas_ct}</div>
            <div class="kpi-label">Seasons played</div>
          </div>
          <div class="kpi-card red">
            <div class="kpi-icon">💥</div>
            <div class="kpi-value">{sixes}</div>
            <div class="kpi-label">Sixes</div>
          </div>
        </div>
        """, unsafe_allow_html=True)

        col_a, col_b = st.columns(2)

        with col_a:
            st.markdown(f"""
            <div class="section-header">
              <div class="section-dot" style="background:#e53935"></div>
              <p class="section-title">{selected} — runs by season</p>
            </div>""", unsafe_allow_html=True)

            fig6 = go.Figure()
            fig6.add_trace(go.Bar(
                x=pdf["season"], y=pdf["season_runs"],
                marker=dict(
                    color=pdf["season_runs"],
                    colorscale=[[0, "#fce4ec"], [
                        0.5, "#e53935"], [1, "#b71c1c"]],
                    showscale=False,
                    line=dict(width=0)
                ),
                text=pdf["season_runs"],
                textposition="outside",
            ))
            fig6.update_layout(
                plot_bgcolor="#1f2937", paper_bgcolor="#1f2937",
                font=dict(family="Inter, sans-serif",
                          size=11, color="#ffffff"),
                margin=dict(t=10, b=30, l=30, r=10),
                xaxis=dict(showgrid=False, zeroline=False, color="#ffffff"),
                yaxis=dict(showgrid=True, gridcolor="#374151",
                           zeroline=False, color="#ffffff"),
                height=280,
            )
            st.plotly_chart(fig6, use_container_width=True)

        with col_b:
            st.markdown(f"""
            <div class="section-header">
              <div class="section-dot" style="background:#1e88e5"></div>
              <p class="section-title">Strike rate trend</p>
            </div>""", unsafe_allow_html=True)

            fig7 = go.Figure()
            fig7.add_trace(go.Scatter(
                x=pdf["season"], y=pdf["avg_strike_rate"],
                mode="lines+markers+text",
                line=dict(color="#1e88e5", width=2.5),
                marker=dict(size=8, color="#1e88e5",
                            line=dict(width=2, color="#1f2937")),
                text=pdf["avg_strike_rate"].round(1),
                textposition="top center",
                fill="tozeroy",
                fillcolor="rgba(30,136,229,0.08)",
            ))
            fig7.update_layout(
                plot_bgcolor="#1f2937", paper_bgcolor="#1f2937",
                font=dict(family="Inter, sans-serif",
                          size=11, color="#ffffff"),
                margin=dict(t=10, b=30, l=30, r=10),
                xaxis=dict(showgrid=False, zeroline=False, color="#ffffff"),
                yaxis=dict(showgrid=True, gridcolor="#374151",
                           zeroline=False, color="#ffffff"),
                height=280,
            )
            st.plotly_chart(fig7, use_container_width=True)

        st.markdown("""
        <div class="section-header">
          <div class="section-dot" style="background:#8e24aa"></div>
          <p class="section-title">Season-by-season breakdown</p>
        </div>""", unsafe_allow_html=True)

        st.dataframe(
            pdf[[
                "season", "innings", "season_runs", "batting_average",
                "avg_strike_rate", "centuries", "half_centuries", "sixes", "fours"
            ]].rename(columns={
                "season": "Season", "innings": "Inn",
                "season_runs": "Runs", "batting_average": "Avg",
                "avg_strike_rate": "SR", "centuries": "100s",
                "half_centuries": "50s", "sixes": "6s", "fours": "4s"
            }).reset_index(drop=True),
            use_container_width=True, hide_index=True
        )

# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown("""
<div style="text-align:center; padding: 2rem 0 0.5rem;
     font-size: 0.78rem; color: #9ca3af; border-top: 1px solid #374151; margin-top: 1rem;">
  IPL Analytics · dbt + PostgreSQL + Streamlit · Data: Cricsheet.org
</div>
""", unsafe_allow_html=True)
