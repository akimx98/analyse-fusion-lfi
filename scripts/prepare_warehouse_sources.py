#!/usr/bin/env python3
import csv
import re
import unicodedata
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from python_calamine import CalamineWorkbook

from build_analysis_inputs import (
    LEFT_CODES,
    build_lists,
    classify_transitions,
    read_candidate_file,
    write_csv as write_legacy_csv,
    write_normalized_lists as write_legacy_lists,
)


ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
PREPARED = ROOT / "data" / "prepared"
DERIVED = ROOT / "data" / "derived"


def ensure_dir(path: Path):
    path.mkdir(parents=True, exist_ok=True)


def clean_text(value):
    if value is None:
        return ""
    value = str(value).replace("\u202f", " ").replace("\xa0", " ").strip()
    value = re.sub(r"\s+", " ", value)
    return value


def slugify(value: str) -> str:
    value = clean_text(value).lower()
    value = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode("ascii")
    value = re.sub(r"[^a-z0-9]+", "_", value)
    return value.strip("_")


def parse_int(value):
    value = clean_text(value).replace(" ", "")
    if not value:
        return ""
    value = value.replace(",", ".")
    try:
        return str(int(float(value)))
    except ValueError:
        return ""


def parse_float_fr(value):
    value = clean_text(value).replace(" ", "").replace("%", "").replace(",", ".")
    if not value:
        return ""
    try:
        return f"{float(value):.6f}".rstrip("0").rstrip(".")
    except ValueError:
        return ""


def parse_bool_oui_non(value):
    value = clean_text(value).upper()
    if not value:
        return ""
    return "1" if value == "OUI" else "0"


def write_csv(path: Path, rows, fieldnames=None):
    ensure_dir(path.parent)
    rows = list(rows)
    if fieldnames is None:
        if not rows:
            return
        fieldnames = list(rows[0].keys())
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def read_lines_with_fallback(path: Path, encodings=("utf-8-sig", "utf-8", "latin1")):
    last_error = None
    for encoding in encodings:
        try:
            return path.read_text(encoding=encoding).splitlines()
        except UnicodeDecodeError as exc:
            last_error = exc
    raise last_error


def read_delimited_table(path: Path, header_tokens=None):
    lines = read_lines_with_fallback(path)
    header_index = None
    for index, line in enumerate(lines):
        line_clean = clean_text(line)
        if not line_clean:
            continue
        if header_tokens is None:
            header_index = index
            break
        if all(token in line for token in header_tokens):
            header_index = index
            break
    if header_index is None:
        raise RuntimeError(f"Impossible de trouver l'en-tete dans {path}")

    header_line = lines[header_index]
    delimiter = max(["\t", ";", ","], key=header_line.count)
    reader = csv.reader(lines[header_index:], delimiter=delimiter)
    header = next(reader)
    rows = []
    for row in reader:
        if not any(clean_text(cell) for cell in row):
            continue
        if len(row) < len(header):
            row = row + [""] * (len(header) - len(row))
        elif len(row) > len(header):
            row = row[: len(header)]
        rows.append({clean_text(key): clean_text(value) for key, value in zip(header, row)})
    return rows


def rows_from_workbook(path: Path, sheet_name: str):
    workbook = CalamineWorkbook.from_path(str(path))
    return workbook.get_sheet_by_name(sheet_name).to_python()


def rows_from_zipped_workbook(zip_path: Path, workbook_name_suffix: str, sheet_name: str):
    with TemporaryDirectory() as tmpdir:
        with ZipFile(zip_path) as zf:
            target = next(name for name in zf.namelist() if name.endswith(workbook_name_suffix))
            extracted = Path(zf.extract(target, tmpdir))
        return rows_from_workbook(extracted, sheet_name)


def find_header_row(rows, required_headers):
    normalized_required = {clean_text(value) for value in required_headers}
    for index, row in enumerate(rows):
        normalized_row = {clean_text(cell) for cell in row if clean_text(cell)}
        if normalized_required.issubset(normalized_row):
            return index
    raise RuntimeError(f"Impossible de trouver l'en-tete {required_headers}")


def normalize_code(value, width=None):
    value = clean_text(value)
    if not value:
        return ""
    if re.fullmatch(r"\d+(\.0+)?", value):
        value = str(int(float(value)))
    if width and value.isdigit():
        value = value.zfill(width)
    return value


