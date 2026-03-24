select
    broad_lfi_group,
    round(avg(gagnante_t2) * 100, 2) as taux_victoire_pct
from mart_left_lfi_communes_t2
group by 1
order by 1;
