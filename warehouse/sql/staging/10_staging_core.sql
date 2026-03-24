create or replace table staging.stg_communes_cog as
select
    nullif(trim(code_commune), '') as code_commune,
    nullif(trim(libelle_commune), '') as libelle_commune,
    nullif(trim(type_commune), '') as type_commune,
    nullif(trim(code_region), '') as code_region,
    nullif(trim(code_departement), '') as code_departement,
    nullif(trim(code_collectivite), '') as code_collectivite,
    nullif(trim(code_arrondissement), '') as code_arrondissement,
    nullif(trim(code_canton), '') as code_canton,
    nullif(trim(code_commune_parent), '') as code_commune_parent,
    nullif(trim(tncc), '') as tncc,
    nullif(trim(ncc), '') as ncc,
    nullif(trim(nccenr), '') as nccenr
from prepared.communes_cog_2026;

create or replace table staging.stg_communes_aav_2020 as
select
    nullif(trim(code_commune), '') as code_commune,
    nullif(trim(libelle_commune), '') as libelle_commune,
    nullif(trim(code_aav2020), '') as code_aav2020,
    nullif(trim(libelle_aav2020), '') as libelle_aav2020,
    nullif(trim(categorie_aav2020), '') as categorie_aav2020,
    nullif(trim(code_departement), '') as code_departement,
    nullif(trim(code_region), '') as code_region
from prepared.communes_aav_2020;

create or replace table staging.stg_communes_densite_2025 as
select
    nullif(trim(code_commune), '') as code_commune,
    nullif(trim(libelle_commune), '') as libelle_commune,
    nullif(trim(densite_code), '') as densite_code,
    nullif(trim(densite_libelle), '') as densite_libelle,
    try_cast(nullif(trim(population_municipale_2022), '') as integer) as population_municipale_2022,
    nullif(trim(densite_aav_code), '') as densite_aav_code,
    nullif(trim(densite_aav_libelle), '') as densite_aav_libelle,
    nullif(trim(densite_7_code), '') as densite_7_code,
    nullif(trim(densite_7_libelle), '') as densite_7_libelle
from prepared.communes_densite_2025;

create or replace table staging.stg_communes_revenus_2023 as
select
    nullif(trim(code_commune), '') as code_commune,
    nullif(trim(code_departement_ircom), '') as code_departement_ircom,
    nullif(trim(code_commune_ircom), '') as code_commune_ircom,
    nullif(trim(libelle_commune), '') as libelle_commune,
    try_cast(nullif(trim(nb_foyers_fiscaux), '') as integer) as nb_foyers_fiscaux,
    try_cast(nullif(trim(revenu_fiscal_reference_foyers), '') as double) as revenu_fiscal_reference_foyers,
    try_cast(nullif(trim(impot_net_total), '') as double) as impot_net_total,
    try_cast(nullif(trim(nb_foyers_fiscaux_imposes), '') as integer) as nb_foyers_fiscaux_imposes,
    try_cast(nullif(trim(revenu_fiscal_reference_foyers_imposes), '') as double) as revenu_fiscal_reference_foyers_imposes,
    try_cast(nullif(trim(traitements_salaires_nb_foyers), '') as integer) as traitements_salaires_nb_foyers,
    try_cast(nullif(trim(traitements_salaires_montant), '') as double) as traitements_salaires_montant,
    try_cast(nullif(trim(retraites_pensions_nb_foyers), '') as integer) as retraites_pensions_nb_foyers,
    try_cast(nullif(trim(retraites_pensions_montant), '') as double) as retraites_pensions_montant
from prepared.communes_revenus_2023;

create or replace table staging.stg_2026_candidatures_t1_candidates as
select
    nullif(trim(code_departement), '') as code_departement,
    nullif(trim(departement), '') as departement,
    nullif(trim(code_commune), '') as code_commune,
    nullif(trim(libelle_commune), '') as libelle_commune,
    nullif(trim(panneau), '') as panneau,
    nullif(trim(libelle_abrege), '') as libelle_abrege,
    nullif(trim(libelle_liste), '') as libelle_liste,
    nullif(trim(code_nuance), '') as code_nuance,
    nullif(trim(nuance), '') as nuance,
    try_cast(nullif(trim(tete_liste), '') as integer) as tete_liste,
    try_cast(nullif(trim(ordre_candidat), '') as integer) as ordre_candidat,
    nullif(trim(sexe), '') as sexe,
    nullif(trim(nom_candidat), '') as nom_candidat,
    nullif(trim(prenom_candidat), '') as prenom_candidat,
    nullif(trim(nationalite), '') as nationalite,
    nullif(trim(code_personnalite), '') as code_personnalite,
    nullif(trim(candidat_conseil_communautaire), '') as candidat_conseil_communautaire
