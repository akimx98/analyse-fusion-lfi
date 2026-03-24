select
    broad_lfi_group,
    round(avg(pct_exprimes_t2), 2) as moyenne_pct_exprimes_t2
from mart_left_lfi_communes_t2
group by 1
order by 1;
