select
    alliance_group,
    code_commune,
    libelle_commune,
    code_departement,
    population_municipale_2022,
    t1_total_left_pct_exprimes,
    pct_exprimes_t2,
    delta_vs_t1_total_left,
    delta_voix_vs_t1_total_left,
    n_listes_t2_total,
    head_is_outgoing_mayor,
    libelle_liste_t2,
    source_codes_t1
from mart_left_lfi_contest_communes
where alliance_group in ('alliance_avec_lfi', 'alliance_sans_lfi')
  and t1_total_left_pct_exprimes >= 50
  and gagnante_t2 = 0
order by alliance_group, t1_total_left_pct_exprimes desc, libelle_commune;
