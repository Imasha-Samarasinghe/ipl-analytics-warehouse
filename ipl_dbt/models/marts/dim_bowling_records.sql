with bowling as (

    select * from {{ ref('int_bowling_stats') }}

),

career_stats as (

    select
        bowler                                          as player_name,

        count(*)                                        as matches,
        sum(overs_bowled)                               as career_overs,
        sum(wickets_taken)                              as career_wickets,
        sum(runs_conceded)                              as career_runs_conceded,

        round(avg(economy_rate)::numeric, 2)            as avg_economy_rate,

        -- Bowling average: total runs / total wickets
        case
            when sum(wickets_taken) > 0
            then round(
                sum(runs_conceded)::numeric / sum(wickets_taken), 2
            )
            else null
        end                                             as bowling_average,

        -- Best bowling: most wickets in a single match
        max(wickets_taken)                              as best_wickets,
        sum(is_five_wicket_haul)                        as five_wicket_hauls,
        sum(dot_balls)                                  as career_dot_balls,

        round(avg(dot_ball_pct)::numeric, 1)            as avg_dot_ball_pct,

        count(distinct season)                          as seasons_played

    from bowling
    group by bowler

)

select
    player_name,
    matches,
    round(career_overs::numeric, 1)                     as career_overs,
    career_wickets,
    career_runs_conceded,
    avg_economy_rate,
    bowling_average,
    best_wickets,
    five_wicket_hauls,
    career_dot_balls,
    avg_dot_ball_pct,
    seasons_played,

    -- Global rank by wickets
    rank() over (order by career_wickets desc)          as wickets_rank

from career_stats
where matches >= 10
order by career_wickets desc