# Dashboard Metabase de depart

## Nom conseille

`Municipales 2026 - Gauche / LFI au 2d tour`

## Objectif

Avoir un premier dashboard pour :
- voir le perimetre analytique ;
- comparer `avec_lfi` vs `sans_lfi` ;
- isoler les alliances explicites ;
- descendre jusqu'aux communes pour auditer les cas.

## Cartes creees par le script

### 1. Communes avec second tour

- fichier SQL : `questions/01_kpi_second_round_communes.sql`
- visualisation : `Number`

### 2. Communes avec au moins une liste de gauche au t2

- fichier SQL : `questions/02_kpi_left_t2_communes.sql`
- visualisation : `Number`

### 3. Gauche au t2 : avec LFI vs sans LFI, en volume

- fichier SQL : `questions/03_broad_lfi_counts.sql`
- visualisation : `Bar chart`
- axe X : `broad_lfi_group`
- axe Y : `n_communes`

### 4. Gauche au t2 : avec LFI vs sans LFI, en score moyen

- fichier SQL : `questions/04_broad_lfi_score.sql`
- visualisation : `Bar chart`
- axe X : `broad_lfi_group`
- axe Y : `moyenne_pct_exprimes_t2`

### 5. Gauche au t2 : avec LFI vs sans LFI, en taux de victoire

- fichier SQL : `questions/05_broad_lfi_win_rate.sql`
- visualisation : `Bar chart`
- axe X : `broad_lfi_group`
- axe Y : `taux_victoire_pct`

### 6. Alliances explicites seulement

- fichier SQL : `questions/06_explicit_alliances_summary.sql`
- visualisation : `Table`

### 7. Repartition par departement

- fichier SQL : `questions/07_department_breakdown.sql`
- visualisation : `Table`

Bon usage :
- trier sur `n_communes`
- filtrer ensuite sur `broad_lfi_group`

### 8. Table d'exploration communale

- question Metabase : `Explorer - Communes gauche / LFI`
- type : `source-table`
- visualisation : `Table`

C'est la carte la plus importante pour jouer avec les donnees. Comme elle repose directement sur la table source, tu peux ensuite ouvrir la question et utiliser les filtres no-code de Metabase.

## Ordre conseille sur le dashboard

Ligne 1 :
- KPI second tour
- KPI gauche t2

Ligne 2 :
- trois comparaisons `avec_lfi / sans_lfi`

Ligne 3 :
- alliances explicites
- repartition departementale

Ligne 4 :
- table commune explorer en pleine largeur

## Questions d'exploration en plus

Le provisioning cree aussi plusieurs questions basees directement sur les tables :
- `Explorer - Communes`
- `Explorer - Communes second tour 2026`
- `Explorer - Listes 2026 T1`
- `Explorer - Listes 2026 T2`
- `Explorer - Bridge T1 -> T2`
- `Explorer - Communes gauche / LFI`

Le but est simple : ouvrir une question, cliquer sur `Summarize` ou `Filter`, et travailler sans repartir d'un SQL.

## Comment jouer avec toutes les donnees

Dans Metabase :

1. `Browse data`
2. choisir la base `Marts`
3. ouvrir les tables documentees ou la collection `Municipales 2026`

Les tables a connaitre :
- `mart_communes`
  contexte communal
- `mart_2026_listes_t1`
  listes et resultats t1
- `mart_2026_listes_t2`
  listes et resultats t2 enrichis
- `mart_2026_bridge_t1_t2`
  heuristique de maintien / fusion / retrait
- `mart_left_lfi_listes_t2`
  listes de gauche t2
- `mart_left_lfi_communes_t2`
  meilleure liste de gauche par commune
- `mart_left_lfi_explorer_communes`
  table pratique pour filtrer sans SQL

La bonne logique est :
- partir de `mart_left_lfi_explorer_communes` pour explorer ;
- descendre dans `mart_left_lfi_communes_t2` si tu veux mesurer ;
- descendre dans `mart_2026_bridge_t1_t2` si tu veux auditer la logique de fusion.