def build_2026_candidate_rows(path: Path):
    rows = []
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle, delimiter=";")
        for row in reader:
            panneau = clean_text(row.get("Numéro de panneau") or row.get("Numero de panneau"))
            ordre = clean_text(row.get("Ordre"))
            if not clean_text(row.get("Code circonscription")) or not panneau or not ordre:
                continue
            rows.append(
                {
                    "code_departement": clean_text(row.get("Code département")),
                    "departement": clean_text(row.get("Département")),
                    "code_commune": clean_text(row.get("Code circonscription")),
                    "libelle_commune": clean_text(row.get("Circonscription")),
                    "panneau": panneau,
                    "libelle_abrege": clean_text(row.get("Libellé abrégé de liste")),
                    "libelle_liste": clean_text(row.get("Libellé de la liste")),
                    "code_nuance": clean_text(row.get("Code nuance de liste")),
                    "nuance": clean_text(row.get("Nuance de liste")),
                    "tete_liste": parse_bool_oui_non(row.get("Tête de liste")),
                    "ordre_candidat": parse_int(row.get("Ordre")),
                    "sexe": clean_text(row.get("Sexe")),
                    "nom_candidat": clean_text(row.get("Nom sur le bulletin de vote")),
                    "prenom_candidat": clean_text(row.get("Prénom sur le bulletin de vote")),
                    "nationalite": clean_text(row.get("Nationalité")),
                    "code_personnalite": clean_text(row.get("Code personnalité")),
                    "candidat_conseil_communautaire": clean_text(row.get("CC")),
                }
            )
    return rows


def build_2026_list_rows(path: Path, tour_label: str):
    list_map = build_lists(read_candidate_file(path), tour_label)
    rows = []
    for entry in sorted(list_map.values(), key=lambda value: (value["code_commune"], value["panneau"])):
        rows.append(
            {
                "tour": entry["tour"],
                "code_commune": entry["code_commune"],
                "libelle_commune": entry["libelle_commune"],
                "code_departement": entry["code_departement"],
                "departement": entry["departement"],
                "panneau": entry["panneau"],
                "head_last_name": entry["head_last_name"],
                "head_first_name": entry["head_first_name"],
                "code_nuance": entry["code_nuance"],
                "nuance": entry["nuance"],
                "libelle_abrege": entry["libelle_abrege"],
                "libelle_liste": entry["libelle_liste"],
                "candidate_count": str(entry["candidate_count"]),
                "is_left": "1" if entry["code_nuance"] in LEFT_CODES else "0",
                "is_lfi_nuance": "1" if entry["code_nuance"] == "LFI" else "0",
                "is_union_left_nuance": "1" if entry["code_nuance"] == "LUG" else "0",
                "manual_lfi_coalition_coding_needed": "1" if entry["code_nuance"] == "LUG" else "0",
            }
        )
    return list_map, rows


