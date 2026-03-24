#!/usr/bin/env python3
import json
import sys
import urllib.error
import urllib.request
from pathlib import Path

from metabase_api import ROOT, load_env


QUESTIONS_DIR = ROOT / "bi" / "metabase" / "questions"
COLLECTION_NAME = "Municipales 2026"
COLLECTION_DESCRIPTION = (
    "Collection auto-geree par scripts/provision_metabase.py. "
    "Elle regroupe les questions et le dashboard de depart pour explorer le warehouse municipal 2026."
)
DASHBOARD_NAME = "Municipales 2026 - Gauche / LFI au 2d tour"
DASHBOARD_DESCRIPTION = (
    "Dashboard de depart sur la performance des listes de gauche au second tour, "
    "avec focus sur les configurations impliquant LFI. "
    "Les mesures sont descriptives et s'appuient sur les marts du warehouse."
)


LEFT_CODES = "LFI, LUG, LDVG, LSOC, LECO, LVEC, LCOM, LEXG"

TABLE_DOCS = {
    "mart_communes": {
        "display_name": "Communes",
        "description": "Une ligne par commune municipale de reference. Table de contexte communal pour croiser les analyses electorales.",
        "points_of_interest": (
            "Population municipale 2022, densite Insee 2025, AAV 2020 et variables fiscales sont deja pretes pour les croisements."
        ),
        "caveats": (
            "Cette table ne contient pas de resultats electoraux. Elle sert de dimension communale, pas de table de performance."
        ),
    },
    "mart_2026_listes_t1": {
        "display_name": "Listes 2026 - Premier tour",
        "description": "Une ligne par liste candidate au premier tour des municipales 2026, enrichie avec les resultats du tour et le contexte communal.",
        "points_of_interest": (
            "Bon point d'entree pour comprendre l'offre politique de depart, les nuances officielles et les scores du premier tour."
        ),
        "caveats": (
            "Le champ manual_lfi_coalition_coding_needed signale les nuances LUG ambiguës ; il ne prouve pas a lui seul la presence de LFI."
        ),
    },
    "mart_2026_listes_t2": {
        "display_name": "Listes 2026 - Second tour",
        "description": "Une ligne par liste presente au second tour des municipales 2026, avec rattachement heuristique aux sources du premier tour.",
        "points_of_interest": (
            "Table cle pour mesurer les performances au second tour et suivre les composantes du premier tour rattachees a chaque liste."
        ),
        "caveats": (
            "Le rattachement t1 -> t2 est heuristique. Pour auditer un cas limite, descendre dans mart_2026_bridge_t1_t2."
        ),
    },
    "mart_2026_bridge_t1_t2": {
        "display_name": "Bridge 2026 - Premier -> second tour",
        "description": "Une ligne par liste du premier tour, avec son devenir estime dans l'entre-deux-tours : maintien, fusion, retrait ou non-identification.",
        "points_of_interest": (
            "C'est la table d'audit de l'entre-deux-tours. Elle expose le statut t2, le recouvrement de candidats et les sources rattachees."
        ),
        "caveats": (
            "Le bridge repose sur des heuristiques de recouvrement et de rattachement. Il aide a documenter des cas, mais ne remplace pas une verification politique manuelle des alliances."
        ),
    },
    "mart_2026_second_tour_communes": {
        "display_name": "Communes 2026 - Second tour",
        "description": "Une ligne par commune ayant effectivement connu un second tour municipal en 2026, avec participation, sieges et maire sortant.",
        "points_of_interest": (
            "Table de perimetre du second tour. Utile pour suivre la participation, les blancs et nuls, ou isoler les communes concernes."
        ),
        "caveats": (
            "Les secteurs PLM restent presents dans les sources brutes mais les marts analytiques prioritaires ciblent surtout les communes municipales standard."
        ),
    },
    "mart_2020_left_context_communes": {
        "display_name": "Contexte gauche 2020 - Communes",
        "description": "Une ligne par commune normalisee a partir des resultats 2020, avec un contexte minimal sur la presence et la performance des listes de gauche.",
        "points_of_interest": (
            "Table utile pour replacer les communes de 2026 dans une trajectoire electorale plus longue, en gardant a l'esprit que la couverture 2020 n'est pas complete."
        ),
        "caveats": (
            "Le codage 2020 est plus heterogene et la couverture des seconds tours 2020 ne recouvre qu'une partie des communes observees en 2026. Cette table sert de contexte, pas de base causale."
        ),
    },
    "mart_left_lfi_listes_t2": {
        "display_name": "Listes de gauche / LFI - Second tour",
        "description": "Une ligne par liste de gauche presente au second tour, avec les flags utiles pour distinguer LFI, autres composantes de gauche et alliances explicites.",
        "points_of_interest": (
            "Bon niveau pour analyser la performance d'une liste de gauche au second tour avant de resumer au niveau commune."
        ),
        "caveats": (
            "Plusieurs lignes peuvent appartenir a la meme commune si plusieurs listes de gauche restent en lice au second tour."
        ),
    },
    "mart_left_lfi_communes_t2": {
        "display_name": "Communes de gauche / LFI - Second tour",
        "description": "Une ligne par commune avec au moins une liste de gauche au second tour. La ligne retient la meilleure liste de gauche de la commune au t2.",
        "points_of_interest": (
            "Mart analytique de reference pour comparer les configurations avec LFI versus sans LFI au niveau commune."
        ),
        "caveats": (
            "Quand plusieurs listes de gauche sont presentes au second tour, la ligne ne retient que la meilleure d'entre elles. Utiliser mart_left_lfi_explorer_communes ou mart_left_lfi_listes_t2 pour la configuration complete."
        ),
    },
    "mart_left_lfi_contest_communes": {
        "display_name": "Concours - Communes gauche / LFI",
        "description": "Une ligne par commune avec au moins une liste de gauche au second tour, enrichie pour la question critique sur l'alliance LFI et le reste de la gauche.",
        "points_of_interest": (
            "Ce mart regroupe les indicateurs les plus utiles pour le concours : niveau electoral t2, evolution t1 -> t2 en pourcentage et en voix, contexte de participation, configuration du second tour, sortant et points de repere 2020."
        ),
        "caveats": (
            "Le mart reste descriptif. Il structure mieux la comparaison entre groupes, mais il ne fabrique pas le contrefactuel absent. Les colonnes 2020 sont inegalement renseignees selon la couverture historique."
        ),
    },
    "mart_left_lfi_explorer_communes": {
        "display_name": "Explorer communes - Gauche / LFI",
        "description": "Une ligne par commune, pensee pour l'exploration no-code des cas gauche/LFI entre les deux tours.",
        "points_of_interest": (
            "Commencer ici pour jouer avec les cas. Les colonnes t1_* decrivent l'offre de gauche au premier tour ; les colonnes t2_* decrivent la configuration au second tour."
        ),
        "caveats": (
            "Cette table simplifie au niveau commune. Pour comprendre finement une fusion ou un retrait, il faut revenir aux listes et au bridge t1 -> t2."
        ),
    },
}


