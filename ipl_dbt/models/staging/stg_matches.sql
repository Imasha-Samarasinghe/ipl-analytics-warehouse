with source as (

    select * from {{ source('raw', 'raw_matches') }}

),

cleaned as (

    select
        -- Key
        id                                      as match_id,

        -- When & where
        cast(date as date)                      as match_date,
        season,
        city,
        venue,
        match_type,

        -- Teams
        team1,
        team2,

        -- Toss
        toss_winner,
        toss_decision,

        -- Did the toss winner also win the match?
        case
            when toss_winner = winner then 1
            else 0
        end                                     as toss_winner_won_match,

        -- Result
        winner,
        result,
        result_margin,
        target_runs,
        target_overs,

        -- Win type flags
        case
            when result = 'runs'    then 1 else 0
        end                                     as won_by_runs,
        case
            when result = 'wickets' then 1 else 0
        end                                     as won_by_wickets,

        -- Super over flag
        case
            when super_over = 'yes' then 1 else 0
        end                                     as was_super_over,

        -- Method (D/L etc.)
        method,

        -- Awards & officials
        player_of_match,
        umpire1,
        umpire2

    from source
    -- Filter to regular season + playoff matches only
    where winner is not null

)

select * from cleaned