with deliveries as (

    select * from {{ ref('stg_deliveries') }}

),

matches as (

    select match_id, match_date, season from {{ ref('stg_matches') }}

),

bowling as (

    select
        d.match_id,
        m.season,
        m.match_date,
        d.inning,
        d.bowling_team,
        d.bowler,

        -- Legal deliveries count toward overs
        sum(d.is_legal_delivery)                        as legal_deliveries,
        sum(d.total_runs)                               as runs_conceded,
        sum(d.is_wicket)                                as wickets_taken,
        sum(d.is_dot_ball)                              as dot_balls,
        sum(d.is_wide)                                  as wides,
        sum(d.is_no_ball)                               as no_balls,
        sum(d.is_four)                                  as fours_conceded,
        sum(d.is_six)                                   as sixes_conceded

    from deliveries d
    left join matches m on d.match_id = m.match_id
    group by
        d.match_id, m.season, m.match_date,
        d.inning, d.bowling_team, d.bowler

),

with_economy as (

    select
        *,
        -- Overs = legal deliveries / 6 (e.g. 24 deliveries = 4.0 overs)
        round(legal_deliveries::numeric / 6, 2)         as overs_bowled,

        -- Economy rate = runs per over
        case
            when legal_deliveries > 0
            then round(
                (runs_conceded::numeric / legal_deliveries) * 6, 2
            )
            else null
        end                                             as economy_rate,

        -- Bowling average = runs conceded / wickets taken
        case
            when wickets_taken > 0
            then round(runs_conceded::numeric / wickets_taken, 2)
            else null
        end                                             as bowling_average,

        -- 5-wicket haul flag
        case when wickets_taken >= 5 then 1 else 0 end  as is_five_wicket_haul,

        -- Dot ball percentage
        case
            when legal_deliveries > 0
            then round(
                (dot_balls::numeric / legal_deliveries) * 100, 1
            )
            else 0
        end                                             as dot_ball_pct

    from bowling

)

select * from with_economy