def build_2026_resultats_t1_rows(path: Path):
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle, delimiter=";")
        commune_rows = []
        list_rows = []
        for row in reader:
            code_commune = clean_text(row.get("Code commune"))
            if not code_commune:
                continue
            commune_row = {
                "code_departement": clean_text(row.get("Code département")),
                "departement": clean_text(row.get("Libellé département")),
                "code_commune": code_commune,
                "libelle_commune": clean_text(row.get("Libellé commune")),
                "inscrits": parse_int(row.get("Inscrits")),
                "votants": parse_int(row.get("Votants")),
                "pct_votants": parse_float_fr(row.get("% Votants")),
                "abstentions": parse_int(row.get("Abstentions")),
                "pct_abstentions": parse_float_fr(row.get("% Abstentions")),
                "exprimes": parse_int(row.get("Exprimés")),
                "pct_exprimes_inscrits": parse_float_fr(row.get("% Exprimés/inscrits")),
                "pct_exprimes_votants": parse_float_fr(row.get("% Exprimés/votants")),
                "blancs": parse_int(row.get("Blancs")),
                "pct_blancs_inscrits": parse_float_fr(row.get("% Blancs/inscrits")),
                "pct_blancs_votants": parse_float_fr(row.get("% Blancs/votants")),
                "nuls": parse_int(row.get("Nuls")),
                "pct_nuls_inscrits": parse_float_fr(row.get("% Nuls/inscrits")),
                "pct_nuls_votants": parse_float_fr(row.get("% Nuls/votants")),
                "n_listes": "0",
            }
            n_listes = 0
            for index in range(1, 14):
                panneau = clean_text(row.get(f"Numéro de panneau {index}"))
                if not panneau:
                    continue
                n_listes += 1
                list_rows.append(
                    {
                        "code_departement": clean_text(row.get("Code département")),
                        "departement": clean_text(row.get("Libellé département")),
                        "code_commune": code_commune,
                        "libelle_commune": clean_text(row.get("Libellé commune")),
                        "inscrits": parse_int(row.get("Inscrits")),
                        "exprimes": parse_int(row.get("Exprimés")),
                        "panneau": panneau,
                        "rang_arrivee_t1": str(index),
                        "head_last_name": clean_text(row.get(f"Nom candidat {index}")),
                        "head_first_name": clean_text(row.get(f"Prénom candidat {index}")),
                        "head_gender": clean_text(row.get(f"Sexe candidat {index}")),
                        "code_nuance": clean_text(row.get(f"Nuance liste {index}")),
                        "libelle_abrege": clean_text(row.get(f"Libellé abrégé de liste {index}")),
                        "libelle_liste": clean_text(row.get(f"Libellé de liste {index}")),
                        "voix": parse_int(row.get(f"Voix {index}")),
                        "pct_voix_inscrits": parse_float_fr(row.get(f"% Voix/inscrits {index}")),
                        "pct_voix_exprimes": parse_float_fr(row.get(f"% Voix/exprimés {index}")),
                        "elu": parse_bool_oui_non(row.get(f"Elu {index}")),
                        "sieges_cm": parse_int(row.get(f"Sièges au CM {index}")),
                        "sieges_cc": parse_int(row.get(f"Sièges au CC {index}")),
                    }
                )
            commune_row["n_listes"] = str(n_listes)
            commune_rows.append(commune_row)
    return commune_rows, list_rows


def normalize_name_key(value: str) -> str:
    value = clean_text(value).upper()
    value = re.sub(r"^(M|M\\.|MME|MME\\.|MONSIEUR|MADAME)\\s+", "", value)
    return value


def split_conduite_par(value: str):
    clean = normalize_name_key(value)
    if not clean:
        return "", ""
    parts = clean.split(" ")
    if len(parts) == 1:
        return parts[0], ""
    return parts[-1], " ".join(parts[:-1])


def build_t2_panel_mapping(list_rows):
    by_label = {}
    by_head = {}
    for row in list_rows:
        label_key = (row["code_commune"], normalize_name_key(row["libelle_liste"]))
        head_key = (
            row["code_commune"],
            normalize_name_key(row["head_last_name"]),
            normalize_name_key(row["head_first_name"]),
        )
        by_label[label_key] = row["panneau"]
        by_head[head_key] = row["panneau"]
    return by_label, by_head


def extract_panel_from_href(href: str) -> str:
    match = re.search(r"/(\d+)\.html$", clean_text(href))
    return match.group(1) if match else ""


