import pandas as pd
import psycopg2
from psycopg2.extras import execute_values
import os

# database connection configs
DB = dict(
    host="localhost", port=5432,
    dbname="ipl_analytics",
    user="ipl_user", password="ipl_pass"
)
# connecting to postgre
conn = psycopg2.connect(**DB)
cur = conn.cursor()

# Replace string 'NaN' with proper None (NULL) in both dataframes
matches = matches.replace('NaN', None)
deliveries = deliveries.replace('NaN', None)


def load_table(df, table_name, create_sql):
    print(f"Loading {table_name}...")
    cur.execute(f"DROP TABLE IF EXISTS {table_name} CASCADE;")
    cur.execute(create_sql)

    # Replace NaN with None so Postgres gets NULL
    df = df.where(pd.notnull(df), None)
    # CONVERT DATAFRAME INTO ROW TUPLES
    rows = list(df.itertuples(index=False, name=None))
    cols = ", ".join(df.columns)
    execute_values(cur, f"INSERT INTO {table_name} ({cols}) VALUES %s", rows)
    conn.commit()
    print(f"  ✅ {len(df):,} rows loaded into {table_name}")


matches = pd.read_csv("raw_data/matches.csv")

load_table(matches, "raw_matches", """
    CREATE TABLE raw_matches (
        id              INTEGER,
        season          VARCHAR(20),
        city            VARCHAR(100),
        date            VARCHAR(20),
        match_type      VARCHAR(50),
        player_of_match VARCHAR(100),
        venue           VARCHAR(200),
        team1           VARCHAR(100),
        team2           VARCHAR(100),
        toss_winner     VARCHAR(100),
        toss_decision   VARCHAR(20),
        winner          VARCHAR(100),
        result          VARCHAR(50),
        result_margin   NUMERIC,
        target_runs     NUMERIC,
        target_overs    NUMERIC,
        super_over      VARCHAR(5),
        method          VARCHAR(50),
        umpire1         VARCHAR(100),
        umpire2         VARCHAR(100)
    );
""")

deliveries = pd.read_csv("raw_data/deliveries.csv")

load_table(deliveries, "raw_deliveries", """
    CREATE TABLE raw_deliveries (
        match_id         INTEGER,
        inning           INTEGER,
        batting_team     VARCHAR(100),
        bowling_team     VARCHAR(100),
        over             INTEGER,
        ball             INTEGER,
        batter           VARCHAR(100),
        bowler           VARCHAR(100),
        non_striker      VARCHAR(100),
        batsman_runs     INTEGER,
        extra_runs       INTEGER,
        total_runs       INTEGER,
        extras_type      VARCHAR(30),
        is_wicket        INTEGER,
        player_dismissed VARCHAR(100),
        dismissal_kind   VARCHAR(50),
        fielder          VARCHAR(100)
    );
""")

cur.close()
conn.close()
print("\nAll done! Raw data is in PostgreSQL.")
