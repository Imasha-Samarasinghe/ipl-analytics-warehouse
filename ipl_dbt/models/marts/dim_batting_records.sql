with batting as (

    select * from {{ ref('int_batting_stats') }}

),

career_stats as (

    select
        batter                                          as player_name,

        count(*)                                        as innings,
        sum(runs_scored)                                as career_runs,
        max(runs_scored)                                as highest_score,
        round(avg(
            case when was_dismissed = 1
            then runs_scored end
        )::numeric, 2)                                  as batting_average,
        round(avg(strike_rate)::numeric, 1)             as career_strike_rate,

        sum(is_century)                                 as centuries,
        sum(is_half_century)                            as half_centuries,
        sum(fours)                                      as career_fours,
        sum(sixes)                                      as career_sixes,
        sum(was_dismissed)                              as times_dismissed,

        count(distinct season)                          as seasons_played,
        min(season)                                     as first_season,
        max(season)                                     as last_season

    from batting
    group by batter

)

select
    player_name,
    innings,
    career_runs,
    highest_score,
    batting_average,
    career_strike_rate,
    centuries,
    half_centuries,
    career_fours,
    career_sixes,
    seasons_played,
    first_season,
    last_season,

    -- Global rank by runs
    rank() over (order by career_runs desc)             as runs_rank

from career_stats
where innings >= 10  -- filter out players with very few appearances
order by career_runs desc