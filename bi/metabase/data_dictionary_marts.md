# Dictionnaire Des Champs Metabase

## Pourquoi ce document

Les tables exposees dans Metabase viennent du schema `marts` du warehouse analytique.

Ce document sert a expliquer :
- ce que veut dire chaque champ important ;
- comment il est calcule ;
- dans quelles limites il faut l'interpreter.

## Reponse rapide : `manual_lfi_coalition_coding_needed`

Champ concerne :
- `mart_2026_listes_t1.manual_lfi_coalition_coding_needed`

Signification :
- `1` quand la liste du 1er tour a la nuance `LUG`
- `0` sinon

Pourquoi :
- `LUG` signifie `liste d'union de la gauche`
- cette nuance ne dit pas, a elle seule, si `LFI` fait effectivement partie de l'alliance
- donc on marque ces cas comme `manual coding needed`

Calcul :
- `manual_lfi_coalition_coding_needed = 1 si code_nuance = 'LUG', sinon 0`

Interpretation correcte :
- ce champ ne veut pas dire `LFI est present`
- il veut dire `la nuance seule ne permet pas de trancher proprement`

Usage :
- bon champ pour reperer les cas a auditer manuellement
- mauvais champ pour coder directement `alliance avec LFI`

## Conventions generales

### Codes de gauche utilises dans le projet

Une liste est consideree comme a gauche si sa nuance est dans :
- `LFI`
- `LUG`
- `LDVG`
- `LSOC`
- `LECO`
- `LVEC`
- `LCOM`
- `LEXG`

### Conventions de booleens

Selon les tables, les booleens sont stockes en :
- `0 / 1`
- ou `true / false`

### Conventions de tour

- `t1` = premier tour
- `t2` = second tour

### Conventions de performance

- `pct_inscrits_*` = pourcentage rapporte aux inscrits
- `pct_exprimes_*` = pourcentage rapporte aux suffrages exprimes

## Glossaire des champs les plus importants

### Identifiants et libelles

- `code_commune`
  code INSEE a 5 caracteres de la commune
- `libelle_commune`
  nom de la commune
- `code_departement`
  code departemental
- `code_region`
  code regional
- `panneau`
  numero officiel de panneau au 1er tour
- `panneau_t2`
  numero de panneau au 2d tour

### Libelles politiques

- `code_nuance`
  code nuance officiel au 1er tour
- `nuance`
  libelle nuance officiel au 1er tour
- `code_nuance_t2`
  code nuance officiel ou reconstruit au 2d tour
- `nuance_t2`
  libelle nuance du 2d tour
- `libelle_abrege`
  libelle abrege de liste au 1er tour
- `libelle_abrege_t2`
  libelle abrege de liste au 2d tour
- `libelle_liste`
  libelle long de liste au 1er tour
- `libelle_liste_t2`
  libelle long de liste au 2d tour

### Tetes de liste

- `head_last_name`
  nom de famille de la tete de liste
- `head_first_name`
  prenom de la tete de liste
- `head_last_name_t1`, `head_first_name_t1`
  meme information cote 1er tour dans la table de bridge
- `head_last_name_t2`, `head_first_name_t2`
  meme information cote 2d tour dans la table de bridge

### Resultats electoraux

- `voix_t1`
  nombre de voix de la liste au 1er tour
- `voix_t2`
  nombre de voix de la liste au 2d tour
- `pct_inscrits_t1`
  part des inscrits obtenue par la liste au 1er tour
- `pct_exprimes_t1`
  part des exprimes obtenue par la liste au 1er tour
- `pct_inscrits_t2`
  part des inscrits obtenue par la liste au 2d tour
- `pct_exprimes_t2`
  part des exprimes obtenue par la liste au 2d tour
- `gagnante_t2`
  `1` si la liste arrive premiere au 2d tour
- `elu_t1`
  `1` si la liste est elue des le 1er tour

### Siege et configuration municipale

- `sieges_cm_t1`, `sieges_cm_t2`
  sieges au conseil municipal
- `sieges_cc_t1`, `sieges_cc_t2`
  sieges au conseil communautaire
- `nb_sieges_conseil_municipal`
  nombre de sieges a pourvoir dans la commune
- `nb_sieges_conseil_communautaire`
  nombre de sieges communautaires a pourvoir
- `nb_bureaux_vote`
  nombre de bureaux de vote

### Variables de contexte communal

- `population_municipale_2022`
  population municipale Insee 2022
- `libelle_densite_2025`
  libelle de la grille de densite 2025 Insee
- `libelle_aav2020`
  libelle de l'aire d'attraction des villes 2020
- `categorie_aav2020`
  categorie de la commune dans l'aire d'attraction
- `revenu_fiscal_reference_moyen_par_foyer`
  `revenu_fiscal_reference_foyers / nb_foyers_fiscaux`
