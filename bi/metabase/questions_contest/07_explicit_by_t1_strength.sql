select
    case
        when t1_total_left_pct_exprimes < 40 then '< 40'
        when t1_total_left_pct_exprimes < 50 then '40 - 50'
        when t1_total_left_pct_exprimes < 60 then '50 - 60'
        else '60 et +'
    end as force_gauche_t1,
    alliance_group,
    count(*) as n_communes,
    round(avg(pct_exprimes_t2), 2) as moyenne_pct_exprimes_t2,
    round(avg(gagnante_t2) * 100, 2) as taux_victoire_pct,
    round(avg(delta_vs_t1_total_left), 2) as delta_moyen_vs_t1_total_left
from mart_left_lfi_contest_communes
where alliance_group in ('alliance_avec_lfi', 'alliance_sans_lfi')
group by 1, 2
order by 1, 2;
