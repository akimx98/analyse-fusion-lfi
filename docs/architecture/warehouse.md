# Architecture DuckDB

## Objectif

Le depot est maintenant structure comme un petit entrepot analytique local, pense pour repondre a des questions electorales sans reprogrammer la meme logique a chaque fois.

Le flux est :

`raw -> prepared -> staging -> intermediate -> marts -> Metabase / Quarto`

## Pourquoi ces couches

### `data/raw/`

Les sources brutes, conservees telles qu'elles viennent du ministere, de l'Insee ou du site officiel.

Regle :
- on ne modifie pas ces fichiers ;
- si une source change, on la retélécharge ;
- c'est le niveau de reference.

### `data/prepared/`

Des fichiers UTF-8 homogènes, au bon grain source.

Cette couche sert surtout a :
- convertir les `xlsx`, `zip`, `txt` heterogenes en CSV stables ;
- unifier les noms de colonnes ;
- denormaliser les formats ministeriels tres larges quand c'est necessaire ;
- produire des tables directement chargeables dans DuckDB.

Exemples :
- `municipales_2026_resultats_t1_listes.csv`
  une ligne par `commune x liste`
- `municipales_2026_resultats_t2_listes_site.csv`
  une ligne par `commune x liste` pour le 2d tour du site officiel
- `communes_revenus_2023.csv`
  une ligne par commune, filtree sur la tranche `Total`

### `staging`

Premiere couche dans DuckDB.

Elle fait deux choses :
- typer proprement les colonnes ;
- stabiliser les noms et les cles.

Exemple :
- `staging.stg_2026_resultats_t1_listes`
- `staging.stg_2026_listes_t2`
- `staging.stg_communes_revenus_2023`

### `intermediate`

La logique metier reusable.

C'est la couche la plus importante pour eviter les scripts ad hoc.

Elle contient :
- les jointures entre listes et resultats ;
- les totaux de gauche au 1er tour ;
- la table de passage `t1 -> t2` ;
- l'enrichissement communal ;
- les variables analytiques `avec_lfi / sans_lfi`, `fusion`, `maintien`, etc.

Exemples :
- `intermediate.int_communes`
- `intermediate.int_2026_bridge_t1_t2_sources`
- `intermediate.int_2026_listes_t2`
- `intermediate.int_2026_left_communes_t2`

### `marts`

Les tables finales prêtes a explorer dans Metabase, DuckDB ou Quarto.

Les marts actuels sont :
- `mart_communes`
  une ligne par commune
- `mart_2026_listes_t1`
  une ligne par liste au 1er tour
- `mart_2026_listes_t2`
  une ligne par liste au 2d tour, avec enrichissements t1/t2/commune
- `mart_2026_bridge_t1_t2`
  une ligne par liste t1 avec rattachement heuristique au t2
- `mart_2026_second_tour_communes`
  une ligne par commune ayant un 2d tour
- `mart_left_lfi_listes_t2`
  une ligne par liste de gauche au 2d tour
- `mart_left_lfi_communes_t2`
  une ligne par commune, en gardant la meilleure liste de gauche au 2d tour
- `mart_left_lfi_explorer_communes`
  une ligne par commune avec les indicateurs les plus utiles pour filtrer

## Les grains importants

Le point central est de fixer le grain de chaque table.

Pour ce projet, les grains utiles sont :
- `commune`
- `commune x liste x tour`
- `commune x liste_t1 -> liste_t2`
- `commune avec second tour`
- `commune avec meilleure liste de gauche au t2`

Tant que le grain est clair, les requetes et les analyses restent lisibles.

## Ce que la pipeline calcule deja

Pour la premiere famille de questions sur la gauche et LFI, la pipeline calcule deja :
- presence d'au moins une liste de gauche au t1 ;
- presence simultanee de `LFI` et d'une autre liste de gauche au t1 ;
- maintien ou fusion heuristique entre tours ;
- presence d'une seule liste de gauche au t2 ou de plusieurs ;
- codage `alliance_avec_lfi`, `alliance_sans_lfi`, `pas_alliance_explicite` ;
- score t2, victoire t2, delta par rapport au total gauche t1 ;
- variables communales de contexte.

## Sources actuellement integrees

Couche `prepared` et warehouse actifs :
- municipales 2026 : candidatures t1/t2, resultats t1, resultats t2 site officiel, maires sortants, conseillers sortants, sieges a pourvoir, elus t1 ;
- communes : COG 2026, AAV 2020, densite 2025, revenus 2023 ;
- socle 2020 : candidatures et resultats standardises en CSV.

Les fichiers PLM restent conserves en `raw`, mais les marts actuels ciblent les communes municipales standard, ce qui correspond a la question analytique prioritaire.

## Script principal

Le point d'entree principal est :

```bash
python3 scripts/build_duckdb_warehouse.py
```

Ce script :
- reconstruit `data/prepared/`
- charge les tables dans DuckDB
- execute les modeles SQL
- exporte les marts vers `data/marts/`
- regenere aussi les CSV de compatibilite dans `data/derived/`

## Fichier de base

La base DuckDB finale est :

- `warehouse/municipales.duckdb`

## Principe de travail recommande

Pour une nouvelle question :

1. verifier si la logique existe deja dans `intermediate` ou `marts`
2. si non, ajouter une table `intermediate` plutot qu'un script ponctuel
3. n'exposer dans `marts` que les tables finales stables
4. ecrire ensuite le rapport dans Quarto

La bonne discipline est :
- Python pour collecter, parser et preparer ;
- SQL pour la logique tabulaire ;
- Metabase pour l'exploration ;
- Quarto pour la restitution.