- `part_foyers_fiscaux_imposes`
  `nb_foyers_fiscaux_imposes / nb_foyers_fiscaux`

### Flags politiques

- `is_left`
  `1` si la nuance du 1er tour est dans l'ensemble gauche du projet
- `is_left_t2`
  meme chose au 2d tour
- `is_lfi_nuance`
  `1` si `code_nuance = 'LFI'`
- `is_lfi_nuance_t2`
  `1` si `code_nuance_t2 = 'LFI'`
- `is_union_left_nuance`
  `1` si `code_nuance = 'LUG'`
- `manual_lfi_coalition_coding_needed`
  `1` si `code_nuance = 'LUG'`, car il faut auditer manuellement la presence ou non de LFI

### Variables de passage t1 -> t2

- `status_t2`
  statut heuristique de la liste t1 dans l'entre-deux-tours
  valeurs principales :
  - `maintenue`
  - `fusion`
  - `rattachement_probable`
  - `retiree_ou_non_identifiee`
  - `pas_de_second_tour`
- `overlap_candidates`
  nombre de candidats communs entre une liste t1 et sa meilleure cible t2
- `n_significant_sources_in_target`
  nombre de listes t1 qui contribuent de facon significative a la liste t2 cible
- `source_codes_t1`
  liste pipee des nuances t1 rattachees a une liste t2
  exemple : `LFI|LSOC`
- `left_source_codes_t1`
  meme chose, en ne gardant que les sources de gauche

### Variables `LFI`

- `has_lfi_source`
  `1` si parmi les sources t1 d'une liste t2 on trouve une composante `LFI`
- `has_non_lfi_left_source`
  `1` si parmi les sources t1 on trouve au moins une autre composante de gauche que `LFI`
- `n_distinct_sources`
  nombre de nuances t1 distinctes rattachees a la liste t2
- `n_distinct_left_sources`
  nombre de nuances de gauche distinctes rattachees a la liste t2

### Variables d'alliance

- `explicit_left_fusion`
  `true` si une liste t2 agrège explicitement une source `LFI` et une source de gauche non `LFI`
- `left_multi_source_without_lfi`
  `true` si une liste t2 agrège plusieurs sources de gauche, sans `LFI`
- `broad_lfi_group`
  groupe large de comparaison :
  - `avec_lfi` si `has_lfi_source = 1` ou si la liste t2 est directement nuancee `LFI`
  - `sans_lfi` sinon
- `alliance_group`
  groupe analytique plus strict :
  - `alliance_avec_lfi`
  - `alliance_sans_lfi`
  - `pas_alliance_explicite`

### Variables de comparaison t1 / t2

- `t1_total_left_pct_exprimes`
  somme des scores de toutes les listes de gauche au 1er tour dans la commune
- `t1_best_left_pct_exprimes`
  meilleur score individuel d'une liste de gauche au 1er tour
- `delta_vs_t1_total_left`
  `pct_exprimes_t2 - t1_total_left_pct_exprimes`

### Variables de configuration gauche au 2d tour

- `n_left_lists_t2_in_commune`
  nombre de listes de gauche presentes au 2d tour dans la commune
- `commune_level_left_unique_t2`
  `1` si une seule liste de gauche est presente au t2
- `t2_lfi_count`
  nombre de listes `LFI` au t2
- `t2_non_lfi_left_count`
  nombre de listes de gauche non `LFI` au t2
- `t2_has_lfi_and_other_left`
  `1` s'il existe a la fois une liste `LFI` et une autre liste de gauche au t2

## Tables exposees dans Metabase

### `mart_communes`

Grain :
- une ligne par commune municipale de reference

Usage :
- contexte communal uniquement

Champs propres a cette table :
- `type_commune`
  ici la valeur est toujours `COM`
- `code_arrondissement`
  code d'arrondissement administratif
- `code_canton`
  code cantonal
- `code_commune_parent`
  code commune parent dans le COG quand il existe
- `code_collectivite`
  code de collectivite a statut particulier
- `tncc`, `ncc`, `nccenr`
  libelles normalises du COG
- `code_densite_aav_2025`, `libelle_densite_aav_2025`
  densite selon le zonage AAV
- `code_densite_7_2025`, `libelle_densite_7_2025`
  version en 7 classes de la densite
- `nb_foyers_fiscaux`, `revenu_fiscal_reference_foyers`, `impot_net_total`, `nb_foyers_fiscaux_imposes`, `revenu_fiscal_reference_foyers_imposes`, `traitements_salaires_nb_foyers`, `traitements_salaires_montant`, `retraites_pensions_nb_foyers`, `retraites_pensions_montant`
  variables brutes issues d'IRCOM 2023

### `mart_2026_listes_t1`

Grain :
- une ligne par liste au 1er tour

Usage :
- identifier les listes, nuances et scores du t1