from prepared.municipales_2026_candidatures_t1_candidates;

create or replace table staging.stg_2026_candidatures_t2_candidates as
select * from staging.stg_2026_candidatures_t1_candidates where 1 = 0;

insert into staging.stg_2026_candidatures_t2_candidates
select
    nullif(trim(code_departement), '') as code_departement,
    nullif(trim(departement), '') as departement,
    nullif(trim(code_commune), '') as code_commune,
    nullif(trim(libelle_commune), '') as libelle_commune,
    nullif(trim(panneau), '') as panneau,
    nullif(trim(libelle_abrege), '') as libelle_abrege,
    nullif(trim(libelle_liste), '') as libelle_liste,
    nullif(trim(code_nuance), '') as code_nuance,
    nullif(trim(nuance), '') as nuance,
    try_cast(nullif(trim(tete_liste), '') as integer) as tete_liste,
    try_cast(nullif(trim(ordre_candidat), '') as integer) as ordre_candidat,
    nullif(trim(sexe), '') as sexe,
    nullif(trim(nom_candidat), '') as nom_candidat,
    nullif(trim(prenom_candidat), '') as prenom_candidat,
    nullif(trim(nationalite), '') as nationalite,
    nullif(trim(code_personnalite), '') as code_personnalite,
    nullif(trim(candidat_conseil_communautaire), '') as candidat_conseil_communautaire
from prepared.municipales_2026_candidatures_t2_candidates;

create or replace table staging.stg_2026_listes_t1 as
select
    nullif(trim(tour), '') as tour,
    nullif(trim(code_commune), '') as code_commune,
    nullif(trim(libelle_commune), '') as libelle_commune,
    nullif(trim(code_departement), '') as code_departement,
    nullif(trim(departement), '') as departement,
    nullif(trim(panneau), '') as panneau,
    nullif(trim(head_last_name), '') as head_last_name,
    nullif(trim(head_first_name), '') as head_first_name,
    nullif(trim(code_nuance), '') as code_nuance,
    nullif(trim(nuance), '') as nuance,
    nullif(trim(libelle_abrege), '') as libelle_abrege,
    nullif(trim(libelle_liste), '') as libelle_liste,
    try_cast(nullif(trim(candidate_count), '') as integer) as candidate_count,
    try_cast(nullif(trim(is_left), '') as integer) as is_left,
    try_cast(nullif(trim(is_lfi_nuance), '') as integer) as is_lfi_nuance,
    try_cast(nullif(trim(is_union_left_nuance), '') as integer) as is_union_left_nuance,
    try_cast(nullif(trim(manual_lfi_coalition_coding_needed), '') as integer) as manual_lfi_coalition_coding_needed
from prepared.municipales_2026_listes_t1;

create or replace table staging.stg_2026_listes_t2 as
select
    nullif(trim(tour), '') as tour,
    nullif(trim(code_commune), '') as code_commune,
    nullif(trim(libelle_commune), '') as libelle_commune,
    nullif(trim(code_departement), '') as code_departement,
    nullif(trim(departement), '') as departement,
    nullif(trim(panneau), '') as panneau,
    nullif(trim(head_last_name), '') as head_last_name,
    nullif(trim(head_first_name), '') as head_first_name,
    nullif(trim(code_nuance), '') as code_nuance,
    nullif(trim(nuance), '') as nuance,
    nullif(trim(libelle_abrege), '') as libelle_abrege,
    nullif(trim(libelle_liste), '') as libelle_liste,
    try_cast(nullif(trim(candidate_count), '') as integer) as candidate_count,
    try_cast(nullif(trim(is_left), '') as integer) as is_left,
    try_cast(nullif(trim(is_lfi_nuance), '') as integer) as is_lfi_nuance,
    try_cast(nullif(trim(is_union_left_nuance), '') as integer) as is_union_left_nuance,
    try_cast(nullif(trim(manual_lfi_coalition_coding_needed), '') as integer) as manual_lfi_coalition_coding_needed