def build_2026_resultats_t2_rows(list_rows_t2):
    by_label, by_head = build_t2_panel_mapping(list_rows_t2)

    list_rows = []
    with (DERIVED / "site_resultats_t2_par_liste.csv").open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            code_commune = clean_text(row.get("code_commune"))
            panel = by_label.get((code_commune, normalize_name_key(row.get("libelle_liste"))))
            if not panel:
                last_name, first_name = split_conduite_par(row.get("conduite_par"))
                panel = by_head.get((code_commune, last_name, first_name))
            if not panel:
                panel = extract_panel_from_href(row.get("rappel_candidature_relative_url"))
            list_rows.append(
                {
                    "code_commune": code_commune,
                    "libelle_commune": clean_text(row.get("libelle_commune")),
                    "scope": clean_text(row.get("scope")),
                    "source_url": clean_text(row.get("source_url")),
                    "rang_liste": parse_int(row.get("rang_liste")),
                    "panel_t2": clean_text(panel),
                    "libelle_liste": clean_text(row.get("libelle_liste")),
                    "rappel_candidature_relative_url": clean_text(row.get("rappel_candidature_relative_url")),
                    "conduite_par": clean_text(row.get("conduite_par")),
                    "nuance": clean_text(row.get("nuance")),
                    "voix": parse_int(row.get("voix")),
                    "pct_inscrits": parse_float_fr(row.get("pct_inscrits")),
                    "pct_exprimes": parse_float_fr(row.get("pct_exprimes")),
                    "sieges_cm": parse_int(row.get("sieges_cm")),
                    "sieges_cc": parse_int(row.get("sieges_cc")),
                    "gagnante_t2": "1" if parse_int(row.get("rang_liste")) == "1" else "0",
                }
            )

    commune_rows = []
    with (DERIVED / "site_mentions_t2_par_commune.csv").open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            commune_rows.append(
                {
                    "code_commune": clean_text(row.get("code_commune")),
                    "libelle_commune": clean_text(row.get("libelle_commune")),
                    "scope": clean_text(row.get("scope")),
                    "source_relative_url": clean_text(row.get("source_relative_url")),
                    "source_url": clean_text(row.get("source_url")),
                    "inscrits": parse_int(row.get("inscrits")),
                    "abstentions": parse_int(row.get("abstentions")),
                    "pct_abstentions_inscrits": parse_float_fr(row.get("pct_abstentions_inscrits")),
                    "votants": parse_int(row.get("votants")),
                    "pct_votants_inscrits": parse_float_fr(row.get("pct_votants_inscrits")),
                    "blancs": parse_int(row.get("blancs")),
                    "pct_blancs_inscrits": parse_float_fr(row.get("pct_blancs_inscrits")),
                    "pct_blancs_votants": parse_float_fr(row.get("pct_blancs_votants")),
                    "nuls": parse_int(row.get("nuls")),
                    "pct_nuls_inscrits": parse_float_fr(row.get("pct_nuls_inscrits")),
                    "pct_nuls_votants": parse_float_fr(row.get("pct_nuls_votants")),
                    "exprimes": parse_int(row.get("exprimes")),
                    "pct_exprimes_inscrits": parse_float_fr(row.get("pct_exprimes_inscrits")),
                    "pct_exprimes_votants": parse_float_fr(row.get("pct_exprimes_votants")),
                }
            )
    return commune_rows, list_rows


def prepare_2026_bridge(t1_map, t2_map):
    rows = classify_transitions(t1_map, t2_map)
    normalized = []
    for row in rows:
        normalized.append(
            {
                "code_commune": clean_text(row.get("code_commune")),
                "libelle_commune": clean_text(row.get("libelle_commune")),
                "code_departement": clean_text(row.get("code_departement")),
                "departement": clean_text(row.get("departement")),
                "panneau_t1": clean_text(row.get("panneau_t1")),
                "head_last_name_t1": clean_text(row.get("head_last_name_t1")),
                "head_first_name_t1": clean_text(row.get("head_first_name_t1")),
                "code_nuance_t1": clean_text(row.get("code_nuance_t1")),
                "nuance_t1": clean_text(row.get("nuance_t1")),
                "libelle_liste_t1": clean_text(row.get("libelle_liste_t1")),
                "candidate_count_t1": parse_int(row.get("candidate_count_t1")),
                "status_t2": clean_text(row.get("status_t2")),
                "panneau_t2": clean_text(row.get("panneau_t2")),
                "head_last_name_t2": clean_text(row.get("head_last_name_t2")),
                "head_first_name_t2": clean_text(row.get("head_first_name_t2")),
                "code_nuance_t2": clean_text(row.get("code_nuance_t2")),
                "nuance_t2": clean_text(row.get("nuance_t2")),
                "libelle_liste_t2": clean_text(row.get("libelle_liste_t2")),
                "candidate_count_t2": parse_int(row.get("candidate_count_t2")),
                "overlap_candidates": parse_int(row.get("overlap_candidates")),
                "n_significant_sources_in_target": parse_int(row.get("n_significant_sources_in_target")),
                "heuristic_note": clean_text(row.get("heuristic_note")),
            }
        )
    return normalized


