create or replace table marts.mart_communes as
select * from intermediate.int_communes;

create or replace table marts.mart_2026_second_tour_communes as
select * from intermediate.int_2026_second_tour_communes
where scope = 'municipales';

create or replace table marts.mart_2026_listes_t1 as
select * from intermediate.int_2026_listes_t1;

create or replace table marts.mart_2026_listes_t2 as
select * from intermediate.int_2026_listes_t2
where scope = 'municipales';

create or replace table marts.mart_2020_left_context_communes as
select * from intermediate.int_2020_left_context_communes;

create or replace table marts.mart_2026_bridge_t1_t2 as
select
    bridge.*,
    sources.source_codes_t1,
    sources.left_source_codes_t1,
    sources.has_lfi_source,
    sources.has_non_lfi_left_source,
    sources.n_distinct_sources,
    sources.n_distinct_left_sources,
    sources.explicit_left_fusion,
    sources.left_multi_source_without_lfi
from staging.stg_2026_bridge_t1_t2 bridge
left join intermediate.int_2026_bridge_t1_t2_sources sources
    on bridge.code_commune = sources.code_commune
   and bridge.panneau_t2 = sources.panneau_t2;

create or replace table marts.mart_left_lfi_listes_t2 as
select * from intermediate.int_2026_left_listes_t2;

create or replace table marts.mart_left_lfi_communes_t2 as
select * from intermediate.int_2026_left_communes_t2;

create or replace table marts.mart_left_lfi_explorer_communes as
with t1_left as (
    select
        code_commune,
        sum(case when is_left = 1 then 1 else 0 end) as t1_left_count,
        sum(case when code_nuance = 'LFI' then 1 else 0 end) as t1_lfi_count,
        sum(case when is_left = 1 and code_nuance <> 'LFI' then 1 else 0 end) as t1_non_lfi_left_count,
        string_agg(code_nuance, '|' order by code_nuance) filter (where is_left = 1 and code_nuance is not null) as t1_left_codes,
        string_agg(code_nuance || '::' || libelle_liste, ' || ' order by code_nuance, libelle_liste)
            filter (where is_left = 1 and code_nuance is not null) as t1_left_labels
    from marts.mart_2026_listes_t1
    group by 1
),
t2_left as (
    select
        code_commune,
        count(*) as t2_left_count,
        sum(case when code_nuance_t2 = 'LFI' then 1 else 0 end) as t2_lfi_count,
        sum(case when code_nuance_t2 <> 'LFI' then 1 else 0 end) as t2_non_lfi_left_count,
        string_agg(code_nuance_t2, '|' order by code_nuance_t2) filter (where code_nuance_t2 is not null) as t2_left_codes,
        string_agg(code_nuance_t2 || '::' || libelle_liste_t2, ' || ' order by code_nuance_t2, libelle_liste_t2)
            filter (where code_nuance_t2 is not null) as t2_left_labels
    from marts.mart_left_lfi_listes_t2
    group by 1
)
select
    communes.code_commune,
    communes.libelle_commune,
    coalesce(t1_left.t1_left_count, 0) as t1_left_count,
    coalesce(t1_left.t1_lfi_count, 0) as t1_lfi_count,
    coalesce(t1_left.t1_non_lfi_left_count, 0) as t1_non_lfi_left_count,
    case when coalesce(t1_left.t1_left_count, 0) >= 1 then 1 else 0 end as t1_has_left,
    case when coalesce(t1_left.t1_lfi_count, 0) >= 1 and coalesce(t1_left.t1_non_lfi_left_count, 0) >= 1 then 1 else 0 end as t1_has_lfi_and_other_left,
    coalesce(t1_left.t1_left_codes, '') as t1_left_codes,
    coalesce(t1_left.t1_left_labels, '') as t1_left_labels,
    coalesce(t2_left.t2_left_count, 0) as t2_left_count,
    coalesce(t2_left.t2_lfi_count, 0) as t2_lfi_count,
    coalesce(t2_left.t2_non_lfi_left_count, 0) as t2_non_lfi_left_count,
    case when coalesce(t2_left.t2_left_count, 0) >= 1 then 1 else 0 end as t2_has_left,
    case when coalesce(t2_left.t2_lfi_count, 0) >= 1 and coalesce(t2_left.t2_non_lfi_left_count, 0) >= 1 then 1 else 0 end as t2_has_lfi_and_other_left,
    case when coalesce(t2_left.t2_left_count, 0) = 1 then 1 else 0 end as t2_single_left_list,
    case when coalesce(t2_left.t2_left_count, 0) >= 2 then 1 else 0 end as t2_multiple_left_lists,
    coalesce(t2_left.t2_left_codes, '') as t2_left_codes,
    coalesce(t2_left.t2_left_labels, '') as t2_left_labels,
    best.libelle_liste_t2 as best_left_t2_label,
    best.nuance_t2 as best_left_t2_nuance,
    best.pct_exprimes_t2 as best_left_t2_pct_exprimes,
    best.gagnante_t2 as best_left_t2_gagnante,
    best.source_codes_t1 as best_left_t2_source_codes_t1,
    best.left_source_codes_t1 as best_left_t2_left_source_codes_t1,
    case when best.commune_level_left_unique_t2 = 1 then best.libelle_liste_t2 else null end as surviving_left_label,
    case when best.commune_level_left_unique_t2 = 1 then best.nuance_t2 else null end as surviving_left_nuance,
    case when best.commune_level_left_unique_t2 = 1 then best.pct_exprimes_t2 else null end as surviving_left_pct_exprimes,
    case when best.commune_level_left_unique_t2 = 1 then best.gagnante_t2 else null end as surviving_left_gagnante,
    case when best.commune_level_left_unique_t2 = 1 then best.has_lfi_source else 0 end as surviving_left_has_lfi_source,
    case when best.commune_level_left_unique_t2 = 1 then best.has_non_lfi_left_source else 0 end as surviving_left_has_non_lfi_left_source,
    case when best.commune_level_left_unique_t2 = 1 then best.explicit_left_fusion else 0 end as surviving_left_explicit_fusion_with_lfi,
    case when best.commune_level_left_unique_t2 = 1 then best.left_multi_source_without_lfi else 0 end as surviving_left_explicit_fusion_without_lfi,
    case when best.commune_level_left_unique_t2 = 1 then best.source_codes_t1 else '' end as surviving_left_source_codes_t1,
    case when best.commune_level_left_unique_t2 = 1 then best.left_source_codes_t1 else '' end as surviving_left_left_source_codes_t1,
    best.alliance_group,
    best.broad_lfi_group,
    best.t1_total_left_pct_exprimes,
    best.t1_best_left_pct_exprimes,
    best.delta_vs_t1_total_left,
    communes.code_region,
    communes.code_departement,
    communes.libelle_aav2020,
    communes.categorie_aav2020,
    communes.libelle_densite_2025,
    communes.population_municipale_2022,
    communes.revenu_fiscal_reference_moyen_par_foyer,
    communes.part_foyers_fiscaux_imposes
