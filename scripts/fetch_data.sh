#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
INCLUDE_HEAVY=0

for arg in "$@"; do
  case "$arg" in
    --include-heavy)
      INCLUDE_HEAVY=1
      ;;
    *)
      printf 'unknown option: %s\n' "$arg" >&2
      exit 1
      ;;
  esac
done

download() {
  local rel="$1"
  local url="$2"
  local dst="$ROOT_DIR/$rel"
  local tmp="${dst}.part"
  mkdir -p "$(dirname "$dst")"
  if [[ -s "$dst" ]]; then
    printf 'skip  %s\n' "$rel"
    return 0
  fi
  printf 'fetch %s\n' "$rel"
  rm -f "$tmp"
  curl -L --fail --retry 3 --retry-delay 2 --output "$tmp" "$url"
  mv "$tmp" "$dst"
}

while IFS='|' read -r rel url; do
  [[ -z "${rel}" ]] && continue
  download "$rel" "$url"
done <<'EOF'
data/raw/elections_2026/municipales_2026_candidatures_t1.csv|https://static.data.gouv.fr/resources/elections-municipales-2026-listes-candidates-au-premier-tour/20260313-152615/municipales-2026-candidatures-france-entiere-tour-1-2026-03-13.csv
data/raw/elections_2026/municipales_2026_candidatures_t2.csv|https://static.data.gouv.fr/resources/elections-municipales-2026-listes-candidates-au-second-tour/20260320-141955/municipales-2026-candidatures-france-entiere-tour-2-2026-03-20.csv
data/raw/elections_2026/municipales_2026_resultats_communes_t1.csv|https://static.data.gouv.fr/resources/elections-municipales-2026-resultats-du-premier-tour/20260320-164339/municipales-2026-resultats-communes-2026-03-20.csv
data/raw/elections_2026/municipales_2026_resultats_bv_t1.csv|https://static.data.gouv.fr/resources/elections-municipales-2026-resultats-du-premier-tour/20260320-164249/municipales-2026-resultats-bv-par-communes-2026-03-20.csv
data/raw/elections_2026/municipales_2026_candidats_elus_t1.csv|https://static.data.gouv.fr/resources/elections-municipales-2026-resultats-du-premier-tour/20260320-164100/municipales-2026-candidats-elus-france-entiere-tour-1-2026-03-20.csv
data/raw/elections_2026/plm_2026_candidatures_t1.csv|https://static.data.gouv.fr/resources/elections-municipales-2026-listes-candidates-au-premier-tour/20260313-151835/conseils-darrondissement-paris-lyon-marseille-2026-candidatures-france-entiere-tour-1-2026-03-13.csv
data/raw/elections_2026/plm_2026_candidatures_t2.csv|https://static.data.gouv.fr/resources/elections-municipales-2026-listes-candidates-au-second-tour/20260318-184818/conseils-darrondissement-paris-lyon-marseille-2026-candidatures-france-entiere-tour-2-2026-03-18.csv
data/raw/elections_2026/plm_2026_resultats_secteurs_t1.csv|https://static.data.gouv.fr/resources/elections-municipales-2026-resultats-du-premier-tour/20260316-160627/conseils-darrondissement-paris-lyon-marseille-2026-resultats-secteurs-2026-03-16.csv
data/raw/elections_2026/plm_2026_resultats_bv_secteurs_t1.csv|https://static.data.gouv.fr/resources/elections-municipales-2026-resultats-du-premier-tour/20260316-160625/conseils-darrondissement-paris-lyon-marseille-2026-resultats-bv-par-secteurs-2026-03-16.csv
data/raw/elections_2026/plm_2026_candidats_elus_t1.csv|https://static.data.gouv.fr/resources/elections-municipales-2026-resultats-du-premier-tour/20260316-162449/conseils-darrondissement-paris-lyon-marseille-2026-candidats-elus-tour-1-2026-03-16.csv
data/raw/elections_2026/municipales_2026_maires_sortants.csv|https://static.data.gouv.fr/resources/elections-municipales-2026-maires-et-conseillers-municipaux-sortants/20260302-101708/mun2026-maires-sortants-20260227.csv
data/raw/elections_2026/municipales_2026_conseillers_sortants.csv|https://static.data.gouv.fr/resources/elections-municipales-2026-maires-et-conseillers-municipaux-sortants/20260302-101449/mun2026-cm-sortants-20260227.csv
data/raw/elections_2026/municipales_2026_sieges_a_pourvoir.xlsx|https://static.data.gouv.fr/resources/elections-municipales-2026-nombre-de-sieges-a-pourvoir-aux-conseils-munciipaux-et-conseils-communautaires/20260228-002140/27-02-2026-mun-26-referentiels-nombre-de-cm-et-cc-a-pourvoir.xlsx
data/raw/elections_2020/municipales_2020_candidatures_1000plus_t1.txt|https://static.data.gouv.fr/resources/elections-municipales-2020-candidatures-au-1er-tour/20200304-105123/livre-des-listes-et-candidats.txt
data/raw/elections_2020/municipales_2020_candidatures_1000plus_t2.txt|https://static.data.gouv.fr/resources/elections-municipales-2020-candidatures-au-second-tour/20200605-144701/livre-des-listes-et-candidats-subcom-t2-france-entiere.txt
data/raw/elections_2020/municipales_2020_resultats_1000plus_t1.txt|https://static.data.gouv.fr/resources/elections-municipales-2020-resultats/20200525-133704/2020-05-18-resultats-communes-de-1000-et-plus.txt
data/raw/elections_2020/municipales_2020_resultats_1000plus_t2.txt|https://static.data.gouv.fr/resources/municipales-2020-resultats-2nd-tour/20200629-192435/2020-06-29-resultats-t2-communes-de-1000-hab-et-plus.txt
data/raw/communes/cog_2026_ensemble_csv.zip|https://www.insee.fr/fr/statistiques/fichier/8740222/cog_ensemble_2026_csv.zip
data/raw/communes/cog_2026_communes.csv|https://www.insee.fr/fr/statistiques/fichier/8740222/v_commune_2026.csv
data/raw/communes/aav_2020_au_01012026.zip|https://www.insee.fr/fr/statistiques/fichier/4803954/AAV2020_au_01-01-2026.zip
data/raw/communes/grille_densite_2025.xlsx|https://www.insee.fr/fr/statistiques/fichier/8571524/fichier_diffusion_2025.xlsx
data/raw/communes/ircom_2024_revenus_2023.zip|https://static.data.gouv.fr/resources/limpot-sur-le-revenu-par-collectivite-territoriale-ircom/20250919-135242/ircom-2024-revenus-2023.zip
data/raw/communes/communes_enrichies_nuance_2020.csv|https://static.data.gouv.fr/resources/communes-enrichies-avec-la-nuance-politique-france/20241202-093208/rne-enrichi-couleur-politique.csv
EOF

if [[ "$INCLUDE_HEAVY" -eq 1 ]]; then
  download \
    "data/raw/communes/ofgl_base_communes.csv" \
    "https://data.ofgl.fr/api/explore/v2.1/catalog/datasets/ofgl-base-communes/exports/csv?use_labels=true"
fi
