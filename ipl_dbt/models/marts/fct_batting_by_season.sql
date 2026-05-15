with batting as (

    select * from {{ ref('int_batting_stats') }}

),

season_stats as (

    select
        batter                                          as player_name,
        season,

        count(*)                                        as innings,
        sum(runs_scored)                                as season_runs,
        max(runs_scored)                                as highest_score,
        round(avg(strike_rate)::numeric, 1)             as avg_strike_rate,
        sum(is_century)                                 as centuries,
        sum(is_half_century)                            as half_centuries,
        sum(sixes)                                      as sixes,
        sum(fours)                                      as fours,

        round(avg(
            case when was_dismissed = 1
            then runs_scored end
        )::numeric, 2)                                  as batting_average,

        -- Rank within season
        rank() over (
            partition by season
            order by sum(runs_scored) desc
        )                                               as season_runs_rank

    from batting
    group by batter, season

)

select * from season_stats
where innings >= 5
order by season, season_runs_rank