from prepared.municipales_2026_listes_t2;

create or replace table staging.stg_2026_resultats_t1_communes as
select
    nullif(trim(code_departement), '') as code_departement,
    nullif(trim(departement), '') as departement,
    nullif(trim(code_commune), '') as code_commune,
    nullif(trim(libelle_commune), '') as libelle_commune,
    try_cast(nullif(trim(inscrits), '') as integer) as inscrits,
    try_cast(nullif(trim(votants), '') as integer) as votants,
    try_cast(nullif(trim(pct_votants), '') as double) as pct_votants,
    try_cast(nullif(trim(abstentions), '') as integer) as abstentions,
    try_cast(nullif(trim(pct_abstentions), '') as double) as pct_abstentions,
    try_cast(nullif(trim(exprimes), '') as integer) as exprimes,
    try_cast(nullif(trim(pct_exprimes_inscrits), '') as double) as pct_exprimes_inscrits,
    try_cast(nullif(trim(pct_exprimes_votants), '') as double) as pct_exprimes_votants,
    try_cast(nullif(trim(blancs), '') as integer) as blancs,
    try_cast(nullif(trim(pct_blancs_inscrits), '') as double) as pct_blancs_inscrits,
    try_cast(nullif(trim(pct_blancs_votants), '') as double) as pct_blancs_votants,
    try_cast(nullif(trim(nuls), '') as integer) as nuls,
    try_cast(nullif(trim(pct_nuls_inscrits), '') as double) as pct_nuls_inscrits,
    try_cast(nullif(trim(pct_nuls_votants), '') as double) as pct_nuls_votants,
    try_cast(nullif(trim(n_listes), '') as integer) as n_listes
from prepared.municipales_2026_resultats_t1_communes;

create or replace table staging.stg_2026_resultats_t1_listes as
select
    nullif(trim(code_departement), '') as code_departement,
    nullif(trim(departement), '') as departement,
    nullif(trim(code_commune), '') as code_commune,
    nullif(trim(libelle_commune), '') as libelle_commune,
    try_cast(nullif(trim(inscrits), '') as integer) as inscrits,
    try_cast(nullif(trim(exprimes), '') as integer) as exprimes,
    nullif(trim(panneau), '') as panneau,
    try_cast(nullif(trim(rang_arrivee_t1), '') as integer) as rang_arrivee_t1,
    nullif(trim(head_last_name), '') as head_last_name,
    nullif(trim(head_first_name), '') as head_first_name,
    nullif(trim(head_gender), '') as head_gender,
    nullif(trim(code_nuance), '') as code_nuance,
    nullif(trim(libelle_abrege), '') as libelle_abrege,
    nullif(trim(libelle_liste), '') as libelle_liste,
    try_cast(nullif(trim(voix), '') as integer) as voix,
    try_cast(nullif(trim(pct_voix_inscrits), '') as double) as pct_voix_inscrits,
    try_cast(nullif(trim(pct_voix_exprimes), '') as double) as pct_voix_exprimes,
    try_cast(nullif(trim(elu), '') as integer) as elu,
    try_cast(nullif(trim(sieges_cm), '') as integer) as sieges_cm,
    try_cast(nullif(trim(sieges_cc), '') as integer) as sieges_cc
from prepared.municipales_2026_resultats_t1_listes;

create or replace table staging.stg_2026_resultats_t2_communes as
select
    nullif(trim(code_commune), '') as code_commune,
    nullif(trim(libelle_commune), '') as libelle_commune,
    nullif(trim(scope), '') as scope,
    nullif(trim(source_relative_url), '') as source_relative_url,
    nullif(trim(source_url), '') as source_url,
    try_cast(nullif(trim(inscrits), '') as integer) as inscrits,
    try_cast(nullif(trim(abstentions), '') as integer) as abstentions,
    try_cast(nullif(trim(pct_abstentions_inscrits), '') as double) as pct_abstentions_inscrits,
    try_cast(nullif(trim(votants), '') as integer) as votants,
    try_cast(nullif(trim(pct_votants_inscrits), '') as double) as pct_votants_inscrits,
    try_cast(nullif(trim(blancs), '') as integer) as blancs,
    try_cast(nullif(trim(pct_blancs_inscrits), '') as double) as pct_blancs_inscrits,
    try_cast(nullif(trim(pct_blancs_votants), '') as double) as pct_blancs_votants,
    try_cast(nullif(trim(nuls), '') as integer) as nuls,
    try_cast(nullif(trim(pct_nuls_inscrits), '') as double) as pct_nuls_inscrits,
    try_cast(nullif(trim(pct_nuls_votants), '') as double) as pct_nuls_votants,
    try_cast(nullif(trim(exprimes), '') as integer) as exprimes,
    try_cast(nullif(trim(pct_exprimes_inscrits), '') as double) as pct_exprimes_inscrits,
    try_cast(nullif(trim(pct_exprimes_votants), '') as double) as pct_exprimes_votants
