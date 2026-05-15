with results as (

    select * from {{ ref('int_team_results') }}

),

season_stats as (

    select
        team,
        season,

        count(*)                                        as matches_played,
        sum(won)                                        as wins,
        sum(lost)                                       as losses,

        round(
            sum(won)::numeric / count(*) * 100, 1
        )                                               as win_rate_pct,

        -- Toss analysis
        sum(won_toss)                                   as toss_wins,
        sum(case when won_toss = 1
                  and won = 1 then 1 else 0 end)        as won_toss_and_match,

        -- Super overs
        sum(was_super_over)                             as super_overs

    from results
    group by team, season

)

select
    team,
    season,
    matches_played,
    wins,
    losses,
    win_rate_pct,
    toss_wins,
    won_toss_and_match,
    super_overs,

    -- Rank teams within each season by win rate
    rank() over (
        partition by season
        order by win_rate_pct desc
    )                                                   as season_rank

from season_stats
order by season, season_rank