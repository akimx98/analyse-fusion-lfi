# Explorateur simple gauche/LFI

## Construction

```bash
python3 scripts/build_left_lfi_explorer.py
```

Cela produit:

- `data/derived/explorer_left_lfi_communes.csv`

## Commandes utiles

Résumé des effectifs par preset:

```bash
python3 scripts/explore_left_lfi.py summary
```

Communes avec au moins une liste de gauche au 1er tour:

```bash
python3 scripts/explore_left_lfi.py show left_t1 --limit 20
```

Communes avec au 1er tour au moins une liste LFI et au moins une autre liste de gauche:

```bash
python3 scripts/explore_left_lfi.py show left_plus_lfi_t1 --limit 20
```

Parmi elles, cas où il ne reste qu'une seule liste de gauche au 2d tour:

```bash
python3 scripts/explore_left_lfi.py show left_plus_lfi_t1 single_left_t2 --limit 20
```

Parmi elles, cas de liste unique au 2d tour avec composante LFI:

```bash
python3 scripts/explore_left_lfi.py show left_plus_lfi_t1 single_left_t2_with_lfi_source --limit 20
```

Parmi elles, cas de fusion explicite vers une seule liste de gauche avec LFI:

```bash
python3 scripts/explore_left_lfi.py show left_plus_lfi_t1 single_left_after_explicit_fusion_with_lfi --limit 20
```

Parmi elles, cas où au moins deux listes de gauche restent présentes au 2d tour, avec LFI et une autre gauche:

```bash
python3 scripts/explore_left_lfi.py show left_plus_lfi_t1 multiple_left_t2_with_lfi --limit 20
```
