select
    alliance_group,
    case
        when t2_is_duel = 1 then 'duel'
        else '3 listes ou plus'
    end as configuration_second_tour,
    count(*) as n_communes,
    round(avg(pct_exprimes_t2), 2) as moyenne_pct_exprimes_t2,
    round(avg(gagnante_t2) * 100, 2) as taux_victoire_pct,
    round(avg(delta_vs_t1_total_left), 2) as delta_moyen_vs_t1_total_left
from mart_left_lfi_contest_communes
where alliance_group in ('alliance_avec_lfi', 'alliance_sans_lfi')
group by 1, 2
order by 1, 2;