Champs importants :
- `candidate_count`
  nombre de candidats portes par la liste
- `rang_arrivee_t1`
  rang d'arrivee de la liste dans la commune
- `inscrits_t1`, `exprimes_t1`
  totaux communaux du 1er tour

### `mart_2026_listes_t2`

Grain :
- une ligne par liste au 2d tour

Usage :
- table generale du 2d tour enrichie par les sources t1 et le contexte communal

Specificites :
- `scope`
  ici filtre utile pour distinguer `municipales` et eventuels autres perimetres
- `source_url`
  URL de la page officielle ayant servi a l'extraction du t2
- `inscrits_t2`, `votants_t2`, `exprimes_t2`
  totaux communaux du second tour

### `mart_2026_bridge_t1_t2`

Grain :
- une ligne par liste t1, avec rattachement heuristique au t2

Usage :
- auditer les maintiens, retraits et fusions

Champs importants :
- `status_t2`
  statut principal de la liste t1 entre les deux tours
- `panneau_t2`
  cible t2 rattachee a la liste t1
- `heuristic_note`
  rappel que le bridge est heuristique et fonde sur le recouvrement de candidats

### `mart_2026_second_tour_communes`

Grain :
- une ligne par commune avec 2d tour

Usage :
- participation, blancs/nuls, sortant, taille du conseil, contexte communal

Champs importants :
- `source_relative_url`, `source_url`
  page officielle du 2d tour
- `maire_sortant_nom`, `maire_sortant_prenom`, `maire_sortant_sexe`, `maire_sortant_csp`
  informations sur le maire sortant

### `mart_left_lfi_listes_t2`

Grain :
- une ligne par liste de gauche au 2d tour

Usage :
- travail par liste quand on ne veut pas encore agreger au niveau commune

Champs distinctifs :
- `broad_lfi_group`
- `alliance_group`

### `mart_left_lfi_communes_t2`

Grain :
- une ligne par commune, en gardant la meilleure liste de gauche au t2

Usage :
- table principale pour comparer la performance electorale de la gauche avec ou sans LFI

Important :
- cette table ne garde pas toutes les listes de gauche de la commune
- elle garde la meilleure liste de gauche du t2

### `mart_left_lfi_explorer_communes`

Grain :
- une ligne par commune

Usage :
- table la plus pratique pour filtrer sans SQL dans Metabase

Champs propres a l'exploration :
- `t1_left_count`
  nombre de listes de gauche au t1
- `t1_lfi_count`
  nombre de listes `LFI` au t1
- `t1_non_lfi_left_count`
  nombre d'autres listes de gauche au t1
- `t1_has_left`
  `1` si au moins une liste de gauche au t1
- `t1_has_lfi_and_other_left`
  `1` si au moins une liste `LFI` et une autre liste de gauche au t1
- `t1_left_codes`
  codes nuances de gauche presents au t1
- `t1_left_labels`
  couples `code::libelle` des listes de gauche au t1
- `t2_left_count`
  nombre de listes de gauche au t2
- `t2_has_left`
  `1` si au moins une liste de gauche au t2
- `t2_single_left_list`
  `1` s'il ne reste qu'une seule liste de gauche au t2
- `t2_multiple_left_lists`
  `1` s'il reste au moins deux listes de gauche au t2
- `t2_left_codes`, `t2_left_labels`
  equivalents t2
- `best_left_t2_label`, `best_left_t2_nuance`, `best_left_t2_pct_exprimes`, `best_left_t2_gagnante`
  caracterisent la meilleure liste de gauche au t2
- `surviving_left_*`
  ne sont renseignes que quand il n'y a qu'une seule liste de gauche au t2
- `surviving_left_explicit_fusion_with_lfi`
  `1` si la liste unique de gauche au t2 correspond a une fusion explicite incluant `LFI`
- `surviving_left_explicit_fusion_without_lfi`
  `1` si la liste unique de gauche au t2 correspond a une fusion explicite de gauche sans `LFI`

## Comment documenter ca dans l'UI Metabase

Dans Metabase :

1. `Admin settings`
2. `Table metadata` ou `Data model`
3. choisir la base SQLite
4. ouvrir une table
5. renseigner :
   - `display name`
   - `description`
6. puis, champ par champ :
   - un nom lisible
   - une description courte

Priorite pratique :
- d'abord `mart_left_lfi_explorer_communes`
- puis `mart_left_lfi_communes_t2`
- puis `mart_2026_bridge_t1_t2`

## Limite actuelle

Cette documentation est presente dans le repo.
Je ne l'ai pas encore poussee automatiquement dans le catalogue Metabase, car cela demande un acces admin API ou un script de provisioning branche sur ton compte Metabase.

Si tu veux, l'etape suivante est de preparer un script d'injection de metadata Metabase a partir de ce dictionnaire.

