# 🏏 IPL Analytics — Data Warehouse

An analytical data warehouse built on 16 seasons of IPL ball-by-ball data,
modelled with dbt and visualised with Streamlit.

![Dashboard](assets/png1.png)
![Dashboard](assets/png2.png)
![Dashboard](assets/png3.png)
![Dashboard](assets/png4.png)

## Architecture

```
Cricsheet CSVs → PostgreSQL (raw) → dbt staging → dbt intermediate → dbt marts → Streamlit
```

## Tech stack

| Layer | Tool |
|---|---|
| Source data | Cricsheet.org (260,920 deliveries) |
| Storage | PostgreSQL via Docker |
| Transformation | dbt (3-layer architecture) |
| Testing | dbt data tests (20+ assertions) |
| Dashboard | Streamlit + Plotly |

## dbt model layers

- **Staging** — `stg_deliveries`, `stg_matches` — clean and type-cast raw data
- **Intermediate** — `int_batting_stats`, `int_bowling_stats`, `int_team_results`
- **Marts** — `dim_batting_records`, `dim_bowling_records`, `fct_team_season_stats`, `fct_batting_by_season`

## What it answers

- All-time top run scorers and wicket takers
- Season-by-season player performance trends
- Team win rates across all 16 seasons
- Economy rate vs wickets scatter for bowlers

## Run locally

```bash
git clone https://github.com/Imasha-Samarasinghe/ipl-analytics-warehouse
cd ipl-analytics
python -m venv venv && venv\Scripts\activate
pip install -r requirements.txt
docker-compose up -d
python scripts/load_raw.py
cd ipl_dbt && dbt run && dbt test
streamlit run scripts/cricket_dashboard.py
```