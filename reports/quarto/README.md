# Quarto

## Role

Quarto est la derniere etape de la chaine :
- on ne s'en sert pas pour reconstruire la donnee ;
- on s'en sert pour ecrire une analyse propre et reproductible.

## Pre-requis

Il faut :
- Quarto installe localement ;
- un environnement Python avec `duckdb` disponible ;
- la base `warehouse/municipales.duckdb` deja construite.

## Rendu

Depuis la racine du repo :

```bash
quarto render reports/quarto
```

Si Quarto n'est pas installe, le rendu ne partira pas. Le repo ne l'installe pas automatiquement.

Le fichier `index.qmd` est un starter report.
Il montre comment :
- se connecter a DuckDB ;
- lister les marts ;
- renvoyer vers un vrai premier rapport.

Le premier rapport analytique est :

- `left_lfi_second_round.qmd`

Il consomme directement `marts.mart_left_lfi_communes_t2`.