COMMON_FIELD_DOCS = {
    "abstentions_t2": "Nombre d'abstentions au second tour.",
    "alliance_group": (
        "Groupe analytique strict de la meilleure liste de gauche au second tour : "
        "alliance_avec_lfi, alliance_sans_lfi ou pas_alliance_explicite."
    ),
    "blancs_t2": "Nombre de bulletins blancs au second tour.",
    "broad_lfi_group": (
        "Groupe large de comparaison : avec_lfi si la liste t2 a une composante LFI directe ou rattachee ; sans_lfi sinon."
    ),
    "candidate_count": "Nombre de candidats sur la liste.",
    "candidate_count_t1": "Nombre de candidats sur la liste du premier tour.",
    "candidate_count_t2": "Nombre de candidats sur la liste du second tour.",
    "categorie_aav2020": "Categorie de la commune dans l'aire d'attraction des villes 2020 de l'Insee.",
    "code_aav2020": "Code de l'aire d'attraction des villes 2020 de l'Insee.",
    "code_arrondissement": "Code d'arrondissement administratif.",
    "code_canton": "Code du canton.",
    "code_collectivite": "Code de collectivite territoriale associe dans le COG.",
    "code_commune": "Code INSEE a cinq caracteres de la commune.",
    "code_commune_parent": "Code de la commune parent quand la commune est rattachee dans le COG.",
    "code_densite_2025": "Code de la grille communale de densite Insee 2025.",
    "code_densite_7_2025": "Code detaille a 7 classes de densite Insee 2025.",
    "code_densite_aav_2025": "Code de densite de l'aire d'attraction des villes 2025.",
    "code_departement": "Code du departement.",
    "code_nuance": "Code nuance officiel attribue a la liste au premier tour.",
    "code_nuance_t1": "Code nuance officiel attribue a la liste au premier tour.",
    "code_nuance_t2": "Code nuance officiel ou reconstruit attribue a la liste au second tour.",
    "code_region": "Code de la region.",
    "commune_level_left_unique_t2": "Flag valant 1 si une seule liste de gauche est presente au second tour dans la commune.",
    "delta_turnout_vs_t1": "Evolution du taux de participation entre le premier et le second tour, en points de pourcentage des inscrits.",
    "delta_voix_vs_t1_best_left": "Nombre de voix gagnees ou perdues par la liste de gauche retenue au second tour par rapport a la meilleure liste de gauche du premier tour.",
    "delta_voix_vs_t1_total_left": "Nombre de voix gagnees ou perdues par la liste de gauche retenue au second tour par rapport au total des voix de gauche du premier tour.",
    "delta_vs_2020_best_left_t2_pct": "Score de la meilleure liste de gauche au second tour en 2026 moins le meilleur score de gauche observe au second tour 2020 dans la meme commune, quand cette reference existe.",
    "delta_vs_t1_total_left": "Score t2 de la liste de gauche retenue moins le total des listes de gauche au premier tour, en points de pourcentage des exprimes.",
    "departement": "Libelle du departement.",
    "elu_t1": "Flag valant 1 si la liste est elue des le premier tour.",
    "explicit_left_fusion": "Flag valant 1 si une liste du second tour agrège explicitement une source LFI et une autre source de gauche.",
    "exprimes_t1": "Nombre de suffrages exprimes au premier tour dans la commune.",
    "exprimes_t1_commune": "Nombre total de suffrages exprimes au premier tour dans la commune.",
    "exprimes_t2": "Nombre de suffrages exprimes au second tour dans la commune.",
    "gagnante_t2": "Flag valant 1 si la liste arrive premiere au second tour dans la commune.",
    "has_lfi_source": "Flag valant 1 si une composante LFI apparait parmi les sources du premier tour rattachees a la liste du second tour.",
    "has_non_lfi_left_source": "Flag valant 1 si une composante de gauche non LFI apparait parmi les sources du premier tour rattachees a la liste du second tour.",
    "head_first_name": "Prenom de la tete de liste.",
    "head_first_name_t1": "Prenom de la tete de liste au premier tour.",
    "head_first_name_t2": "Prenom de la tete de liste au second tour.",
    "head_last_name": "Nom de famille de la tete de liste.",
    "head_last_name_t1": "Nom de famille de la tete de liste au premier tour.",
    "head_last_name_t2": "Nom de famille de la tete de liste au second tour.",
    "head_is_outgoing_mayor": "Flag valant 1 si la tete de liste retenue au second tour est aussi le maire sortant de la commune.",
    "heuristic_note": "Commentaire technique sur la maniere dont la liste du premier tour a ete rattachee au second tour.",
    "impot_net_total": "Montant total d'impot net paye par les foyers fiscaux de la commune.",
    "inscrits_sieges_source": "Nombre d'inscrits utilise dans la source de calcul des sieges.",
    "inscrits_t1": "Nombre d'electeurs inscrits au premier tour.",
    "inscrits_t2": "Nombre d'electeurs inscrits au second tour.",
    "is_left": f"Flag valant 1 si la nuance du premier tour est consideree comme a gauche dans le projet ({LEFT_CODES}).",
    "is_left_t2": f"Flag valant 1 si la nuance du second tour est consideree comme a gauche dans le projet ({LEFT_CODES}).",
    "is_lfi_nuance": "Flag valant 1 si la nuance officielle du premier tour est LFI.",
    "is_lfi_nuance_t2": "Flag valant 1 si la nuance officielle du second tour est LFI.",
    "is_union_left_nuance": "Flag valant 1 si la nuance officielle du premier tour est LUG, c'est-a-dire union de la gauche.",
    "left_multi_source_without_lfi": "Flag valant 1 si une liste du second tour agrège plusieurs sources de gauche sans composante LFI.",
    "left_source_codes_t1": "Liste pipee des codes nuance du premier tour rattaches a la liste du second tour, en ne gardant que les composantes de gauche.",
    "libelle_aav2020": "Libelle de l'aire d'attraction des villes 2020 de l'Insee.",
    "libelle_abrege": "Libelle abrege de la liste au premier tour.",
    "libelle_abrege_t2": "Libelle abrege de la liste au second tour.",
    "libelle_commune": "Nom de la commune.",
    "libelle_densite_2025": "Libelle de la grille communale de densite Insee 2025.",
    "libelle_densite_7_2025": "Libelle detaille a 7 classes de densite Insee 2025.",
    "libelle_densite_aav_2025": "Libelle de densite de l'aire d'attraction des villes 2025.",
    "libelle_liste": "Libelle long de la liste au premier tour.",
    "libelle_liste_t1": "Libelle long de la liste au premier tour.",
    "libelle_liste_t2": "Libelle long de la liste au second tour.",
    "maire_sortant_csp": "Categorie socio-professionnelle du maire sortant quand elle est disponible.",
    "maire_sortant_nom": "Nom de famille du maire sortant.",
    "maire_sortant_prenom": "Prenom du maire sortant.",
    "maire_sortant_sexe": "Sexe du maire sortant dans la source.",
    "manual_lfi_coalition_coding_needed": (
        "Flag valant 1 quand la nuance du premier tour est LUG. Cela signifie que la nuance seule ne suffit pas a dire si LFI est dans l'alliance ; un audit manuel peut etre necessaire."
    ),
    "n_listes_t1": "Nombre total de listes presentes au premier tour dans la commune.",
    "n_listes_t1_2020": "Nombre total de listes observees au premier tour de 2020 dans la commune.",
    "n_listes_t2_2020": "Nombre total de listes observees au second tour de 2020 dans la commune.",
    "n_listes_t2_total": "Nombre total de listes presentes au second tour 2026 dans la commune, toutes familles politiques confondues.",
    "n_distinct_left_sources": "Nombre de nuances de gauche distinctes rattachees a la liste du second tour.",
    "n_distinct_sources": "Nombre total de nuances distinctes rattachees a la liste du second tour.",
    "n_left_lists_t2_in_commune": "Nombre de listes de gauche presentes dans la commune au second tour.",
    "n_significant_sources_in_target": "Nombre de listes du premier tour qui contribuent de facon significative a la cible retenue au second tour.",
    "nb_bureaux_vote": "Nombre de bureaux de vote dans la commune.",
    "nb_foyers_fiscaux": "Nombre de foyers fiscaux dans la commune.",
    "nb_foyers_fiscaux_imposes": "Nombre de foyers fiscaux imposes dans la commune.",
    "nb_sieges_conseil_communautaire": "Nombre de sieges a pourvoir au conseil communautaire.",
    "nb_sieges_conseil_municipal": "Nombre de sieges a pourvoir au conseil municipal.",
    "ncc": "Nom en clair de la commune dans le COG.",
    "nccenr": "Nom de la commune en forme enrichie dans le COG.",
    "nuance": "Libelle nuance officiel attribue a la liste au premier tour.",
    "nuance_t1": "Libelle nuance officiel attribue a la liste au premier tour.",
    "nuance_t2": "Libelle nuance officiel ou reconstruit attribue a la liste au second tour.",
    "nuls_t2": "Nombre de bulletins nuls au second tour.",
    "overlap_candidates": "Nombre de candidats communs entre une liste du premier tour et sa meilleure cible retenue au second tour.",
    "panneau": "Numero officiel de panneau de la liste au premier tour.",
    "panneau_t1": "Numero officiel de panneau de la liste au premier tour.",
    "panneau_t2": "Numero officiel de panneau de la liste au second tour.",
    "part_foyers_fiscaux_imposes": "Part des foyers fiscaux imposes parmi l'ensemble des foyers fiscaux de la commune.",
    "pct_abstentions_inscrits": "Part des abstentions rapportee aux inscrits.",
    "pct_abstentions_inscrits_t1": "Part des abstentions au premier tour rapportee aux inscrits.",
    "pct_blancs_inscrits": "Part des bulletins blancs rapportee aux inscrits.",
    "pct_blancs_votants": "Part des bulletins blancs rapportee aux votants.",
    "pct_exprimes_inscrits": "Part des suffrages exprimes rapportee aux inscrits.",
    "pct_exprimes_t1": "Score de la liste au premier tour, en pourcentage des suffrages exprimes.",
    "pct_exprimes_t2": "Score de la liste au second tour, en pourcentage des suffrages exprimes.",
    "pct_exprimes_votants": "Part des suffrages exprimes rapportee aux votants.",
    "pct_inscrits_t1": "Score de la liste au premier tour, en pourcentage des inscrits.",
    "pct_inscrits_t2": "Score de la liste au second tour, en pourcentage des inscrits.",
    "pct_nuls_inscrits": "Part des bulletins nuls rapportee aux inscrits.",
    "pct_nuls_votants": "Part des bulletins nuls rapportee aux votants.",
    "pct_votants_inscrits": "Part des votants rapportee aux inscrits.",
    "pct_votants_inscrits_t1": "Taux de participation au premier tour, rapporte aux inscrits.",
    "pct_votants_inscrits_t2": "Taux de participation au second tour, rapporte aux inscrits.",
    "population_municipale_2022": "Population municipale Insee 2022.",
    "population_sieges_source": "Population retenue dans la source de calcul des sieges.",
    "rang_arrivee_t1": "Rang d'arrivee de la liste au premier tour dans la commune.",
    "rang_liste": "Rang de la liste tel qu'extrait sur la page communale du second tour.",
    "retraites_pensions_montant": "Montant total des revenus de retraites et pensions dans la commune.",
    "retraites_pensions_nb_foyers": "Nombre de foyers fiscaux percevant des retraites ou pensions.",
    "revenu_fiscal_reference_foyers": "Somme des revenus fiscaux de reference des foyers de la commune.",
    "revenu_fiscal_reference_foyers_imposes": "Somme des revenus fiscaux de reference des foyers imposes.",
    "revenu_fiscal_reference_moyen_par_foyer": "Revenu fiscal de reference moyen par foyer fiscal.",
    "ratio_voix_t2_vs_t1_total_left": "Rapport entre les voix obtenues par la liste de gauche retenue au second tour et le total des voix de gauche du premier tour. Une valeur inferieure a 1 signale une perte de voix.",
    "scope": "Perimetre de la page ou de la source web du second tour.",
    "sieges_cc_t1": "Nombre de sieges communautaires obtenus par la liste au premier tour.",
    "sieges_cc_t2": "Nombre de sieges communautaires obtenus par la liste au second tour.",
    "sieges_cm_t1": "Nombre de sieges municipaux obtenus par la liste au premier tour.",
    "sieges_cm_t2": "Nombre de sieges municipaux obtenus par la liste au second tour.",
    "source_codes_t1": "Liste pipee des codes nuance du premier tour rattaches a la liste du second tour.",
    "source_relative_url": "Chemin relatif vers la page officielle du second tour sur le site du ministere de l'Interieur.",
    "source_url": "URL source utilisee pour le second tour ou la page de resultats de la liste.",
    "status_t2": (
        "Statut heuristique de la liste du premier tour dans l'entre-deux-tours : maintenue, fusion, rattachement_probable, retiree_ou_non_identifiee ou pas_de_second_tour."
    ),
    "t1_best_left_pct_exprimes_2020": "Meilleur score individuel de gauche observe au premier tour de 2020 dans la commune, en pourcentage des exprimes.",
    "t1_best_left_voix_2020": "Nombre de voix de la meilleure liste de gauche observee au premier tour de 2020 dans la commune.",
    "t1_best_left_pct_exprimes": "Meilleur score individuel d'une liste de gauche au premier tour dans la commune, en pourcentage des exprimes.",
    "t1_best_left_voix": "Nombre de voix de la meilleure liste de gauche au premier tour dans la commune.",
    "t1_left_count_2020": "Nombre de listes de gauche observees au premier tour de 2020 dans la commune.",
    "t1_left_fragmentation_margin_pct": "Ecart entre le total de gauche au premier tour et le score de la meilleure liste de gauche. Plus il est eleve, plus la gauche etait dispersee au premier tour.",
    "t1_total_left_pct_exprimes_2020": "Somme des scores des listes de gauche au premier tour de 2020 dans la commune, en pourcentage des exprimes.",
    "t1_total_left_voix_2020": "Somme des voix de gauche observees au premier tour de 2020 dans la commune.",
    "t1_total_left_pct_exprimes": "Somme des scores des listes de gauche au premier tour dans la commune, en pourcentage des exprimes.",
    "t1_total_left_voix": "Somme des voix des listes de gauche au premier tour dans la commune.",
    "tncc": "Type de nom en clair de la commune dans le COG.",
    "t2_has_three_plus_lists": "Flag valant 1 quand le second tour oppose au moins trois listes dans la commune.",
    "t2_is_duel": "Flag valant 1 quand le second tour se joue en duel entre deux listes dans la commune.",
    "t2_left_count_2020": "Nombre de listes de gauche observees au second tour de 2020 dans la commune.",
    "best_left_pct_exprimes_t2_2020": "Meilleur score de gauche observe au second tour de 2020 dans la commune, en pourcentage des exprimes.",
    "best_left_voix_t2_2020": "Nombre de voix du meilleur score de gauche observe au second tour de 2020 dans la commune.",
    "left_win_t2_2020": "Flag valant 1 si une liste de gauche arrive premiere au second tour de 2020 dans la commune.",
    "traitements_salaires_montant": "Montant total des revenus de traitements et salaires dans la commune.",
    "traitements_salaires_nb_foyers": "Nombre de foyers fiscaux percevant des traitements et salaires.",
    "type_commune": "Type de commune dans le COG. Dans mart_communes, la valeur attendue est COM.",
    "voix_t1": "Nombre de voix obtenues par la liste au premier tour.",
    "voix_t2": "Nombre de voix obtenues par la liste au second tour.",
    "votants_t1": "Nombre de votants au premier tour.",
    "votants_t2": "Nombre de votants au second tour.",
    "has_2020_t1": "Flag valant 1 si une observation 2020 de premier tour est disponible pour la commune dans la table de contexte historique.",
    "has_2020_t2": "Flag valant 1 si une observation 2020 de second tour est disponible pour la commune dans la table de contexte historique.",
}


