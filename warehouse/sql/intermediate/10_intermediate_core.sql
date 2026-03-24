create or replace table intermediate.int_communes as
select
    cog.code_commune,
    cog.libelle_commune,
    cog.type_commune,
    cog.code_region,
    cog.code_departement,
    cog.code_arrondissement,
    cog.code_canton,
    cog.code_commune_parent,
    cog.code_collectivite,
    cog.tncc,
    cog.ncc,
    cog.nccenr,
    aav.code_aav2020,
    aav.libelle_aav2020,
    aav.categorie_aav2020,
    dens.densite_code as code_densite_2025,
    dens.densite_libelle as libelle_densite_2025,
    dens.population_municipale_2022,
    dens.densite_aav_code as code_densite_aav_2025,
    dens.densite_aav_libelle as libelle_densite_aav_2025,
    dens.densite_7_code as code_densite_7_2025,
    dens.densite_7_libelle as libelle_densite_7_2025,
    rev.nb_foyers_fiscaux,
    rev.revenu_fiscal_reference_foyers,
    rev.impot_net_total,
    rev.nb_foyers_fiscaux_imposes,
    rev.revenu_fiscal_reference_foyers_imposes,
    rev.traitements_salaires_nb_foyers,
    rev.traitements_salaires_montant,
    rev.retraites_pensions_nb_foyers,
    rev.retraites_pensions_montant,
    case
        when rev.nb_foyers_fiscaux > 0 then rev.revenu_fiscal_reference_foyers / rev.nb_foyers_fiscaux
        else null
    end as revenu_fiscal_reference_moyen_par_foyer,
    case
        when rev.nb_foyers_fiscaux > 0 then rev.nb_foyers_fiscaux_imposes::double / rev.nb_foyers_fiscaux
        else null
    end as part_foyers_fiscaux_imposes
from staging.stg_communes_cog cog
left join staging.stg_communes_aav_2020 aav using (code_commune)
left join staging.stg_communes_densite_2025 dens using (code_commune)
left join staging.stg_communes_revenus_2023 rev using (code_commune)
where cog.type_commune = 'COM';

create or replace table intermediate.int_2026_t1_communes as
select
    code_commune,
    libelle_commune,
    inscrits as inscrits_t1,
    votants as votants_t1,
    pct_votants as pct_votants_inscrits_t1,
    abstentions as abstentions_t1,
    pct_abstentions as pct_abstentions_inscrits_t1,
    exprimes as exprimes_t1_commune,
    pct_exprimes_inscrits as pct_exprimes_inscrits_t1,
    pct_exprimes_votants as pct_exprimes_votants_t1,
    blancs as blancs_t1,
    pct_blancs_inscrits as pct_blancs_inscrits_t1,
    pct_blancs_votants as pct_blancs_votants_t1,
    nuls as nuls_t1,
    pct_nuls_inscrits as pct_nuls_inscrits_t1,
    pct_nuls_votants as pct_nuls_votants_t1,
    n_listes as n_listes_t1
from staging.stg_2026_resultats_t1_communes;

create or replace table intermediate.int_2026_t1_left_totals as
select
    code_commune,
    sum(case when code_nuance in ('LFI', 'LUG', 'LDVG', 'LSOC', 'LECO', 'LVEC', 'LCOM', 'LEXG') then coalesce(voix, 0) else 0 end) as t1_total_left_voix,
    max(case when code_nuance in ('LFI', 'LUG', 'LDVG', 'LSOC', 'LECO', 'LVEC', 'LCOM', 'LEXG') then voix end) as t1_best_left_voix,
    sum(case when code_nuance in ('LFI', 'LUG', 'LDVG', 'LSOC', 'LECO', 'LVEC', 'LCOM', 'LEXG') then coalesce(pct_voix_exprimes, 0) else 0 end) as t1_total_left_pct_exprimes,
    max(case when code_nuance in ('LFI', 'LUG', 'LDVG', 'LSOC', 'LECO', 'LVEC', 'LCOM', 'LEXG') then pct_voix_exprimes end) as t1_best_left_pct_exprimes,
    sum(case when code_nuance in ('LFI', 'LUG', 'LDVG', 'LSOC', 'LECO', 'LVEC', 'LCOM', 'LEXG') then 1 else 0 end) as t1_left_count,
    sum(case when code_nuance = 'LFI' then 1 else 0 end) as t1_lfi_count,
    sum(case when code_nuance in ('LUG', 'LDVG', 'LSOC', 'LECO', 'LVEC', 'LCOM', 'LEXG') then 1 else 0 end) as t1_non_lfi_left_count
