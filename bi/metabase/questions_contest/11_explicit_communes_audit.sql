select
    alliance_group,
    code_commune,
    libelle_commune,
    code_departement,
    population_municipale_2022,
    t1_total_left_pct_exprimes,
    pct_exprimes_t2,
    delta_vs_t1_total_left,
    ratio_voix_t2_vs_t1_total_left,
    gagnante_t2,
    head_is_outgoing_mayor,
    best_left_pct_exprimes_t2_2020,
    delta_vs_2020_best_left_t2_pct,
    libelle_liste_t2,
    source_codes_t1
from mart_left_lfi_contest_communes
where alliance_group in ('alliance_avec_lfi', 'alliance_sans_lfi')
order by alliance_group, population_municipale_2022 desc, libelle_commune;
