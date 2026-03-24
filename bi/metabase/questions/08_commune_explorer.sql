select
    code_commune,
    libelle_commune,
    code_departement,
    t1_left_count,
    t1_lfi_count,
    t1_non_lfi_left_count,
    t2_left_count,
    t2_lfi_count,
    t2_non_lfi_left_count,
    best_left_t2_label,
    best_left_t2_nuance,
    best_left_t2_pct_exprimes,
    best_left_t2_gagnante,
    alliance_group,
    broad_lfi_group,
    surviving_left_label,
    surviving_left_source_codes_t1,
    libelle_densite_2025,
    categorie_aav2020,
    population_municipale_2022,
    revenu_fiscal_reference_moyen_par_foyer
from mart_left_lfi_explorer_communes
where t1_has_left = 1
order by
    best_left_t2_pct_exprimes is null,
    best_left_t2_pct_exprimes desc,
    libelle_commune;