def prepare_communes_cog():
    rows = []
    path = RAW / "communes" / "cog_2026_communes.csv"
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            rows.append(
                {
                    "type_commune": clean_text(row.get("TYPECOM")),
                    "code_commune": normalize_code(row.get("COM"), 5),
                    "code_region": normalize_code(row.get("REG"), 2),
                    "code_departement": clean_text(row.get("DEP")),
                    "code_collectivite": clean_text(row.get("CTCD")),
                    "code_arrondissement": clean_text(row.get("ARR")),
                    "tncc": clean_text(row.get("TNCC")),
                    "ncc": clean_text(row.get("NCC")),
                    "nccenr": clean_text(row.get("NCCENR")),
                    "libelle_commune": clean_text(row.get("LIBELLE")),
                    "code_canton": clean_text(row.get("CAN")),
                    "code_commune_parent": clean_text(row.get("COMPARENT")),
                }
            )
    write_csv(PREPARED / "communes" / "communes_cog_2026.csv", rows)


def prepare_communes_aav():
    rows = rows_from_zipped_workbook(
        RAW / "communes" / "aav_2020_au_01012026.zip",
        "AAV2020_au_01-01-2026.xlsx",
        "Composition_communale",
    )
    header_index = find_header_row(rows, ["CODGEO", "LIBGEO", "AAV2020"])
    header = [clean_text(value) for value in rows[header_index]]
    out = []
    for raw_row in rows[header_index + 1 :]:
        if len(raw_row) < len(header):
            raw_row = list(raw_row) + [""] * (len(header) - len(raw_row))
        row = {header[i]: clean_text(raw_row[i]) for i in range(len(header))}
        if not row.get("CODGEO"):
            continue
        out.append(
            {
                "code_commune": normalize_code(row.get("CODGEO"), 5),
                "libelle_commune": row.get("LIBGEO", ""),
                "code_aav2020": row.get("AAV2020", ""),
                "libelle_aav2020": row.get("LIBAAV2020", ""),
                "categorie_aav2020": row.get("CATEAAV2020", ""),
                "code_departement": row.get("DEP", ""),
                "code_region": row.get("REG", ""),
            }
        )
    write_csv(PREPARED / "communes" / "communes_aav_2020.csv", out)


def prepare_communes_densite():
    rows = rows_from_workbook(RAW / "communes" / "grille_densite_2025.xlsx", "Maille communale")
    header_index = find_header_row(rows, ["CODGEO", "LIBGEO", "LIBDENS"])
    header = [clean_text(value) for value in rows[header_index]]
    out = []
    for raw_row in rows[header_index + 1 :]:
        if len(raw_row) < len(header):
            raw_row = list(raw_row) + [""] * (len(header) - len(raw_row))
        row = {header[i]: clean_text(raw_row[i]) for i in range(len(header))}
        if not row.get("CODGEO"):
            continue
        out.append(
            {
                "code_commune": normalize_code(row.get("CODGEO"), 5),
                "libelle_commune": row.get("LIBGEO", ""),
                "densite_code": row.get("DENS", ""),
                "densite_libelle": row.get("LIBDENS", ""),
                "population_municipale_2022": parse_int(row.get("PMUN22")),
                "densite_aav_code": row.get("DENS_AAV", ""),
                "densite_aav_libelle": row.get("LIBDENS_AAV", ""),
                "densite_7_code": row.get("DENS7", ""),
                "densite_7_libelle": row.get("LIBDENS7", ""),
            }
        )
    write_csv(PREPARED / "communes" / "communes_densite_2025.csv", out)


def build_ircom_code_commune(raw_dep: str, raw_commune: str) -> str:
    dep = clean_text(raw_dep)
    commune = normalize_code(raw_commune, 3)
    if not dep or not commune:
        return ""
    if dep.isdigit():
        if len(dep) == 3 and dep.startswith("97"):
            code_dep = dep
        elif len(dep) == 3:
            code_dep = dep[:2]
        else:
            code_dep = dep.zfill(2)
        return f"{code_dep}{commune}"
    return ""