TABLE_FIELD_DOCS = {
    "mart_left_lfi_explorer_communes": {
        "t1_left_codes": "Codes nuance des listes de gauche presentes au premier tour dans la commune, concatenes avec un separateur pipe.",
        "t1_left_labels": "Libelles des listes de gauche presentes au premier tour dans la commune, concatenes avec un separateur pipe.",
        "t2_left_codes": "Codes nuance des listes de gauche presentes au second tour dans la commune, concatenes avec un separateur pipe.",
        "t2_left_labels": "Libelles des listes de gauche presentes au second tour dans la commune, concatenes avec un separateur pipe.",
    }
}


def prettify_token(token: str) -> str:
    special = {
        "aav2020": "AAV 2020",
        "lfi": "LFI",
        "t1": "T1",
        "t2": "T2",
        "pct": "%",
        "insee": "Insee",
        "url": "URL",
        "id": "ID",
        "nb": "Nb",
        "cm": "CM",
        "cc": "CC",
    }
    if token in special:
        return special[token]
    if token.isdigit():
        return token
    return token.capitalize()


def prettify_field_name(name: str) -> str:
    text = " ".join(prettify_token(token) for token in name.split("_"))
    text = text.replace("% ", "% ")
    text = text.replace(" Aav ", " AAV ")
    text = text.replace(" Url", " URL")
    text = text.replace(" T1", " T1")
    text = text.replace(" T2", " T2")
    text = text.replace(" Lfi", " LFI")
    return text


