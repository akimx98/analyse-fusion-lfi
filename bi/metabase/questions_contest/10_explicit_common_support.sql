with base as (
    select
        alliance_group,
        pct_exprimes_t2,
        gagnante_t2,
        delta_vs_t1_total_left,
        case
            when population_municipale_2022 < 30000 then 'small'
            when population_municipale_2022 < 100000 then 'mid'
            else 'large'
        end as pop_bin,
        case
            when t1_total_left_pct_exprimes < 45 then 'low'
            when t1_total_left_pct_exprimes < 55 then 'mid'
            else 'high'
        end as t1_bin,
        case
            when t1_left_fragmentation_margin_pct < 20 then 'frag_low'
            when t1_left_fragmentation_margin_pct < 30 then 'frag_mid'
            else 'frag_high'
        end as frag_bin
    from mart_left_lfi_contest_communes
    where alliance_group in ('alliance_avec_lfi', 'alliance_sans_lfi')
),
strata as (
    select
        pop_bin,
        t1_bin,
        frag_bin,
        sum(case when alliance_group = 'alliance_avec_lfi' then 1 else 0 end) as n_lfi,
        sum(case when alliance_group = 'alliance_sans_lfi' then 1 else 0 end) as n_non_lfi
    from base
    group by 1, 2, 3
    having n_lfi > 0 and n_non_lfi > 0
),
common as (
    select b.*
    from base b
    join strata s
      on b.pop_bin = s.pop_bin
     and b.t1_bin = s.t1_bin
     and b.frag_bin = s.frag_bin
),
agg as (
    select
        pop_bin,
        t1_bin,
        frag_bin,
        alliance_group,
        count(*) as n,
        avg(pct_exprimes_t2) as mean_pct,
        avg(gagnante_t2) as mean_win,
        avg(delta_vs_t1_total_left) as mean_delta
    from common
    group by 1, 2, 3, 4
),
pairs as (
    select
        a.pop_bin,
        a.t1_bin,
        a.frag_bin,
        a.n + b.n as weight,
        a.mean_pct - b.mean_pct as diff_pct,
        a.mean_win - b.mean_win as diff_win,
        a.mean_delta - b.mean_delta as diff_delta
    from agg a
    join agg b
      on a.pop_bin = b.pop_bin
     and a.t1_bin = b.t1_bin
     and a.frag_bin = b.frag_bin
    where a.alliance_group = 'alliance_avec_lfi'
      and b.alliance_group = 'alliance_sans_lfi'
)
select
    count(*) as n_strates_en_support_commun,
    sum(weight) as communes_ponderees_en_support_commun,
    round(sum(weight * diff_pct) / sum(weight), 2) as ecart_pondere_pct_exprimes_t2,
    round(sum(weight * diff_win) / sum(weight) * 100, 2) as ecart_pondere_taux_victoire_pts,
    round(sum(weight * diff_delta) / sum(weight), 2) as ecart_pondere_delta_vs_t1_total_left
from pairs;
