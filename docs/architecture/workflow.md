# Workflow Analytique

## Installation locale

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

## Construction complete

Si les sources brutes sont deja la :

```bash
.venv/bin/python scripts/build_duckdb_warehouse.py
```

Si tu repars de zero :

```bash
bash scripts/fetch_data.sh
.venv/bin/python scripts/fetch_second_round_site_results.py
.venv/bin/python scripts/build_duckdb_warehouse.py
```

## Ce que tu peux utiliser ensuite

### DuckDB

Pour inspecter les tables vite :

```bash
./.venv/bin/python - <<'PY'
import duckdb
con = duckdb.connect("warehouse/municipales.duckdb", read_only=True)
print(con.execute("show tables from marts").fetchall())
PY
```

### CSV exportes

Les marts sont aussi exportes dans `data/marts/`.

C'est utile pour :
- inspection rapide dans VS Code ;
- partage ponctuel ;
- import dans d'autres outils.

### Explorateur simple

L'explorateur CLI continue de fonctionner, mais il s'appuie desormais sur le mart exporte :

```bash
python3 scripts/explore_left_lfi.py summary
python3 scripts/explore_left_lfi.py show left_plus_lfi_t1 single_left_t2 --limit 20
```

## Comment ajouter une nouvelle analyse

### Cas 1 : simple filtre / comparaison

Travaille directement sur `marts`.

Exemples :
- `mart_left_lfi_communes_t2`
- `mart_left_lfi_explorer_communes`

### Cas 2 : logique nouvelle reutilisable

Ajoute une table dans `warehouse/sql/intermediate/`.

Exemples :
- nouveau codage de coalition ;
- reconstruction plus fine des fusions ;
- score de gauche sortante ;
- historiques 2020 enrichis.

### Cas 3 : nouvelle restitution

N'ajoute pas de logique metier dans le rapport.

Le rapport Quarto doit :
- lire une table ou une requete stable ;
- produire tableaux et graphiques ;
- documenter la methode.

## Regles pratiques

- si une transformation sert a plusieurs analyses, elle doit vivre en `intermediate`
- si une table sert surtout a la lecture ou au dashboard, elle doit vivre en `marts`
- si tu commences a recopier une meme jointure dans plusieurs notebooks, il manque une table intermediaire
- la question analytique ne doit pas te forcer a reparcourir les `raw`

