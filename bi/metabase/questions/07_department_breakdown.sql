select
    code_departement,
    broad_lfi_group,
    count(*) as n_communes,
    round(avg(pct_exprimes_t2), 2) as moyenne_pct_exprimes_t2,
    round(avg(gagnante_t2) * 100, 2) as taux_victoire_pct
from mart_left_lfi_communes_t2
group by 1, 2
having count(*) >= 3
order by n_communes desc, code_departement, broad_lfi_group;
