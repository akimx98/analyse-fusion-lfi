# Sources

## Jeux electoraux 2026

- `data/raw/elections_2026/municipales_2026_candidatures_t1.csv`
  Source: Ministere de l'Interieur, `Elections municipales 2026 - Listes candidates au premier tour`
- `data/raw/elections_2026/municipales_2026_candidatures_t2.csv`
  Source: Ministere de l'Interieur, `Elections municipales 2026 - Listes candidates au second tour`
- `data/raw/elections_2026/municipales_2026_resultats_communes_t1.csv`
  Source: Ministere de l'Interieur, `Elections municipales 2026 - Resultats du premier tour`
- `data/raw/elections_2026/municipales_2026_resultats_bv_t1.csv`
  Source: Ministere de l'Interieur, `Elections municipales 2026 - Resultats du premier tour`
- `data/raw/elections_2026/municipales_2026_candidats_elus_t1.csv`
  Source: Ministere de l'Interieur, `Elections municipales 2026 - Resultats du premier tour`
- `data/raw/elections_2026/plm_2026_candidatures_t1.csv`
  Source: Ministere de l'Interieur, `Elections municipales 2026 - Listes candidates au premier tour`
- `data/raw/elections_2026/plm_2026_candidatures_t2.csv`
  Source: Ministere de l'Interieur, `Elections municipales 2026 - Listes candidates au second tour`
- `data/raw/elections_2026/plm_2026_resultats_secteurs_t1.csv`
  Source: Ministere de l'Interieur, `Elections municipales 2026 - Resultats du premier tour`
- `data/raw/elections_2026/plm_2026_resultats_bv_secteurs_t1.csv`
  Source: Ministere de l'Interieur, `Elections municipales 2026 - Resultats du premier tour`
- `data/raw/elections_2026/plm_2026_candidats_elus_t1.csv`
  Source: Ministere de l'Interieur, `Elections municipales 2026 - Resultats du premier tour`
- `data/raw/elections_2026/municipales_2026_maires_sortants.csv`
  Source: Ministere de l'Interieur, `Elections municipales 2026 - Maires et conseillers municipaux sortants`
- `data/raw/elections_2026/municipales_2026_conseillers_sortants.csv`
  Source: Ministere de l'Interieur, `Elections municipales 2026 - Maires et conseillers municipaux sortants`
- `data/raw/elections_2026/municipales_2026_sieges_a_pourvoir.xlsx`
  Source: Ministere de l'Interieur, `Elections municipales 2026 - Nombre de sieges a pourvoir aux conseils municipaux et conseils communautaires`
- `data/raw/elections_2026/site_referentiel_champ_recherche.js`
  Source: site officiel des resultats, `https://www.resultats-elections.interieur.gouv.fr/municipales2026/index.html`
- `data/raw/elections_2026/site_pages_t2/*.html`
  Source: site officiel des resultats, pages communales du 2d tour
- `data/derived/site_resultats_t2_par_liste.csv`
  Source: extraction locale des pages communales du 2d tour du site officiel
- `data/derived/site_mentions_t2_par_commune.csv`
  Source: extraction locale des mentions communales du 2d tour du site officiel
- `data/derived/site_resultats_t2_codes_non_resolus.csv`
  Source: codes PLM encore non mappes depuis le referentiel du site officiel

## Jeux communaux de croisement

- `data/raw/communes/cog_2026_communes.csv`
  Source: Insee, `Code officiel geographique au 1er janvier 2026`
- `data/raw/communes/aav_2020_au_01012026.zip`
  Source: Insee, `Base des aires d'attraction des villes 2020`
- `data/raw/communes/grille_densite_2025.xlsx`
  Source: Insee, `La grille de densite 2025`
- `data/raw/communes/ircom_2024_revenus_2023.zip`
  Source: Ministeres economiques et financiers, `L'impot sur le revenu par collectivite territoriale (IRCOM)`
- `data/raw/communes/ofgl_base_communes.csv`
  Source: OFGL, `Comptes des communes 2017-2024`
  Statut: optionnel, non telecharge par defaut et absent du depot courant car l'export brut est tres volumineux.

## Couches construites localement

Les fichiers suivants ne sont pas des sources externes. Ils sont produits localement par la pipeline :

- `data/prepared/**/*.csv`
  Normalisation des sources heterogenes en CSV stables et chargeables
- `warehouse/municipales.duckdb`
  Base DuckDB locale avec schemas `prepared`, `staging`, `intermediate`, `marts`
- `data/marts/*.csv`
  Exports des tables finales du warehouse

## Socle 2020

- `data/raw/elections_2020/municipales_2020_candidatures_1000plus_t1.txt`
  Source: Ministere de l'Interieur, `Elections municipales 2020 - Candidatures au 1er tour`
- `data/raw/elections_2020/municipales_2020_candidatures_1000plus_t2.txt`
  Source: Ministere de l'Interieur, `Elections municipales 2020 - Candidatures au second tour`
- `data/raw/elections_2020/municipales_2020_resultats_1000plus_t1.txt`
  Source: Ministere de l'Interieur, `Elections municipales 2020 - resultats 1er tour`
- `data/raw/elections_2020/municipales_2020_resultats_1000plus_t2.txt`
  Source: Ministere de l'Interieur, `Municipales 2020 - Resultats 2nd tour`

## Limite critique a date

Au 23 mars 2026, le jeu national officiel des resultats du second tour des municipales 2026 n'apparait pas encore sur `data.gouv.fr`. Le depot conserve donc:

- les resultats officiels du premier tour 2026;
- les candidatures officielles du premier et du second tour 2026;
- une extraction structuree des resultats du second tour depuis le site officiel `resultats-elections.interieur.gouv.fr`;
- une table derivee de fusions et retraits basee sur les candidatures;
- un placeholder analytique pour brancher les resultats du second tour des leur publication.