from staging.stg_2026_resultats_t1_listes
group by 1;

create or replace table intermediate.int_2020_left_context_communes as
with t1_norm as (
    select
        (case when length(code_du_departement) = 1 then '0' || code_du_departement else code_du_departement end)
        || (case when length(code_de_la_commune) <= 3 then lpad(code_de_la_commune, 3, '0') else code_de_la_commune end) as code_commune,
        code_nuance,
        try_cast(replace(voix, ',', '.') as double) as voix,
        try_cast(replace(voix_exp, ',', '.') as double) as pct_exprimes
    from staging.stg_2020_resultats_t1
),
t2_norm as (
    select
        (case when length(code_du_departement) = 1 then '0' || code_du_departement else code_du_departement end)
        || (case when length(code_de_la_commune) <= 3 then lpad(code_de_la_commune, 3, '0') else code_de_la_commune end) as code_commune,
        code_nuance,
        try_cast(replace(voix, ',', '.') as double) as voix,
        try_cast(replace(voix_exp, ',', '.') as double) as pct_exprimes
    from staging.stg_2020_resultats_t2
),
t1_agg as (
    select
        code_commune,
        count(*) as n_listes_t1_2020,
        sum(case when code_nuance in ('LFI', 'LUG', 'LDVG', 'LSOC', 'LECO', 'LVEC', 'LCOM', 'LEXG') then 1 else 0 end) as t1_left_count_2020,
        sum(case when code_nuance in ('LFI', 'LUG', 'LDVG', 'LSOC', 'LECO', 'LVEC', 'LCOM', 'LEXG') then coalesce(voix, 0) else 0 end) as t1_total_left_voix_2020,
        max(case when code_nuance in ('LFI', 'LUG', 'LDVG', 'LSOC', 'LECO', 'LVEC', 'LCOM', 'LEXG') then voix end) as t1_best_left_voix_2020,
        sum(case when code_nuance in ('LFI', 'LUG', 'LDVG', 'LSOC', 'LECO', 'LVEC', 'LCOM', 'LEXG') then coalesce(pct_exprimes, 0) else 0 end) as t1_total_left_pct_exprimes_2020,
        max(case when code_nuance in ('LFI', 'LUG', 'LDVG', 'LSOC', 'LECO', 'LVEC', 'LCOM', 'LEXG') then pct_exprimes end) as t1_best_left_pct_exprimes_2020
    from t1_norm
    group by 1
),
t2_ranked as (
    select
        *,
        max(pct_exprimes) over (partition by code_commune) as commune_max_pct
    from t2_norm
),
t2_agg as (
    select
        code_commune,
        count(*) as n_listes_t2_2020,
        sum(case when code_nuance in ('LFI', 'LUG', 'LDVG', 'LSOC', 'LECO', 'LVEC', 'LCOM', 'LEXG') then 1 else 0 end) as t2_left_count_2020,
        max(case when code_nuance in ('LFI', 'LUG', 'LDVG', 'LSOC', 'LECO', 'LVEC', 'LCOM', 'LEXG') then voix end) as best_left_voix_t2_2020,
        max(case when code_nuance in ('LFI', 'LUG', 'LDVG', 'LSOC', 'LECO', 'LVEC', 'LCOM', 'LEXG') then pct_exprimes end) as best_left_pct_exprimes_t2_2020,
        max(case when code_nuance in ('LFI', 'LUG', 'LDVG', 'LSOC', 'LECO', 'LVEC', 'LCOM', 'LEXG') and pct_exprimes = commune_max_pct then 1 else 0 end) as left_win_t2_2020
    from t2_ranked
    group by 1
)
select
    coalesce(t1_agg.code_commune, t2_agg.code_commune) as code_commune,
    case when t1_agg.code_commune is not null then 1 else 0 end as has_2020_t1,
    case when t2_agg.code_commune is not null then 1 else 0 end as has_2020_t2,
    t1_agg.n_listes_t1_2020,
    t1_agg.t1_left_count_2020,
    t1_agg.t1_total_left_voix_2020,
    t1_agg.t1_best_left_voix_2020,
    t1_agg.t1_total_left_pct_exprimes_2020,
    t1_agg.t1_best_left_pct_exprimes_2020,
    t2_agg.n_listes_t2_2020,
    t2_agg.t2_left_count_2020,
    t2_agg.best_left_voix_t2_2020,
    t2_agg.best_left_pct_exprimes_t2_2020,
    t2_agg.left_win_t2_2020