def derive_pattern_description(field_name: str):
    best_left = {
        "label": "Libelle de la meilleure liste de gauche au second tour dans la commune.",
        "nuance": "Nuance de la meilleure liste de gauche au second tour dans la commune.",
        "pct_exprimes": "Score de la meilleure liste de gauche au second tour, en pourcentage des exprimes.",
        "gagnante": "Flag valant 1 si la meilleure liste de gauche au second tour arrive premiere dans la commune.",
        "source_codes_t1": "Codes nuance du premier tour rattaches a la meilleure liste de gauche au second tour.",
        "left_source_codes_t1": "Codes nuance de gauche du premier tour rattaches a la meilleure liste de gauche au second tour.",
    }
    surviving_left = {
        "label": "Libelle de la liste de gauche survivante retenue pour l'exploration communale.",
        "nuance": "Nuance de la liste de gauche survivante retenue pour l'exploration communale.",
        "pct_exprimes": "Score de la liste de gauche survivante, en pourcentage des exprimes.",
        "gagnante": "Flag valant 1 si la liste de gauche survivante arrive premiere au second tour.",
        "has_lfi_source": "Flag valant 1 si la liste de gauche survivante a une composante LFI parmi ses sources du premier tour.",
        "has_non_lfi_left_source": "Flag valant 1 si la liste de gauche survivante a une composante de gauche non LFI parmi ses sources du premier tour.",
        "explicit_fusion_with_lfi": "Flag valant 1 si la liste de gauche survivante correspond a une alliance explicite entre LFI et une autre composante de gauche.",
        "explicit_fusion_without_lfi": "Flag valant 1 si la liste de gauche survivante correspond a une alliance explicite de gauche sans LFI.",
        "source_codes_t1": "Codes nuance du premier tour rattaches a la liste de gauche survivante.",
        "left_source_codes_t1": "Codes nuance de gauche du premier tour rattaches a la liste de gauche survivante.",
    }
    t1 = {
        "left_count": "Nombre de listes de gauche presentes au premier tour dans la commune.",
        "lfi_count": "Nombre de listes LFI presentes au premier tour dans la commune.",
        "non_lfi_left_count": "Nombre de listes de gauche non LFI presentes au premier tour dans la commune.",
        "has_left": "Flag valant 1 si la commune a au moins une liste de gauche au premier tour.",
        "has_lfi_and_other_left": "Flag valant 1 si la commune a a la fois une liste LFI et une autre liste de gauche au premier tour.",
        "left_codes": "Codes nuance des listes de gauche presentes au premier tour dans la commune.",
        "left_labels": "Libelles des listes de gauche presentes au premier tour dans la commune.",
    }
    t2 = {
        "left_count": "Nombre de listes de gauche presentes au second tour dans la commune.",
        "lfi_count": "Nombre de listes LFI presentes au second tour dans la commune.",
        "non_lfi_left_count": "Nombre de listes de gauche non LFI presentes au second tour dans la commune.",
        "has_left": "Flag valant 1 si la commune a au moins une liste de gauche au second tour.",
        "has_lfi_and_other_left": "Flag valant 1 si la commune a a la fois une liste LFI et une autre liste de gauche au second tour.",
        "single_left_list": "Flag valant 1 si une seule liste de gauche reste en lice au second tour dans la commune.",
        "multiple_left_lists": "Flag valant 1 si au moins deux listes de gauche restent en lice au second tour dans la commune.",
        "left_codes": "Codes nuance des listes de gauche presentes au second tour dans la commune.",
        "left_labels": "Libelles des listes de gauche presentes au second tour dans la commune.",
    }
    for prefix, mapping in [
        ("best_left_t2_", best_left),
        ("surviving_left_", surviving_left),
        ("t1_", t1),
        ("t2_", t2),
    ]:
        if field_name.startswith(prefix):
            return mapping.get(field_name[len(prefix) :])
    return None