from marts.mart_communes communes
left join t1_left using (code_commune)
left join t2_left using (code_commune)
left join marts.mart_left_lfi_communes_t2 best using (code_commune);

create or replace table marts.mart_left_lfi_contest_communes as
with t2_total_lists as (
    select
        code_commune,
        count(*) as n_listes_t2_total
    from marts.mart_2026_listes_t2
    group by 1
),
best_list as (
    select
        code_commune,
        panneau_t2,
        head_last_name,
        head_first_name,
        head_is_outgoing_mayor,
        maire_sortant_nom,
        maire_sortant_prenom,
        pct_votants_inscrits_t1,
        pct_votants_inscrits as pct_votants_inscrits_t2,
        delta_turnout_vs_t1
    from marts.mart_2026_listes_t2
),
t1_communes as (
    select
        code_commune,
        n_listes_t1
    from intermediate.int_2026_t1_communes
),
context_2020 as (
    select
        code_commune,
        has_2020_t1,
        has_2020_t2,
        n_listes_t1_2020,
        t1_left_count_2020,
        t1_total_left_voix_2020,
        t1_best_left_voix_2020,
        t1_total_left_pct_exprimes_2020,
        t1_best_left_pct_exprimes_2020,
        n_listes_t2_2020,
        t2_left_count_2020,
        best_left_voix_t2_2020,
        best_left_pct_exprimes_t2_2020,
        left_win_t2_2020
    from marts.mart_2020_left_context_communes
)
select
    base.*,
    coalesce(t1_communes.n_listes_t1, 0) as n_listes_t1,
    coalesce(t2_total_lists.n_listes_t2_total, 0) as n_listes_t2_total,
    case when coalesce(t2_total_lists.n_listes_t2_total, 0) = 2 then 1 else 0 end as t2_is_duel,
    case when coalesce(t2_total_lists.n_listes_t2_total, 0) >= 3 then 1 else 0 end as t2_has_three_plus_lists,
    best_list.head_last_name as head_last_name_t2,
    best_list.head_first_name as head_first_name_t2,
    best_list.head_is_outgoing_mayor,
    best_list.maire_sortant_nom,
    best_list.maire_sortant_prenom,
    best_list.pct_votants_inscrits_t1,
    best_list.pct_votants_inscrits_t2,
    best_list.delta_turnout_vs_t1,
    base.t1_total_left_pct_exprimes - base.t1_best_left_pct_exprimes as t1_left_fragmentation_margin_pct,
    context_2020.has_2020_t1,
    context_2020.has_2020_t2,
    context_2020.n_listes_t1_2020,
    context_2020.t1_left_count_2020,
    context_2020.t1_total_left_voix_2020,
    context_2020.t1_best_left_voix_2020,
    context_2020.t1_total_left_pct_exprimes_2020,
    context_2020.t1_best_left_pct_exprimes_2020,
    context_2020.n_listes_t2_2020,
    context_2020.t2_left_count_2020,
    context_2020.best_left_voix_t2_2020,
    context_2020.best_left_pct_exprimes_t2_2020,
    context_2020.left_win_t2_2020,
    case
        when base.pct_exprimes_t2 is not null and context_2020.best_left_pct_exprimes_t2_2020 is not null
        then base.pct_exprimes_t2 - context_2020.best_left_pct_exprimes_t2_2020
        else null
    end as delta_vs_2020_best_left_t2_pct
from marts.mart_left_lfi_communes_t2 base
left join t1_communes using (code_commune)
left join t2_total_lists using (code_commune)
left join best_list
    on base.code_commune = best_list.code_commune
   and base.panneau_t2 = best_list.panneau_t2
left join context_2020 using (code_commune);
