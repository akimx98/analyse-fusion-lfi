# Metabase

## Role

Metabase sert a explorer les marts sans taper du SQL a chaque fois :
- filtrer les communes ;
- comparer des sous-populations ;
- faire des tableaux et quelques dashboards ;
- valider rapidement des hypotheses avant de passer a Quarto.

Philosophie du flow :
- DuckDB construit la donnee ;
- les `marts` sont les tables analytiques finales ;
- Metabase sert de couche d'exploration et de lecture metier ;
- Quarto sert ensuite a ecrire l'analyse finale.

## Acces

### 1. Construire la base DuckDB

Depuis la racine du repo :

```bash
.venv/bin/python scripts/build_duckdb_warehouse.py
```

### 2. Lancer Metabase

Depuis [`bi/metabase`](/Users/akim/Documents/Donnees_municipales/bi/metabase) :

```bash
docker compose up -d
```

Si Docker repond que le daemon n'est pas joignable, lance d'abord Docker Desktop puis relance la commande.

Puis ouvre :

- `http://localhost:3000`

### 3. Brancher la base SQLite miroir

Le chemin le plus simple pour ce repo est le miroir SQLite des marts, genere automatiquement par :

```bash
.venv/bin/python scripts/build_duckdb_warehouse.py
```

Fichier genere :

- [`metabase_marts.sqlite`](/Users/akim/Documents/Donnees_municipales/warehouse/metabase_marts.sqlite)

### 4. Ajouter la base dans Metabase

Dans Metabase :

1. `Admin settings`
2. `Databases`
3. `Add a database`
4. choisir SQLite
5. chemin du fichier : `/warehouse/metabase_marts.sqlite`

### 5. Option DuckDB plus tard

Le repo garde DuckDB comme source de verite analytique :

- [`municipales.duckdb`](/Users/akim/Documents/Donnees_municipales/warehouse/municipales.duckdb)

Si tu veux ensuite brancher Metabase directement sur DuckDB, il faudra ajouter un driver tiers compatible avec ta version de Metabase. Pour demarrer vite et sans friction, le miroir SQLite est le chemin le plus robuste.

### 6. Provisionner la collection, les questions et le dashboard

Une fois l'API key configuree dans `.env.local`, le repo peut pousser automatiquement :
- la documentation des tables ;
- la documentation des champs ;
- les questions sauvegardees ;
- le dashboard de depart.

Commande :

```bash
.venv/bin/python scripts/provision_metabase.py
```

Modes utiles :

```bash
.venv/bin/python scripts/provision_metabase.py metadata
.venv/bin/python scripts/provision_metabase.py content
```

Le script :
- resynchronise le schema de la base `Marts` ;
- documente les 8 marts dans Metabase ;
- remplace les questions et le dashboard auto-geres dans la collection `Municipales 2026`.

## Ou aller pour jouer avec toutes les donnees

Une fois la base connectee :

1. `Browse data`
2. choisir la base `Marts`
3. ouvrir les tables documentees

Ou, pour un point d'entree plus guide :

1. `Collections`
2. `Municipales 2026`
3. ouvrir soit le dashboard, soit une des questions `Explorer - ...`

Les tables principales a explorer sont :
- `mart_communes`
- `mart_2026_listes_t1`
- `mart_2026_listes_t2`
- `mart_2026_bridge_t1_t2`
- `mart_2026_second_tour_communes`
- `mart_left_lfi_listes_t2`
- `mart_left_lfi_communes_t2`
- `mart_left_lfi_explorer_communes`

Si tu veux jouer sans SQL :
- ouvre une table ;
- clique sur les filtres ;
- ou pars d'une question `Explorer - ...` deja creee dans la collection ;
- puis sauvegarde tes variantes si tu veux construire tes propres vues.

## Documentation des attributs

Le dictionnaire des champs visibles dans Metabase est ici :

- [`data_dictionary_marts.md`](/Users/akim/Documents/Donnees_municipales/bi/metabase/data_dictionary_marts.md)

Il explique :
- le sens des champs ;
- leur methode de calcul ;
- les limites d'interpretation ;
- le cas particulier de `manual_lfi_coalition_coding_needed`.

## Acces API

Pour me laisser piloter Metabase automatiquement, la doc est ici :

- [`api_access.md`](/Users/akim/Documents/Donnees_municipales/bi/metabase/api_access.md)

Le helper local est ici :

- [`metabase_api.py`](/Users/akim/Documents/Donnees_municipales/scripts/metabase_api.py)

## Premier contenu fourni

Le dashboard de depart est documente ici :

- [`dashboard_left_lfi.md`](/Users/akim/Documents/Donnees_municipales/bi/metabase/dashboard_left_lfi.md)

Et les cartes sont deja predecoupees ici :

- [`dashboard_left_lfi_cards.csv`](/Users/akim/Documents/Donnees_municipales/bi/metabase/dashboard_left_lfi_cards.csv)
- [`questions`](/Users/akim/Documents/Donnees_municipales/bi/metabase/questions)

Concretement :

1. le script cree ou met a jour la collection `Municipales 2026`
2. il pousse les questions de synthese et les questions d'exploration
3. il assemble le dashboard `Municipales 2026 - Gauche / LFI au 2d tour`
4. les tables sous-jacentes restent ensuite accessibles dans `Browse data`

## Limite pratique

Metabase est excellent pour explorer et filtrer.
Il est moins adapte pour :
- documenter une methode ;
- versionner une analyse ;
- exposer proprement les hypotheses et limites.

Pour ca, Quarto doit rester l'etape finale.