def prepare_communes_revenus():
    rows = rows_from_zipped_workbook(
        RAW / "communes" / "ircom_2024_revenus_2023.zip",
        "ircom_communes_complet_revenus_2023.xlsx",
        "ListeCommune",
    )
    header_index = find_header_row(rows, ["Dép.", "Commune", "Libellé de la commune"])
    header_top = [clean_text(value) for value in rows[header_index]]
    header_bottom = [clean_text(value) for value in rows[header_index + 1]]
    headers = []
    last_top = ""
    for top, bottom in zip(header_top, header_bottom):
        if top:
            last_top = top
        base = top or last_top
        if bottom and bottom != base:
            headers.append(f"{base}__{bottom}")
        else:
            headers.append(base or bottom)

    out = []
    for raw_row in rows[header_index + 2 :]:
        if len(raw_row) < len(headers):
            raw_row = list(raw_row) + [""] * (len(headers) - len(raw_row))
        row = {headers[i]: clean_text(raw_row[i]) for i in range(len(headers))}
        if row.get("Revenu fiscal de référence par tranche (en euros)") != "Total":
            continue
        code_commune = build_ircom_code_commune(row.get("Dép."), row.get("Commune"))
        if not code_commune:
            continue
        out.append(
            {
                "code_commune": code_commune,
                "code_departement_ircom": clean_text(row.get("Dép.")),
                "code_commune_ircom": normalize_code(row.get("Commune"), 3),
                "libelle_commune": clean_text(row.get("Libellé de la commune")),
                "nb_foyers_fiscaux": parse_int(row.get("Nombre de foyers fiscaux")),
                "revenu_fiscal_reference_foyers": parse_float_fr(row.get("Revenu fiscal de référence des foyers fiscaux")),
                "impot_net_total": parse_float_fr(row.get("Impôt net (total)*")),
                "nb_foyers_fiscaux_imposes": parse_int(row.get("Nombre de foyers fiscaux imposés")),
                "revenu_fiscal_reference_foyers_imposes": parse_float_fr(
                    row.get("Revenu fiscal de référence des foyers fiscaux imposés")
                ),
                "traitements_salaires_nb_foyers": parse_int(
                    row.get("Traitements et salaires__Nombre de foyers concernés")
                ),
                "traitements_salaires_montant": parse_float_fr(row.get("Traitements et salaires__Montant")),
                "retraites_pensions_nb_foyers": parse_int(
                    row.get("Retraites et pensions__Nombre de foyers concernés")
                ),
                "retraites_pensions_montant": parse_float_fr(row.get("Retraites et pensions__Montant")),
            }
        )
    write_csv(PREPARED / "communes" / "communes_revenus_2023.csv", out)