from t1_agg
full outer join t2_agg
    on t1_agg.code_commune = t2_agg.code_commune;

create or replace table intermediate.int_2026_listes_t1 as
select
    listes.code_commune,
    listes.libelle_commune,
    listes.code_departement,
    listes.departement,
    listes.panneau,
    listes.head_last_name,
    listes.head_first_name,
    listes.code_nuance,
    listes.nuance,
    listes.libelle_abrege,
    listes.libelle_liste,
    listes.candidate_count,
    listes.is_left,
    listes.is_lfi_nuance,
    listes.is_union_left_nuance,
    listes.manual_lfi_coalition_coding_needed,
    resultats.rang_arrivee_t1,
    resultats.voix as voix_t1,
    resultats.pct_voix_inscrits as pct_inscrits_t1,
    resultats.pct_voix_exprimes as pct_exprimes_t1,
    resultats.elu as elu_t1,
    resultats.sieges_cm as sieges_cm_t1,
    resultats.sieges_cc as sieges_cc_t1,
    resultats.inscrits as inscrits_t1,
    resultats.exprimes as exprimes_t1,
    communes.code_region,
    communes.code_aav2020,
    communes.libelle_aav2020,
    communes.categorie_aav2020,
    communes.code_densite_2025,
    communes.libelle_densite_2025,
    communes.population_municipale_2022,
    communes.revenu_fiscal_reference_moyen_par_foyer,
    communes.part_foyers_fiscaux_imposes
from staging.stg_2026_listes_t1 listes
left join staging.stg_2026_resultats_t1_listes resultats
    on listes.code_commune = resultats.code_commune
   and listes.panneau = resultats.panneau
left join intermediate.int_communes communes
    on listes.code_commune = communes.code_commune;

create or replace table intermediate.int_2026_bridge_t1_t2_sources as
with eligible as (
    select *
    from staging.stg_2026_bridge_t1_t2
    where status_t2 in ('maintenue', 'fusion', 'rattachement_probable')
      and panneau_t2 is not null
),
source_codes as (
    select
        code_commune,
        panneau_t2,
        string_agg(code_nuance_t1, '|' order by code_nuance_t1) as source_codes_t1
    from (
        select distinct code_commune, panneau_t2, code_nuance_t1
        from eligible
        where code_nuance_t1 is not null
    )
    group by 1, 2
),
left_source_codes as (
    select
        code_commune,
        panneau_t2,
        string_agg(code_nuance_t1, '|' order by code_nuance_t1) as left_source_codes_t1
    from (
        select distinct code_commune, panneau_t2, code_nuance_t1
        from eligible
        where code_nuance_t1 in ('LFI', 'LUG', 'LDVG', 'LSOC', 'LECO', 'LVEC', 'LCOM', 'LEXG')
    )
    group by 1, 2
)
select
    eligible.code_commune,
    eligible.panneau_t2,
    max(eligible.libelle_commune) as libelle_commune,
    source_codes.source_codes_t1,
    left_source_codes.left_source_codes_t1,
    count(distinct eligible.code_nuance_t1) as n_distinct_sources,
    count(distinct case when eligible.code_nuance_t1 in ('LFI', 'LUG', 'LDVG', 'LSOC', 'LECO', 'LVEC', 'LCOM', 'LEXG') then eligible.code_nuance_t1 end) as n_distinct_left_sources,
    max(case when eligible.code_nuance_t1 = 'LFI' then 1 else 0 end) as has_lfi_source,
    max(case when eligible.code_nuance_t1 in ('LUG', 'LDVG', 'LSOC', 'LECO', 'LVEC', 'LCOM', 'LEXG') then 1 else 0 end) as has_non_lfi_left_source,
    max(case when eligible.code_nuance_t1 = 'LFI' then 1 else 0 end) = 1
        and max(case when eligible.code_nuance_t1 in ('LUG', 'LDVG', 'LSOC', 'LECO', 'LVEC', 'LCOM', 'LEXG') then 1 else 0 end) = 1
        as explicit_left_fusion,
    max(case when eligible.code_nuance_t1 = 'LFI' then 1 else 0 end) = 0
        and count(distinct case when eligible.code_nuance_t1 in ('LUG', 'LDVG', 'LSOC', 'LECO', 'LVEC', 'LCOM', 'LEXG') then eligible.code_nuance_t1 end) >= 2
        as left_multi_source_without_lfi,
    max(eligible.n_significant_sources_in_target) as max_significant_sources_in_target