def field_description(table_name: str, field_name: str):
    table_specific = TABLE_FIELD_DOCS.get(table_name, {})
    if field_name in table_specific:
        return table_specific[field_name]
    if field_name in COMMON_FIELD_DOCS:
        return COMMON_FIELD_DOCS[field_name]
    return derive_pattern_description(field_name)


def native_query_spec(name: str, sql_file: str, display: str, description: str, layout=None):
    return {
        "name": name,
        "kind": "native",
        "sql_file": sql_file,
        "display": display,
        "description": description,
        "layout": layout,
    }


def source_table_spec(name: str, table_name: str, description: str, layout=None):
    return {
        "name": name,
        "kind": "source-table",
        "table_name": table_name,
        "display": "table",
        "description": description,
        "layout": layout,
    }


QUESTION_SPECS = [
    native_query_spec(
        "Perimetre - Communes avec second tour",
        "01_kpi_second_round_communes.sql",
        "scalar",
        "Nombre de communes ayant effectivement connu un second tour municipal en 2026.",
        {"row": 0, "col": 0, "size_x": 6, "size_y": 3},
    ),
    native_query_spec(
        "Perimetre - Communes avec au moins une gauche au T2",
        "02_kpi_left_t2_communes.sql",
        "scalar",
        "Nombre de communes avec au moins une liste de gauche au second tour.",
        {"row": 0, "col": 6, "size_x": 6, "size_y": 3},
    ),
    native_query_spec(
        "Comparaison - Gauches avec vs sans LFI (nb communes)",
        "03_broad_lfi_counts.sql",
        "bar",
        "Comparaison descriptive du nombre de communes selon la presence ou non d'une composante LFI dans la meilleure liste de gauche au second tour.",
        {"row": 3, "col": 0, "size_x": 8, "size_y": 6},
    ),
    native_query_spec(
        "Comparaison - Gauches avec vs sans LFI (score moyen T2)",
        "04_broad_lfi_score.sql",
        "bar",
        "Score moyen au second tour de la meilleure liste de gauche par groupe large avec_lfi versus sans_lfi.",
        {"row": 3, "col": 8, "size_x": 8, "size_y": 6},
    ),
    native_query_spec(
        "Comparaison - Gauches avec vs sans LFI (taux de victoire)",
        "05_broad_lfi_win_rate.sql",
        "bar",
        "Taux de victoire au second tour de la meilleure liste de gauche par groupe large avec_lfi versus sans_lfi.",
        {"row": 3, "col": 16, "size_x": 8, "size_y": 6},
    ),
    native_query_spec(
        "Sous-univers - Alliances explicites de gauche",
        "06_explicit_alliances_summary.sql",
        "table",
        "Sous-echantillon des communes ou une alliance explicite de gauche a ete reconstruite entre les deux tours.",
        {"row": 9, "col": 0, "size_x": 10, "size_y": 6},
    ),
    native_query_spec(
        "Territoires - Repartition par departement",
        "07_department_breakdown.sql",
        "table",
        "Repartition departementale des communes de gauche au second tour, distinguee selon la presence ou non de LFI.",
        {"row": 9, "col": 10, "size_x": 14, "size_y": 6},
    ),
    source_table_spec(
        "Explorer - Communes gauche / LFI",
        "mart_left_lfi_explorer_communes",
        "Question basee directement sur la table d'exploration communale. C'est le meilleur point d'entree pour filtrer les cas sans ecrire de SQL.",
        {"row": 15, "col": 0, "size_x": 24, "size_y": 12},
    ),
    source_table_spec(
        "Explorer - Listes 2026 T1",
        "mart_2026_listes_t1",
        "Question basee directement sur la table des listes du premier tour.",
    ),
    source_table_spec(
        "Explorer - Listes 2026 T2",
        "mart_2026_listes_t2",
        "Question basee directement sur la table des listes du second tour.",
    ),
    source_table_spec(
        "Explorer - Bridge T1 -> T2",
        "mart_2026_bridge_t1_t2",
        "Question basee directement sur la table de passage du premier vers le second tour.",
    ),
    source_table_spec(
        "Explorer - Communes second tour 2026",
        "mart_2026_second_tour_communes",
        "Question basee directement sur le perimetre communal du second tour.",
    ),
    source_table_spec(
        "Explorer - Communes",
        "mart_communes",
        "Question basee directement sur la dimension communale de contexte.",
    ),
]


