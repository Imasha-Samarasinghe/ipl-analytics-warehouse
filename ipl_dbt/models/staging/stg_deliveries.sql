with source as (

    select
        *,
        -- 'NaN' is a string written by pandas, not a real NULL
        -- nullif converts it to proper SQL NULL so downstream checks work
        nullif(extras_type, 'NaN') as extras_type_clean
    from {{ source('raw', 'raw_deliveries') }}

),

cleaned as (

    select
        -- Keys
        match_id,
        inning,

        -- Teams
        batting_team,
        bowling_team,

        -- Ball position
        over                                                        as over_number,
        ball                                                        as ball_number,
        cast(over as varchar) || '.' || cast(ball as varchar)       as over_ball,

        -- Players
        batter,
        bowler,
        non_striker,

        -- Runs
        batsman_runs,
        extra_runs,
        total_runs,

        -- Use the cleaned extras_type everywhere
        extras_type_clean                                           as extras_type,

        -- Extra type flags
        case when extras_type_clean = 'wides'   then 1 else 0 end  as is_wide,
        case when extras_type_clean = 'noballs' then 1 else 0 end  as is_no_ball,

        -- Legal delivery = not a wide (batter faces all other deliveries)
        case when extras_type_clean is null
              or extras_type_clean in ('legbyes', 'byes', 'noballs', 'penalty')
             then 1 else 0 end                                      as is_legal_delivery,

        -- Batting flags
        case when batsman_runs = 4               then 1 else 0 end  as is_four,
        case when batsman_runs = 6               then 1 else 0 end  as is_six,
        case when batsman_runs in (4, 6)         then 1 else 0 end  as is_boundary,

        -- Dot ball = batter scored 0 AND it was not a wide
        case when batsman_runs = 0
              and extras_type_clean != 'wides'   then 1 else 0 end  as is_dot_ball,

        -- Wicket info
        is_wicket,
        player_dismissed,
        nullif(dismissal_kind, 'NaN')                               as dismissal_kind,
        nullif(fielder, 'NaN')                                      as fielder

    from source

)

select * from cleaned