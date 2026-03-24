# Analyse gauche et LFI au 2d tour

Champ: communes avec 2d tour municipal, hors arrondissements/secteurs PLM.

Avertissement: ces comparaisons sont descriptives. Elles ne constituent pas une estimation causale de l'effet de LFI.

## Meilleure liste de gauche par commune

### avec_lfi
- univers: best_left_per_commune
- n_obs: 31
- mean_pct_exprimes_t2: 41.41
- median_pct_exprimes_t2: 45.52
- win_rate_pct: 32.26
- mean_t1_total_left_pct_exprimes: 51.62
- mean_delta_vs_t1_total_left: -10.2

### sans_lfi
- univers: best_left_per_commune
- n_obs: 595
- mean_pct_exprimes_t2: 36.27
- median_pct_exprimes_t2: 39.58
- win_rate_pct: 38.66
- mean_t1_total_left_pct_exprimes: 42.72
- mean_delta_vs_t1_total_left: -6.45

## Communes avec une seule liste de gauche au 2d tour

### avec_lfi
- univers: unique_left_per_commune
- n_obs: 22
- mean_pct_exprimes_t2: 41.85
- median_pct_exprimes_t2: 45.53
- win_rate_pct: 18.18
- mean_t1_total_left_pct_exprimes: 46.29
- mean_delta_vs_t1_total_left: -4.44

### sans_lfi
- univers: unique_left_per_commune
- n_obs: 438
- mean_pct_exprimes_t2: 34.54
- median_pct_exprimes_t2: 37.35
- win_rate_pct: 28.08
- mean_t1_total_left_pct_exprimes: 34.8
- mean_delta_vs_t1_total_left: -0.26

## Alliances explicites de gauche uniquement

### alliance_avec_lfi
- univers: explicit_left_alliances
- n_obs: 18
- mean_pct_exprimes_t2: 43.74
- median_pct_exprimes_t2: 45.67
- win_rate_pct: 22.22
- mean_t1_total_left_pct_exprimes: 49.71
- mean_delta_vs_t1_total_left: -5.97

### alliance_sans_lfi
- univers: explicit_left_alliances
- n_obs: 26
- mean_pct_exprimes_t2: 44.0
- median_pct_exprimes_t2: 43.17
- win_rate_pct: 38.46
- mean_t1_total_left_pct_exprimes: 50.33
- mean_delta_vs_t1_total_left: -6.34