from eligible
left join source_codes using (code_commune, panneau_t2)
left join left_source_codes using (code_commune, panneau_t2)
group by 1, 2, 4, 5;

create or replace table intermediate.int_2026_second_tour_communes as
select
    t2.code_commune,
    t2.libelle_commune,
    t2.scope,
    t2.source_relative_url,
    t2.source_url,
    t2.inscrits as inscrits_t2,
    t2.abstentions as abstentions_t2,
    t2.pct_abstentions_inscrits,
    t2.votants as votants_t2,
    t2.pct_votants_inscrits,
    t2.blancs as blancs_t2,
    t2.pct_blancs_inscrits,
    t2.pct_blancs_votants,
    t2.nuls as nuls_t2,
    t2.pct_nuls_inscrits,
    t2.pct_nuls_votants,
    t2.exprimes as exprimes_t2,
    t2.pct_exprimes_inscrits,
    t2.pct_exprimes_votants,
    sieges.nb_bureaux_vote,
    sieges.population as population_sieges_source,
    sieges.inscrits as inscrits_sieges_source,
    sieges.nb_sieges_conseil_municipal,
    sieges.nb_sieges_conseil_communautaire,
    maires.nom_elu as maire_sortant_nom,
    maires.prenom_elu as maire_sortant_prenom,
    maires.code_sexe as maire_sortant_sexe,
    maires.libelle_csp as maire_sortant_csp,
    communes.code_region,
    communes.code_departement,
    communes.code_aav2020,
    communes.libelle_aav2020,
    communes.categorie_aav2020,
    communes.code_densite_2025,
    communes.libelle_densite_2025,
    communes.population_municipale_2022,
    communes.revenu_fiscal_reference_moyen_par_foyer,
    communes.part_foyers_fiscaux_imposes
from staging.stg_2026_resultats_t2_communes t2
left join staging.stg_2026_sieges_a_pourvoir sieges
    on t2.code_commune = sieges.code_commune
left join staging.stg_2026_maires_sortants maires
    on t2.code_commune = maires.code_commune
left join intermediate.int_communes communes
    on t2.code_commune = communes.code_commune;

