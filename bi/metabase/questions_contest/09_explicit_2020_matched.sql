select
    alliance_group,
    sum(case when has_2020_t2 = 1 then 1 else 0 end) as n_communes_avec_t2_2020,
    round(avg(case when has_2020_t2 = 1 then pct_exprimes_t2 end), 2) as moyenne_pct_exprimes_t2_2026,
    round(avg(case when has_2020_t2 = 1 then gagnante_t2 end) * 100, 2) as taux_victoire_t2_2026_pct,
    round(avg(case when has_2020_t2 = 1 then best_left_pct_exprimes_t2_2020 end), 2) as moyenne_pct_exprimes_t2_2020,
    round(avg(case when has_2020_t2 = 1 then left_win_t2_2020 end) * 100, 2) as taux_victoire_t2_2020_pct,
    round(avg(case when has_2020_t2 = 1 then delta_vs_2020_best_left_t2_pct end), 2) as delta_moyen_2026_vs_2020_pts,
    round(avg(case when has_2020_t2 = 1 then ratio_voix_t2_vs_t1_total_left end), 3) as ratio_moyen_voix_t2_vs_t1_2026
from mart_left_lfi_contest_communes
where alliance_group in ('alliance_avec_lfi', 'alliance_sans_lfi')
group by 1
order by 1;