MANAGED_QUESTION_NAMES = {spec["name"] for spec in QUESTION_SPECS}


class MetabaseClient:
    def __init__(self):
        self.base_url, self.api_key = load_env()
        self.base_url = self.base_url.rstrip("/")

    def request(self, method: str, path: str, payload=None):
        url = f"{self.base_url}{path}"
        data = None
        headers = {"X-API-Key": self.api_key}
        if payload is not None:
            data = json.dumps(payload).encode("utf-8")
            headers["Content-Type"] = "application/json"
        request = urllib.request.Request(url, data=data, headers=headers, method=method)
        try:
            with urllib.request.urlopen(request, timeout=60) as response:
                raw = response.read().decode("utf-8")
                return json.loads(raw) if raw else None
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", errors="replace")
            raise RuntimeError(f"Metabase API error {exc.code} {exc.reason} on {path}: {body}") from exc

    def sync_schema(self, database_id: int):
        try:
            self.request("POST", f"/api/database/{database_id}/sync_schema")
            print(f"metabase: schema sync requested for database {database_id}", flush=True)
        except RuntimeError as exc:
            print(f"metabase: schema sync skipped ({exc})", flush=True)


def load_sql(sql_file: str) -> str:
    return (QUESTIONS_DIR / sql_file).read_text(encoding="utf-8").strip()