from prepared.municipales_2026_resultats_t2_communes_site;

create or replace table staging.stg_2026_resultats_t2_listes as
select
    nullif(trim(code_commune), '') as code_commune,
    nullif(trim(libelle_commune), '') as libelle_commune,
    nullif(trim(scope), '') as scope,
    nullif(trim(source_url), '') as source_url,
    try_cast(nullif(trim(rang_liste), '') as integer) as rang_liste,
    nullif(trim(panel_t2), '') as panel_t2,
    nullif(trim(libelle_liste), '') as libelle_liste,
    nullif(trim(rappel_candidature_relative_url), '') as rappel_candidature_relative_url,
    nullif(trim(conduite_par), '') as conduite_par,
    nullif(trim(nuance), '') as nuance,
    try_cast(nullif(trim(voix), '') as integer) as voix,
    try_cast(nullif(trim(pct_inscrits), '') as double) as pct_inscrits,
    try_cast(nullif(trim(pct_exprimes), '') as double) as pct_exprimes,
    try_cast(nullif(trim(sieges_cm), '') as integer) as sieges_cm,
    try_cast(nullif(trim(sieges_cc), '') as integer) as sieges_cc,
    try_cast(nullif(trim(gagnante_t2), '') as integer) as gagnante_t2
from prepared.municipales_2026_resultats_t2_listes_site;

create or replace table staging.stg_2026_bridge_t1_t2 as
select
    nullif(trim(code_commune), '') as code_commune,
    nullif(trim(libelle_commune), '') as libelle_commune,
    nullif(trim(code_departement), '') as code_departement,
    nullif(trim(departement), '') as departement,
    nullif(trim(panneau_t1), '') as panneau_t1,
    nullif(trim(head_last_name_t1), '') as head_last_name_t1,
    nullif(trim(head_first_name_t1), '') as head_first_name_t1,
    nullif(trim(code_nuance_t1), '') as code_nuance_t1,
    nullif(trim(nuance_t1), '') as nuance_t1,
    nullif(trim(libelle_liste_t1), '') as libelle_liste_t1,
    try_cast(nullif(trim(candidate_count_t1), '') as integer) as candidate_count_t1,
    nullif(trim(status_t2), '') as status_t2,
    nullif(trim(panneau_t2), '') as panneau_t2,
    nullif(trim(head_last_name_t2), '') as head_last_name_t2,
    nullif(trim(head_first_name_t2), '') as head_first_name_t2,
    nullif(trim(code_nuance_t2), '') as code_nuance_t2,
    nullif(trim(nuance_t2), '') as nuance_t2,
    nullif(trim(libelle_liste_t2), '') as libelle_liste_t2,
    try_cast(nullif(trim(candidate_count_t2), '') as integer) as candidate_count_t2,
    try_cast(nullif(trim(overlap_candidates), '') as integer) as overlap_candidates,
    try_cast(nullif(trim(n_significant_sources_in_target), '') as integer) as n_significant_sources_in_target,
    nullif(trim(heuristic_note), '') as heuristic_note
from prepared.municipales_2026_bridge_t1_t2_heuristique;