create or replace table intermediate.int_2026_listes_t2 as
select
    coalesce(resultats.code_commune, listes.code_commune) as code_commune,
    coalesce(resultats.libelle_commune, listes.libelle_commune) as libelle_commune,
    coalesce(listes.code_departement, communes.code_departement) as code_departement,
    listes.departement,
    resultats.scope,
    resultats.source_url,
    resultats.rang_liste,
    coalesce(resultats.panel_t2, listes.panneau) as panneau_t2,
    coalesce(listes.head_last_name, '') as head_last_name,
    coalesce(listes.head_first_name, '') as head_first_name,
    coalesce(listes.code_nuance, resultats.nuance) as code_nuance_t2,
    coalesce(listes.nuance, resultats.nuance) as nuance_t2,
    coalesce(listes.libelle_abrege, resultats.libelle_liste) as libelle_abrege_t2,
    coalesce(listes.libelle_liste, resultats.libelle_liste) as libelle_liste_t2,
    listes.candidate_count as candidate_count_t2,
    coalesce(listes.is_left, case when coalesce(listes.code_nuance, resultats.nuance) in ('LFI', 'LUG', 'LDVG', 'LSOC', 'LECO', 'LVEC', 'LCOM', 'LEXG') then 1 else 0 end) as is_left_t2,
    coalesce(listes.is_lfi_nuance, case when coalesce(listes.code_nuance, resultats.nuance) = 'LFI' then 1 else 0 end) as is_lfi_nuance_t2,
    resultats.voix as voix_t2,
    resultats.pct_inscrits as pct_inscrits_t2,
    resultats.pct_exprimes as pct_exprimes_t2,
    resultats.sieges_cm as sieges_cm_t2,
    resultats.sieges_cc as sieges_cc_t2,
    resultats.gagnante_t2,
    coalesce(sources.source_codes_t1, '') as source_codes_t1,
    coalesce(sources.left_source_codes_t1, '') as left_source_codes_t1,
    coalesce(sources.has_lfi_source, case when coalesce(listes.code_nuance, resultats.nuance) = 'LFI' then 1 else 0 end) as has_lfi_source,
    coalesce(sources.has_non_lfi_left_source, case when coalesce(listes.code_nuance, resultats.nuance) in ('LUG', 'LDVG', 'LSOC', 'LECO', 'LVEC', 'LCOM', 'LEXG') then 1 else 0 end) as has_non_lfi_left_source,
    coalesce(sources.n_distinct_sources, 0) as n_distinct_sources,
    coalesce(sources.n_distinct_left_sources, case when coalesce(listes.code_nuance, resultats.nuance) in ('LFI', 'LUG', 'LDVG', 'LSOC', 'LECO', 'LVEC', 'LCOM', 'LEXG') then 1 else 0 end) as n_distinct_left_sources,
    coalesce(sources.explicit_left_fusion, false) as explicit_left_fusion,
    coalesce(sources.left_multi_source_without_lfi, false) as left_multi_source_without_lfi,
    t1.t1_total_left_voix,
    t1.t1_best_left_voix,
    t1.t1_total_left_pct_exprimes,
    t1.t1_best_left_pct_exprimes,
    case
        when t1.t1_total_left_pct_exprimes is not null and resultats.pct_exprimes is not null
        then resultats.pct_exprimes - t1.t1_total_left_pct_exprimes
        else null
    end as delta_vs_t1_total_left,
    case
        when t1.t1_total_left_voix is not null and resultats.voix is not null
        then resultats.voix - t1.t1_total_left_voix
        else null
    end as delta_voix_vs_t1_total_left,
    case
        when t1.t1_best_left_voix is not null and resultats.voix is not null
        then resultats.voix - t1.t1_best_left_voix
        else null
    end as delta_voix_vs_t1_best_left,
    case
        when t1.t1_total_left_voix > 0 and resultats.voix is not null
        then resultats.voix::double / t1.t1_total_left_voix
        else null
    end as ratio_voix_t2_vs_t1_total_left,
    t1.t1_left_count,
    t1.t1_lfi_count,
    t1.t1_non_lfi_left_count,
    communes.code_region,
    communes.code_aav2020,
    communes.libelle_aav2020,
    communes.categorie_aav2020,
    communes.code_densite_2025,
    communes.libelle_densite_2025,
    communes.population_municipale_2022,
    communes.revenu_fiscal_reference_moyen_par_foyer,
    communes.part_foyers_fiscaux_imposes,
    second_tour.inscrits_t2,
    second_tour.votants_t2,
    second_tour.exprimes_t2,
    second_tour.pct_votants_inscrits,
    second_tour.pct_abstentions_inscrits,
    t1_communes.inscrits_t1,
    t1_communes.votants_t1,
    t1_communes.exprimes_t1_commune,
    t1_communes.pct_votants_inscrits_t1,
    t1_communes.pct_abstentions_inscrits_t1,
    case
        when second_tour.pct_votants_inscrits is not null and t1_communes.pct_votants_inscrits_t1 is not null
        then second_tour.pct_votants_inscrits - t1_communes.pct_votants_inscrits_t1
        else null
    end as delta_turnout_vs_t1,
    second_tour.maire_sortant_nom,
    second_tour.maire_sortant_prenom,
    case
        when upper(coalesce(listes.head_last_name, '')) = upper(coalesce(second_tour.maire_sortant_nom, ''))
         and upper(coalesce(listes.head_first_name, '')) = upper(coalesce(second_tour.maire_sortant_prenom, ''))
        then 1 else 0
    end as head_is_outgoing_mayor,
    second_tour.nb_sieges_conseil_municipal,
    second_tour.nb_sieges_conseil_communautaire