def prepare_2026_structured_sources():
    raw_2026 = RAW / "elections_2026"

    t1_candidates = build_2026_candidate_rows(raw_2026 / "municipales_2026_candidatures_t1.csv")
    t2_candidates = build_2026_candidate_rows(raw_2026 / "municipales_2026_candidatures_t2.csv")
    write_csv(PREPARED / "elections_2026" / "municipales_2026_candidatures_t1_candidates.csv", t1_candidates)
    write_csv(PREPARED / "elections_2026" / "municipales_2026_candidatures_t2_candidates.csv", t2_candidates)

    t1_map, t1_lists = build_2026_list_rows(raw_2026 / "municipales_2026_candidatures_t1.csv", "t1")
    t2_map, t2_lists = build_2026_list_rows(raw_2026 / "municipales_2026_candidatures_t2.csv", "t2")
    write_csv(PREPARED / "elections_2026" / "municipales_2026_listes_t1.csv", t1_lists)
    write_csv(PREPARED / "elections_2026" / "municipales_2026_listes_t2.csv", t2_lists)

    write_legacy_lists(DERIVED / "listes_2026_t1_normalized.csv", t1_map)
    write_legacy_lists(DERIVED / "listes_2026_t2_normalized.csv", t2_map)

    t1_communes, t1_resultats = build_2026_resultats_t1_rows(raw_2026 / "municipales_2026_resultats_communes_t1.csv")
    write_csv(PREPARED / "elections_2026" / "municipales_2026_resultats_t1_communes.csv", t1_communes)
    write_csv(PREPARED / "elections_2026" / "municipales_2026_resultats_t1_listes.csv", t1_resultats)

    t2_communes, t2_resultats = build_2026_resultats_t2_rows(t2_lists)
    write_csv(PREPARED / "elections_2026" / "municipales_2026_resultats_t2_communes_site.csv", t2_communes)
    write_csv(PREPARED / "elections_2026" / "municipales_2026_resultats_t2_listes_site.csv", t2_resultats)

    bridge_rows = prepare_2026_bridge(t1_map, t2_map)
    write_csv(PREPARED / "elections_2026" / "municipales_2026_bridge_t1_t2_heuristique.csv", bridge_rows)
    write_legacy_csv(DERIVED / "fusions_desistements_2026_heuristique.csv", bridge_rows)

    maires = []
    with (raw_2026 / "municipales_2026_maires_sortants.csv").open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle, delimiter=";")
        for row in reader:
            maires.append(
                {
                    "code_departement": clean_text(row.get("Code du département")),
                    "departement": clean_text(row.get("Libellé du département")),
                    "code_collectivite_statut_particulier": clean_text(row.get("Code de la collectivité à statut particulier")),
                    "libelle_collectivite_statut_particulier": clean_text(
                        row.get("Libellé de la collectivité à statut particulier")
                    ),
                    "code_commune": clean_text(row.get("Code de la commune")),
                    "libelle_commune": clean_text(row.get("Libellé de la commune")),
                    "nom_elu": clean_text(row.get("Nom de l'élu")),
                    "prenom_elu": clean_text(row.get("Prénom de l'élu")),
                    "code_sexe": clean_text(row.get("Code sexe")),
                    "date_naissance": clean_text(row.get("Date de naissance")),
                    "code_csp": clean_text(row.get("Code de la catégorie socio-professionnelle")),
                    "libelle_csp": clean_text(row.get("Libellé de la catégorie socio-professionnelle")),
                    "date_debut_mandat": clean_text(row.get("Date de début du mandat")),
                    "date_debut_fonction": clean_text(row.get("Date de début de la fonction")),
                }
            )
    write_csv(PREPARED / "elections_2026" / "municipales_2026_maires_sortants.csv", maires)

    conseillers = []
    with (raw_2026 / "municipales_2026_conseillers_sortants.csv").open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle, delimiter=";")
        for row in reader:
            conseillers.append(
                {
                    "code_departement": clean_text(row.get("Code du département")),
                    "departement": clean_text(row.get("Libellé du département")),
                    "code_collectivite_statut_particulier": clean_text(row.get("Code de la collectivité à statut particulier")),
                    "libelle_collectivite_statut_particulier": clean_text(
                        row.get("Libellé de la collectivité à statut particulier")
                    ),
                    "code_commune": clean_text(row.get("Code de la commune")),
                    "libelle_commune": clean_text(row.get("Libellé de la commune")),
                    "nom_elu": clean_text(row.get("Nom de l'élu")),
                    "prenom_elu": clean_text(row.get("Prénom de l'élu")),
                    "code_sexe": clean_text(row.get("Code sexe")),
                    "date_naissance": clean_text(row.get("Date de naissance")),
                    "code_csp": clean_text(row.get("Code de la catégorie socio-professionnelle")),
                    "libelle_csp": clean_text(row.get("Libellé de la catégorie socio-professionnelle")),
                    "date_debut_mandat": clean_text(row.get("Date de début du mandat")),
                    "libelle_fonction": clean_text(row.get("Libellé de la fonction")),
                    "date_debut_fonction": clean_text(row.get("Date de début de la fonction")),
                    "code_nationalite": clean_text(row.get("Code nationalité")),
                }
            )
    write_csv(PREPARED / "elections_2026" / "municipales_2026_conseillers_sortants.csv", conseillers)

    sheet_rows = rows_from_workbook(raw_2026 / "municipales_2026_sieges_a_pourvoir.xlsx", "Feuil1")
    header = [clean_text(value) for value in sheet_rows[0]]
    sieges = []
    for raw_row in sheet_rows[1:]:
        if len(raw_row) < len(header):
            raw_row = list(raw_row) + [""] * (len(header) - len(raw_row))
        row = {header[i]: clean_text(raw_row[i]) for i in range(len(header))}
        code_commune = clean_text(row.get("CODE_COMMUNE"))
        if not code_commune:
            continue
        sieges.append(
            {
                "code_departement": clean_text(row.get("CODE_DPT")),
                "departement": clean_text(row.get("LIB_DPT")),
                "code_epci": clean_text(row.get("CODE_EPCI")),
                "libelle_epci": clean_text(row.get("LIB_EPCI")),
                "code_commune": code_commune,
                "libelle_commune": clean_text(row.get("LIB_COMMUNE")),
                "code_commune_associee": clean_text(row.get("CODE_COM_ASSOCIEE")),
                "libelle_commune_associee": clean_text(row.get("LIB_COM_ASSOCIEE")),
                "nb_bureaux_vote": parse_int(row.get("NBRE_BV")),
                "population": parse_int(row.get("POPULATION")),
                "inscrits": parse_int(row.get("INSCRITS")),
                "nb_sieges_conseil_municipal": parse_int(row.get("NBRE_SAP_COM")),
                "nb_sieges_conseil_communautaire": parse_int(row.get("NBRE_SAP_EPCI")),
            }
        )
    write_csv(PREPARED / "elections_2026" / "municipales_2026_sieges_a_pourvoir.csv", sieges)

    elus = []
    with (raw_2026 / "municipales_2026_candidats_elus_t1.csv").open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle, delimiter=";")
        for row in reader:
            elus.append(
                {
                    "nom_personne": clean_text(row.get("NOMPSN")),
                    "prenom_personne": clean_text(row.get("PREPSN")),
                    "date_naissance": clean_text(row.get("DATNAIPSN")),
                    "sexe": clean_text(row.get("SEXPSN")),
                    "code_profession": clean_text(row.get("CODPRO")),
                    "effectif_legal": parse_int(row.get("EFFECTIF_LEGAL")),
                    "code_departement": clean_text(row.get("CODDPT")),
                    "code_commune": clean_text(row.get("CODCOM")),
                    "elu_epci": clean_text(row.get("IND_ELU_EPCI")),
                    "code_nuance_liste": clean_text(row.get("CODE_NUANCE_DE_LISTE")),
                    "code_personnalite": clean_text(row.get("CODE_PERSONNALITE")),
                    "tour_election": clean_text(row.get("TOUR_ELECTION")),
                }
            )
    write_csv(PREPARED / "elections_2026" / "municipales_2026_candidats_elus_t1.csv", elus)


