select
    case
        when population_municipale_2022 < 10000 then '< 10k'
        when population_municipale_2022 < 30000 then '10k - 30k'
        when population_municipale_2022 < 100000 then '30k - 100k'
        else '100k et +'
    end as tranche_population,
    alliance_group,
    count(*) as n_communes,
    round(avg(pct_exprimes_t2), 2) as moyenne_pct_exprimes_t2,
    round(avg(gagnante_t2) * 100, 2) as taux_victoire_pct,
    round(avg(delta_vs_t1_total_left), 2) as delta_moyen_vs_t1_total_left
from mart_left_lfi_contest_communes
where alliance_group in ('alliance_avec_lfi', 'alliance_sans_lfi')
group by 1, 2
order by 1, 2;