def get_database(client: MetabaseClient):
    databases = client.request("GET", "/api/database")["data"]
    for database in databases:
        if database["name"] == "Marts":
            return database
    raise RuntimeError("Base Metabase 'Marts' introuvable. Verifie que la base SQLite a bien ete ajoutee dans Metabase.")


def get_tables_and_fields(client: MetabaseClient, database_id: int):
    metadata = client.request("GET", f"/api/database/{database_id}/metadata")
    table_map = {}
    for table in metadata["tables"]:
        table_map[table["name"]] = table
    return table_map


def sync_metadata(client: MetabaseClient, table_map):
    print("metabase: sync table metadata", flush=True)
    for table_name, table in table_map.items():
        if table_name not in TABLE_DOCS:
            continue
        doc = TABLE_DOCS[table_name]
        client.request(
            "PUT",
            f"/api/table/{table['id']}",
            {
                "display_name": doc["display_name"],
                "description": doc["description"],
                "points_of_interest": doc["points_of_interest"],
                "caveats": doc["caveats"],
            },
        )
    print("metabase: sync field metadata", flush=True)
    for table_name, table in table_map.items():
        for field in table.get("fields", []):
            description = field_description(table_name, field["name"])
            if not description:
                continue
            client.request(
                "PUT",
                f"/api/field/{field['id']}",
                {
                    "display_name": prettify_field_name(field["name"]),
                    "description": description,
                },
            )