def prepare_2020_sources():
    raw_2020 = RAW / "elections_2020"
    configs = [
        (
            raw_2020 / "municipales_2020_candidatures_1000plus_t1.txt",
            PREPARED / "elections_2020" / "municipales_2020_candidatures_t1.csv",
            ["Code du département", "Libellé du département"],
        ),
        (
            raw_2020 / "municipales_2020_candidatures_1000plus_t2.txt",
            PREPARED / "elections_2020" / "municipales_2020_candidatures_t2.csv",
            ["Code du département", "Libellé du département"],
        ),
        (
            raw_2020 / "municipales_2020_resultats_1000plus_t1.txt",
            PREPARED / "elections_2020" / "municipales_2020_resultats_t1.csv",
            ["Code du département", "Libellé du département", "Code de la commune"],
        ),
        (
            raw_2020 / "municipales_2020_resultats_1000plus_t2.txt",
            PREPARED / "elections_2020" / "municipales_2020_resultats_t2.csv",
            ["Code du département", "Libellé du département", "Code de la commune"],
        ),
    ]
    for source_path, output_path, header_tokens in configs:
        rows = read_delimited_table(source_path, header_tokens=header_tokens)
        normalized = []
        for row in rows:
            normalized.append({slugify(key): clean_text(value) for key, value in row.items()})
        write_csv(output_path, normalized)


def prepare_all():
    ensure_dir(PREPARED)
    ensure_dir(PREPARED / "communes")
    ensure_dir(PREPARED / "elections_2020")
    ensure_dir(PREPARED / "elections_2026")
    ensure_dir(DERIVED)

    print("prepare: communes_cog", flush=True)
    prepare_communes_cog()
    print("prepare: communes_aav", flush=True)
    prepare_communes_aav()
    print("prepare: communes_densite", flush=True)
    prepare_communes_densite()
    print("prepare: communes_revenus", flush=True)
    prepare_communes_revenus()
    print("prepare: elections_2026", flush=True)
    prepare_2026_structured_sources()
    print("prepare: elections_2020", flush=True)
    prepare_2020_sources()
    print("prepare: done", flush=True)


def main():
    prepare_all()
    print(PREPARED)


if __name__ == "__main__":
    main()
