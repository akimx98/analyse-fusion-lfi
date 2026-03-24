# Municipales 2026

Ce depot sert de socle analytique pour les elections municipales francaises de 2026, avec un focus sur les listes, les transitions entre tours, les maires sortants et les croisements communaux.

Le repo est maintenant organise comme un petit entrepot analytique local :

`raw -> prepared -> staging -> intermediate -> marts -> Metabase / Quarto`

## Structure

- `data/raw/`
  sources brutes telechargees telles quelles, locales et non versionnees
- `data/prepared/`
  sources homogenisees en CSV stables, regenerees localement
- `data/derived/`
  sorties de compatibilite et tables historiques regenerees localement
- `data/marts/`
  exports CSV des tables finales du warehouse, utiles pour l'exploration locale
- `warehouse/`
  base DuckDB locale et modeles SQL
- `scripts/`
  collecte, preparation et construction du warehouse
- `bi/metabase/`
  point d'entree pour l'exploration visuelle
- `reports/quarto/`
  point d'entree pour les rapports reproductibles

## Mise en route

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
bash scripts/fetch_data.sh
.venv/bin/python scripts/fetch_second_round_site_results.py
.venv/bin/python scripts/build_duckdb_warehouse.py
```

Le jeu OFGL n'est plus telecharge par defaut, car l'export brut est tres volumineux. Pour le recuperer quand c'est utile :

```bash
bash scripts/fetch_data.sh --include-heavy
```

## Base analytique

La base principale est :

- `warehouse/municipales.duckdb`

Les marts les plus utiles pour les premieres questions sont :

- `mart_communes`
- `mart_2026_listes_t1`
- `mart_2026_listes_t2`
- `mart_2026_bridge_t1_t2`
- `mart_left_lfi_listes_t2`
- `mart_left_lfi_communes_t2`
- `mart_left_lfi_explorer_communes`

Les exports correspondants sont aussi disponibles dans `data/marts/`.

## Deuxieme tour 2026

Au 23 mars 2026, le jeu national officiel des resultats du second tour n'apparait pas encore sur `data.gouv.fr`.

Le depot s'appuie donc sur :
- les candidatures officielles t1 et t2 ;
- les resultats officiels t1 ;
- une extraction structuree du site officiel `resultats-elections.interieur.gouv.fr` pour le t2 ;
- une table heuristique de rattachement `t1 -> t2`.

Les secteurs PLM restent conserves en `raw`, mais les marts analytiques prioritaires ciblent les communes municipales standard.

## Politique de versioning

Le depot Git ne doit pas embarquer tout l'entrepot local.

On versionne :
- le code : `scripts/`, `warehouse/sql/`, `requirements.txt`
- la documentation : `docs/`, `bi/metabase/`, `reports/quarto/`
- les definitions analytiques : requetes Metabase, rapports Quarto, dictionnaire de donnees

On ne versionne pas :
- `data/raw/`
- `data/prepared/`
- `data/derived/`
- `data/marts/`
- `warehouse/*.duckdb`
- `warehouse/*.sqlite`
- `reports/quarto/_site/`

Raison : ces fichiers sont volumineux, duplicatifs et regenerables a partir des scripts du depot. Les garder dans Git alourdit fortement l'historique et bloque rapidement les pushes GitHub.

Si tu veux partager un etat fige des sorties, fais-le plutot via :
- une release GitHub avec un zip d'artefacts
- un stockage objet ou dossier partage
- ou un petit sous-ensemble publie et clairement justifie

## Si un push GitHub est refuse pour fichiers trop gros

Ajouter ces chemins au `.gitignore` ne suffit pas si les gros fichiers sont deja dans l'historique local.

Dans ce cas, il faut reecrire l'historique local non publie avant de pousser. Si rien n'a encore ete accepte par GitHub, l'approche la plus simple est :

1. creer une nouvelle branche orpheline
2. ne re-ajouter que le code, la documentation et la configuration
3. refaire un commit initial propre
4. pousser cette branche nettoyee

Je peux le faire proprement dans le repo si tu veux, mais c'est une operation de reecriture d'historique, donc je la fais seulement explicitement.

## Explorer sans recoder

Pour jouer avec les cas gauche/LFI :

```bash
python3 scripts/explore_left_lfi.py summary
python3 scripts/explore_left_lfi.py show left_plus_lfi_t1 --limit 20
python3 scripts/explore_left_lfi.py show left_plus_lfi_t1 single_left_t2 --limit 20
```

L'explorateur lit d'abord `data/marts/mart_left_lfi_explorer_communes.csv`, avec repli sur l'ancien export `data/derived/`.

## Documentation

- architecture : [`warehouse.md`](/Users/akim/Documents/Donnees_municipales/docs/architecture/warehouse.md)
- workflow : [`workflow.md`](/Users/akim/Documents/Donnees_municipales/docs/architecture/workflow.md)
- sources : [`sources.md`](/Users/akim/Documents/Donnees_municipales/docs/sources.md)
- premiere question : [`first_question.md`](/Users/akim/Documents/Donnees_municipales/docs/first_question.md)
- explorateur CLI : [`explorer_left_lfi.md`](/Users/akim/Documents/Donnees_municipales/docs/explorer_left_lfi.md)
- Metabase : [`README.md`](/Users/akim/Documents/Donnees_municipales/bi/metabase/README.md)
- Quarto : [`README.md`](/Users/akim/Documents/Donnees_municipales/reports/quarto/README.md)

## Couche Metabase

Une fois Metabase lance et la base `Marts` branchee sur `warehouse/metabase_marts.sqlite`, le contenu de depart se provisionne automatiquement avec :

```bash
.venv/bin/python scripts/provision_metabase.py
```

Cela cree :
- une collection `Municipales 2026` ;
- un dashboard de depart sur la question gauche / LFI au second tour ;
- des questions d'exploration directement basees sur les marts, pour filtrer sans SQL.
