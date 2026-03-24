select count(*) as n_alliances_explicites_sans_lfi
from mart_left_lfi_contest_communes
where alliance_group = 'alliance_sans_lfi';
