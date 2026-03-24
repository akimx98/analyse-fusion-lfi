select count(*) as n_alliances_explicites_avec_lfi
from mart_left_lfi_contest_communes
where alliance_group = 'alliance_avec_lfi';
