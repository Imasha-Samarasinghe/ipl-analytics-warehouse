with deliveries as (

    select * from {{ ref('stg_deliveries') }}

),

matches as (

    select match_id, match_date, season from {{ ref('stg_matches') }}

),

batting as (

    select
        d.match_id,
        m.season,
        m.match_date,
        d.inning,
        d.batting_team,
        d.batter,

        -- Runs
        sum(d.batsman_runs)                             as runs_scored,
        sum(d.is_boundary)                              as boundaries,
        sum(d.is_four)                                  as fours,
        sum(d.is_six)                                   as sixes,

        -- Balls faced (exclude wides — batter doesn't face wides)
        sum(d.is_legal_delivery)                        as balls_faced,

        -- Dot balls the batter personally scored 0 off
        sum(case when d.batsman_runs = 0
                  and d.is_wide = 0     then 1 else 0
            end)                                        as dot_balls,

        -- Was this batter dismissed?
        max(d.is_wicket)                                as was_dismissed,
        max(d.dismissal_kind)                           as dismissal_kind

    from deliveries d
    left join matches m on d.match_id = m.match_id
    group by
        d.match_id, m.season, m.match_date,
        d.inning, d.batting_team, d.batter

),

with_strike_rate as (

    select
        *,
        -- Strike rate = (runs / balls faced) * 100
        case
            when balls_faced > 0
            then round((runs_scored::numeric / balls_faced) * 100, 2)
            else 0
        end                                             as strike_rate,

        -- 50s and 100s flags
        case when runs_scored >= 100 then 1 else 0 end  as is_century,
        case when runs_scored >= 50
              and runs_scored < 100 then 1 else 0 end   as is_half_century

    from batting

)

select * from with_strike_rate