create or replace table staging.stg_2026_maires_sortants as
select
    nullif(trim(code_departement), '') as code_departement,
    nullif(trim(departement), '') as departement,
    nullif(trim(code_collectivite_statut_particulier), '') as code_collectivite_statut_particulier,
    nullif(trim(libelle_collectivite_statut_particulier), '') as libelle_collectivite_statut_particulier,
    nullif(trim(code_commune), '') as code_commune,
    nullif(trim(libelle_commune), '') as libelle_commune,
    nullif(trim(nom_elu), '') as nom_elu,
    nullif(trim(prenom_elu), '') as prenom_elu,
    nullif(trim(code_sexe), '') as code_sexe,
    nullif(trim(date_naissance), '') as date_naissance,
    nullif(trim(code_csp), '') as code_csp,
    nullif(trim(libelle_csp), '') as libelle_csp,
    nullif(trim(date_debut_mandat), '') as date_debut_mandat,
    nullif(trim(date_debut_fonction), '') as date_debut_fonction
from prepared.municipales_2026_maires_sortants;

create or replace table staging.stg_2026_conseillers_sortants as
select
    nullif(trim(code_departement), '') as code_departement,
    nullif(trim(departement), '') as departement,
    nullif(trim(code_collectivite_statut_particulier), '') as code_collectivite_statut_particulier,
    nullif(trim(libelle_collectivite_statut_particulier), '') as libelle_collectivite_statut_particulier,
    nullif(trim(code_commune), '') as code_commune,
    nullif(trim(libelle_commune), '') as libelle_commune,
    nullif(trim(nom_elu), '') as nom_elu,
    nullif(trim(prenom_elu), '') as prenom_elu,
    nullif(trim(code_sexe), '') as code_sexe,
    nullif(trim(date_naissance), '') as date_naissance,
    nullif(trim(code_csp), '') as code_csp,
    nullif(trim(libelle_csp), '') as libelle_csp,
    nullif(trim(date_debut_mandat), '') as date_debut_mandat,
    nullif(trim(libelle_fonction), '') as libelle_fonction,
    nullif(trim(date_debut_fonction), '') as date_debut_fonction,
    nullif(trim(code_nationalite), '') as code_nationalite
from prepared.municipales_2026_conseillers_sortants;

create or replace table staging.stg_2026_sieges_a_pourvoir as
select
    nullif(trim(code_departement), '') as code_departement,
    nullif(trim(departement), '') as departement,
    nullif(trim(code_epci), '') as code_epci,
    nullif(trim(libelle_epci), '') as libelle_epci,
    nullif(trim(code_commune), '') as code_commune,
    nullif(trim(libelle_commune), '') as libelle_commune,
    nullif(trim(code_commune_associee), '') as code_commune_associee,
    nullif(trim(libelle_commune_associee), '') as libelle_commune_associee,
    try_cast(nullif(trim(nb_bureaux_vote), '') as integer) as nb_bureaux_vote,
    try_cast(nullif(trim(population), '') as integer) as population,
    try_cast(nullif(trim(inscrits), '') as integer) as inscrits,
    try_cast(nullif(trim(nb_sieges_conseil_municipal), '') as integer) as nb_sieges_conseil_municipal,
    try_cast(nullif(trim(nb_sieges_conseil_communautaire), '') as integer) as nb_sieges_conseil_communautaire
from prepared.municipales_2026_sieges_a_pourvoir;

create or replace table staging.stg_2026_candidats_elus_t1 as
select
    nullif(trim(nom_personne), '') as nom_personne,
    nullif(trim(prenom_personne), '') as prenom_personne,
    nullif(trim(date_naissance), '') as date_naissance,
    nullif(trim(sexe), '') as sexe,
    nullif(trim(code_profession), '') as code_profession,
    try_cast(nullif(trim(effectif_legal), '') as integer) as effectif_legal,
    nullif(trim(code_departement), '') as code_departement,
    nullif(trim(code_commune), '') as code_commune,
    nullif(trim(elu_epci), '') as elu_epci,
    nullif(trim(code_nuance_liste), '') as code_nuance_liste,
    nullif(trim(code_personnalite), '') as code_personnalite,
    nullif(trim(tour_election), '') as tour_election
from prepared.municipales_2026_candidats_elus_t1;

create or replace table staging.stg_2020_candidatures_t1 as
select * from prepared.municipales_2020_candidatures_t1;

create or replace table staging.stg_2020_candidatures_t2 as
select * from prepared.municipales_2020_candidatures_t2;

create or replace table staging.stg_2020_resultats_t1 as
select * from prepared.municipales_2020_resultats_t1;

create or replace table staging.stg_2020_resultats_t2 as
select * from prepared.municipales_2020_resultats_t2;

