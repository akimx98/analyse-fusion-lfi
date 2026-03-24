select
    broad_lfi_group,
    count(*) as n_communes
from mart_left_lfi_communes_t2
group by 1
order by 1;