def ensure_collection(client: MetabaseClient):
    collections = client.request("GET", "/api/collection")
    for collection in collections:
        if collection["name"] == COLLECTION_NAME:
            return collection["id"]
    created = client.request(
        "POST",
        "/api/collection",
        {"name": COLLECTION_NAME, "description": COLLECTION_DESCRIPTION},
    )
    return created["id"]


def cleanup_managed_content(client: MetabaseClient, collection_id: int):
    dashboards = client.request("GET", "/api/dashboard")
    for dashboard in dashboards:
        if dashboard.get("collection_id") == collection_id and dashboard["name"] == DASHBOARD_NAME:
            client.request("DELETE", f"/api/dashboard/{dashboard['id']}")
            print(f"metabase: deleted existing dashboard '{DASHBOARD_NAME}'", flush=True)

    cards = client.request("GET", "/api/card?f=all")
    for card in cards:
        if card.get("collection_id") == collection_id and card["name"] in MANAGED_QUESTION_NAMES:
            client.request("DELETE", f"/api/card/{card['id']}")
            print(f"metabase: deleted existing card '{card['name']}'", flush=True)

    temp_prefix = "ZZ Test"
    for dashboard in dashboards:
        if dashboard["name"].startswith(temp_prefix):
            client.request("DELETE", f"/api/dashboard/{dashboard['id']}")
    for card in cards:
        if card["name"].startswith(temp_prefix):
            client.request("DELETE", f"/api/card/{card['id']}")


def create_dashboard(client: MetabaseClient, collection_id: int):
    created = client.request(
        "POST",
        "/api/dashboard",
        {
            "name": DASHBOARD_NAME,
            "description": DASHBOARD_DESCRIPTION,
            "collection_id": collection_id,
        },
    )
    print(f"metabase: created dashboard '{DASHBOARD_NAME}'", flush=True)
    return created["id"]


def build_dataset_query(spec, database_id: int, table_map):
    if spec["kind"] == "native":
        return {
            "type": "native",
            "native": {"query": load_sql(spec["sql_file"])},
            "database": database_id,
        }
    table_id = table_map[spec["table_name"]]["id"]
    return {
        "type": "query",
        "query": {"source-table": table_id},
        "database": database_id,
    }


def create_cards(client: MetabaseClient, database_id: int, collection_id: int, dashboard_id: int, table_map):
    created_cards = []
    for spec in QUESTION_SPECS:
        payload = {
            "name": spec["name"],
            "display": spec["display"],
            "description": spec["description"],
            "visualization_settings": {},
            "dataset_query": build_dataset_query(spec, database_id, table_map),
            "collection_id": collection_id,
        }
        if spec.get("layout"):
            payload["dashboard_id"] = dashboard_id
        card = client.request("POST", "/api/card", payload)
        created_cards.append(card)
        print(f"metabase: created card '{spec['name']}'", flush=True)
    return created_cards


def layout_dashboard(client: MetabaseClient, dashboard_id: int, cards):
    dashboard = client.request("GET", f"/api/dashboard/{dashboard_id}")
    dashcard_by_card_id = {
        dashcard.get("card_id"): dashcard
        for dashcard in dashboard.get("dashcards", [])
        if dashcard.get("card_id") is not None
    }
    desired = []
    for spec in QUESTION_SPECS:
        layout = spec.get("layout")
        if not layout:
            continue
        card = next(card for card in cards if card["name"] == spec["name"])
        dashcard = dashcard_by_card_id.get(card["id"])
        if not dashcard:
            raise RuntimeError(f"Dashcard introuvable pour la carte '{card['name']}'")
        desired.append(
            {
                "id": dashcard["id"],
                "card_id": dashcard["card_id"],
                "row": layout["row"],
                "col": layout["col"],
                "size_x": layout["size_x"],
                "size_y": layout["size_y"],
                "parameter_mappings": [],
                "series": [],
                "inline_parameters": [],
            }
        )
    client.request("PUT", f"/api/dashboard/{dashboard_id}/cards", {"cards": desired})
    print(f"metabase: dashboard layout updated ({len(desired)} cards)", flush=True)


def summarize(cards, collection_id: int, dashboard_id: int):
    print("metabase: done", flush=True)
    print(f"collection_id: {collection_id}")
    print(f"dashboard_id: {dashboard_id}")
    print(f"cards_created: {len(cards)}")


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "all"
    if mode not in {"all", "metadata", "content"}:
        raise SystemExit("Usage: python3 scripts/provision_metabase.py [all|metadata|content]")

    client = MetabaseClient()
    database = get_database(client)
    database_id = database["id"]

    client.sync_schema(database_id)
    table_map = get_tables_and_fields(client, database_id)

    if mode in {"all", "metadata"}:
        sync_metadata(client, table_map)

    if mode in {"all", "content"}:
        collection_id = ensure_collection(client)
        cleanup_managed_content(client, collection_id)
        dashboard_id = create_dashboard(client, collection_id)
        cards = create_cards(client, database_id, collection_id, dashboard_id, table_map)
        layout_dashboard(client, dashboard_id, cards)
        summarize(cards, collection_id, dashboard_id)


if __name__ == "__main__":
    main()