from staging.stg_2026_resultats_t2_listes resultats
left join staging.stg_2026_listes_t2 listes
    on resultats.code_commune = listes.code_commune
   and resultats.panel_t2 = listes.panneau
left join intermediate.int_2026_bridge_t1_t2_sources sources
    on resultats.code_commune = sources.code_commune
   and resultats.panel_t2 = sources.panneau_t2
left join intermediate.int_2026_t1_left_totals t1
    on resultats.code_commune = t1.code_commune
left join intermediate.int_communes communes
    on resultats.code_commune = communes.code_commune
left join intermediate.int_2026_second_tour_communes second_tour
    on resultats.code_commune = second_tour.code_commune
left join intermediate.int_2026_t1_communes t1_communes
    on resultats.code_commune = t1_communes.code_commune;

create or replace table intermediate.int_2026_left_listes_t2 as
select
    *,
    case when has_lfi_source = 1 or is_lfi_nuance_t2 = 1 then 'avec_lfi' else 'sans_lfi' end as broad_lfi_group,
    case
        when explicit_left_fusion then 'alliance_avec_lfi'
        when left_multi_source_without_lfi then 'alliance_sans_lfi'
        else 'pas_alliance_explicite'
    end as alliance_group
from intermediate.int_2026_listes_t2
where is_left_t2 = 1
  and scope = 'municipales';

create or replace table intermediate.int_2026_left_communes_t2 as
with ranked as (
    select
        *,
        count(*) over (partition by code_commune) as n_left_lists_t2_in_commune,
        row_number() over (
            partition by code_commune
            order by pct_exprimes_t2 desc nulls last, gagnante_t2 desc, panneau_t2
        ) as row_num_best_left,
        max(case when code_nuance_t2 = 'LFI' then 1 else 0 end) over (partition by code_commune) as t2_lfi_count_positive,
        max(case when code_nuance_t2 in ('LUG', 'LDVG', 'LSOC', 'LECO', 'LVEC', 'LCOM', 'LEXG') then 1 else 0 end) over (partition by code_commune) as t2_non_lfi_left_positive,
        sum(case when code_nuance_t2 = 'LFI' then 1 else 0 end) over (partition by code_commune) as t2_lfi_count,
        sum(case when code_nuance_t2 in ('LUG', 'LDVG', 'LSOC', 'LECO', 'LVEC', 'LCOM', 'LEXG') then 1 else 0 end) over (partition by code_commune) as t2_non_lfi_left_count
    from intermediate.int_2026_left_listes_t2
)
select
    code_commune,
    libelle_commune,
    code_departement,
    code_region,
    code_aav2020,
    libelle_aav2020,
    categorie_aav2020,
    code_densite_2025,
    libelle_densite_2025,
    population_municipale_2022,
    revenu_fiscal_reference_moyen_par_foyer,
    part_foyers_fiscaux_imposes,
    panneau_t2,
    libelle_liste_t2,
    libelle_abrege_t2,
    code_nuance_t2,
    nuance_t2,
    voix_t2,
    pct_inscrits_t2,
    pct_exprimes_t2,
    gagnante_t2,
    source_codes_t1,
    left_source_codes_t1,
    has_lfi_source,
    has_non_lfi_left_source,
    n_distinct_sources,
    n_distinct_left_sources,
    explicit_left_fusion,
    left_multi_source_without_lfi,
    t1_total_left_voix,
    t1_best_left_voix,
    broad_lfi_group,
    alliance_group,
    t1_total_left_pct_exprimes,
    t1_best_left_pct_exprimes,
    delta_vs_t1_total_left,
    delta_voix_vs_t1_total_left,
    delta_voix_vs_t1_best_left,
    ratio_voix_t2_vs_t1_total_left,
    t1_left_count,
    t1_lfi_count,
    t1_non_lfi_left_count,
    n_left_lists_t2_in_commune,
    case when n_left_lists_t2_in_commune = 1 then 1 else 0 end as commune_level_left_unique_t2,
    t2_lfi_count,
    t2_non_lfi_left_count,
    case when t2_lfi_count_positive = 1 and t2_non_lfi_left_positive = 1 then 1 else 0 end as t2_has_lfi_and_other_left
from ranked
where row_num_best_left = 1;
