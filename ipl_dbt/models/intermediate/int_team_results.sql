with matches as (

    select * from {{ ref('stg_matches') }}

),

-- Each match has two teams — unpivot so each team gets its own row
team_results as (

    -- Team 1
    select
        match_id,
        match_date,
        season,
        venue,
        team1                                           as team,
        team2                                           as opponent,
        toss_winner,
        toss_decision,
        winner,
        result,
        result_margin,
        was_super_over,
        case when winner = team1 then 1 else 0 end      as won,
        case when winner = team1 then 0 else 1 end      as lost,
        case when toss_winner = team1 then 1 else 0 end as won_toss
    from matches

    union all

    -- Team 2
    select
        match_id,
        match_date,
        season,
        venue,
        team2                                           as team,
        team1                                           as opponent,
        toss_winner,
        toss_decision,
        winner,
        result,
        result_margin,
        was_super_over,
        case when winner = team2 then 1 else 0 end      as won,
        case when winner = team2 then 0 else 1 end      as lost,
        case when toss_winner = team2 then 1 else 0 end as won_toss
    from matches

)

select * from team_results