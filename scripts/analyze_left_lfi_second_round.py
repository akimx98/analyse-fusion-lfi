#!/usr/bin/env python3
import csv
import re
import statistics
from collections import Counter, defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
RAW_2026 = ROOT / "data" / "raw" / "elections_2026"
DERIVED = ROOT / "data" / "derived"

LEFT_CODES = {"LFI", "LUG", "LDVG", "LSOC", "LECO", "LVEC", "LCOM", "LEXG"}


def parse_int(value: str):
    value = (value or "").replace("\u202f", "").replace("\xa0", "").replace(" ", "").strip()
    if not value:
        return None
    if not value.isdigit():
        return None
    return int(value)


def parse_float_fr(value: str):
    value = (value or "").replace("\u202f", "").replace("\xa0", "").replace(" ", "").replace("%", "").replace(",", ".").strip()
    if not value:
        return None
    return float(value)


def pct(value):
    return None if value is None else round(value, 2)


def mean(values):
    values = [v for v in values if v is not None]
    return pct(sum(values) / len(values)) if values else None


def median(values):
    values = [v for v in values if v is not None]
    return pct(statistics.median(values)) if values else None


def win_rate(values):
    values = [v for v in values if v is not None]
    return pct(100 * sum(values) / len(values)) if values else None


def extract_panel_from_href(href: str):
    match = re.search(r"/(\d+)\.html$", href or "")
    return match.group(1) if match else ""


def normalize_text(value: str):
    value = (value or "").strip().upper()
    value = value.replace("\u202f", " ").replace("\xa0", " ")
    value = re.sub(r"\s+", " ", value)
    return value


def normalize_head_name(value: str):
    value = normalize_text(value)
    value = re.sub(r"^(M|MME|MME\.|M\.|MADAME|MONSIEUR)\s+", "", value)
    return value


def load_t2_panel_mapping():
    path = DERIVED / "listes_2026_t2_normalized.csv"
    by_label = {}
    by_head = {}
    with path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            code_commune = row["code_commune"]
            panel = row["panneau"]
            label_key = (code_commune, normalize_text(row["libelle_liste"]))
            by_label[label_key] = panel
            head_key = (code_commune, normalize_text(row["head_last_name"]), normalize_text(row["head_first_name"]))
            by_head[head_key] = panel
    return by_label, by_head


def split_head_name(value: str):
    clean = normalize_head_name(value)
    parts = clean.split(" ")
    if len(parts) < 2:
        return "", clean
    return normalize_text(parts[-1]), normalize_text(" ".join(parts[:-1]))


def load_t1_left_totals():
    path = RAW_2026 / "municipales_2026_resultats_communes_t1.csv"
    out = {}
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle, delimiter=";")
        for row in reader:
            code = (row.get("Code commune") or "").strip()
            left_total = 0.0
            best_left = None
            for i in range(1, 14):
                nuance = (row.get(f"Nuance liste {i}") or "").strip()
                share = parse_float_fr(row.get(f"% Voix/exprimés {i}", ""))
                if nuance in LEFT_CODES and share is not None:
                    left_total += share
                    best_left = share if best_left is None else max(best_left, share)
            out[code] = {
                "t1_total_left_pct_exprimes": pct(left_total),
                "t1_best_left_pct_exprimes": pct(best_left),
            }
    return out


def load_t2_results():
    path = DERIVED / "site_resultats_t2_par_liste.csv"
    by_label, by_head = load_t2_panel_mapping()
    rows = []
    with path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            label_key = (row["code_commune"], normalize_text(row["libelle_liste"]))
            head_last_name, head_first_name = split_head_name(row["conduite_par"])
            head_key = (row["code_commune"], head_last_name, head_first_name)
            panel = by_label.get(label_key) or by_head.get(head_key) or extract_panel_from_href(row["rappel_candidature_relative_url"]) or row["rang_liste"]
            rows.append(
                {
                    **row,
                    "panel_t2": str(panel),
                    "voix_num": parse_int(row["voix"]),
                    "pct_exprimes_num": parse_float_fr(row["pct_exprimes"]),
                    "pct_inscrits_num": parse_float_fr(row["pct_inscrits"]),
                    "is_left": row["nuance"] in LEFT_CODES,
                }
            )
    return rows


def load_target_sources():
    path = DERIVED / "fusions_desistements_2026_heuristique.csv"
    by_target = defaultdict(list)
    with path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            if row["status_t2"] not in {"maintenue", "fusion", "rattachement_probable"}:
                continue
            key = (row["code_commune"], row["panneau_t2"])
            by_target[key].append(row)

    out = {}
    for key, rows in by_target.items():
        source_codes = sorted({row["code_nuance_t1"] for row in rows if row["code_nuance_t1"]})
        left_source_codes = sorted(code for code in source_codes if code in LEFT_CODES)
        n_distinct_sources = len(source_codes)
        n_distinct_left_sources = len(left_source_codes)
        has_lfi_source = "LFI" in source_codes
        has_non_lfi_left_source = any(code in LEFT_CODES and code != "LFI" for code in source_codes)
        out[key] = {
            "source_codes_t1": "|".join(source_codes),
            "left_source_codes_t1": "|".join(left_source_codes),
            "has_lfi_source": has_lfi_source,
            "has_non_lfi_left_source": has_non_lfi_left_source,
            "n_distinct_sources": n_distinct_sources,
            "n_distinct_left_sources": n_distinct_left_sources,
            "explicit_left_fusion": has_lfi_source and has_non_lfi_left_source,
            "left_multi_source_without_lfi": (not has_lfi_source) and n_distinct_left_sources >= 2,
            "max_significant_sources_in_target": max(int(row["n_significant_sources_in_target"] or 0) for row in rows),
        }
    return out


def build_analysis_rows():
    t1_totals = load_t1_left_totals()
    t2_rows = load_t2_results()
    target_sources = load_target_sources()

    analysis_rows = []
    by_commune_left = defaultdict(list)

    for row in t2_rows:
        if not row["is_left"]:
            continue
        key = (row["code_commune"], row["panel_t2"])
        sources = target_sources.get(
            key,
            {
                "source_codes_t1": "",
                "left_source_codes_t1": "",
                "has_lfi_source": row["nuance"] == "LFI",
                "has_non_lfi_left_source": row["nuance"] != "LFI",
                "n_distinct_sources": 0,
                "n_distinct_left_sources": 1 if row["nuance"] in LEFT_CODES else 0,
                "explicit_left_fusion": False,
                "left_multi_source_without_lfi": False,
                "max_significant_sources_in_target": 0,
            },
        )

        t1 = t1_totals.get(row["code_commune"], {})
        is_winner = row["rang_liste"] == "1"
        broad_group = "avec_lfi" if sources["has_lfi_source"] or row["nuance"] == "LFI" else "sans_lfi"
        if sources["explicit_left_fusion"]:
            alliance_group = "alliance_avec_lfi"
        elif sources["left_multi_source_without_lfi"]:
            alliance_group = "alliance_sans_lfi"
        else:
            alliance_group = "pas_alliance_explice"

        analysis_row = {
            "code_commune": row["code_commune"],
            "libelle_commune": row["libelle_commune"],
            "panel_t2": row["panel_t2"],
            "libelle_liste_t2": row["libelle_liste"],
            "nuance_t2": row["nuance"],
            "pct_exprimes_t2": pct(row["pct_exprimes_num"]),
            "pct_inscrits_t2": pct(row["pct_inscrits_num"]),
            "voix_t2": row["voix_num"],
            "gagnante_t2": int(is_winner),
            "source_codes_t1": sources["source_codes_t1"],
            "left_source_codes_t1": sources["left_source_codes_t1"],
            "has_lfi_source": int(sources["has_lfi_source"]),
            "has_non_lfi_left_source": int(sources["has_non_lfi_left_source"]),
            "n_distinct_sources": sources["n_distinct_sources"],
            "n_distinct_left_sources": sources["n_distinct_left_sources"],
            "explicit_left_fusion": int(sources["explicit_left_fusion"]),
            "left_multi_source_without_lfi": int(sources["left_multi_source_without_lfi"]),
            "broad_lfi_group": broad_group,
            "alliance_group": alliance_group,
            "t1_total_left_pct_exprimes": t1.get("t1_total_left_pct_exprimes"),
            "t1_best_left_pct_exprimes": t1.get("t1_best_left_pct_exprimes"),
            "delta_vs_t1_total_left": None
            if t1.get("t1_total_left_pct_exprimes") is None or row["pct_exprimes_num"] is None
            else pct(row["pct_exprimes_num"] - t1["t1_total_left_pct_exprimes"]),
        }
        analysis_rows.append(analysis_row)
        by_commune_left[row["code_commune"]].append(analysis_row)

    commune_best_left = []
    for code_commune, rows in by_commune_left.items():
        rows_sorted = sorted(rows, key=lambda row: (row["pct_exprimes_t2"] is not None, row["pct_exprimes_t2"]), reverse=True)
        best = dict(rows_sorted[0])
        best["n_left_lists_t2_in_commune"] = len(rows)
        best["commune_level_left_unique_t2"] = int(len(rows) == 1)
        commune_best_left.append(best)

    commune_best_left.sort(key=lambda row: row["code_commune"])
    analysis_rows.sort(key=lambda row: (row["code_commune"], row["panel_t2"]))
    return analysis_rows, commune_best_left


def summarize_group(rows, label):
    return {
        "univers": label,
        "n_obs": len(rows),
        "mean_pct_exprimes_t2": mean([row["pct_exprimes_t2"] for row in rows]),
        "median_pct_exprimes_t2": median([row["pct_exprimes_t2"] for row in rows]),
        "win_rate_pct": win_rate([row["gagnante_t2"] for row in rows]),
        "mean_t1_total_left_pct_exprimes": mean([row["t1_total_left_pct_exprimes"] for row in rows]),
        "mean_delta_vs_t1_total_left": mean([row["delta_vs_t1_total_left"] for row in rows]),
    }


def make_report(commune_best_left):
    sections = []

    def compare(rows, group_field, universe_label, group_values):
        stats = {}
        for value in group_values:
            subset = [row for row in rows if row[group_field] == value]
            stats[value] = summarize_group(subset, universe_label)
        return stats

    all_left = commune_best_left
    unique_left = [row for row in commune_best_left if row["commune_level_left_unique_t2"] == 1]
    explicit_alliances = [row for row in commune_best_left if row["alliance_group"] in {"alliance_avec_lfi", "alliance_sans_lfi"}]

    sections.append(
        (
            "Meilleure liste de gauche par commune",
            compare(all_left, "broad_lfi_group", "best_left_per_commune", ["avec_lfi", "sans_lfi"]),
        )
    )
    sections.append(
        (
            "Communes avec une seule liste de gauche au 2d tour",
            compare(unique_left, "broad_lfi_group", "unique_left_per_commune", ["avec_lfi", "sans_lfi"]),
        )
    )
    sections.append(
        (
            "Alliances explicites de gauche uniquement",
            compare(explicit_alliances, "alliance_group", "explicit_left_alliances", ["alliance_avec_lfi", "alliance_sans_lfi"]),
        )
    )

    report_lines = [
        "# Analyse gauche et LFI au 2d tour",
        "",
        "Champ: communes avec 2d tour municipal, hors arrondissements/secteurs PLM.",
        "",
        "Avertissement: ces comparaisons sont descriptives. Elles ne constituent pas une estimation causale de l'effet de LFI.",
        "",
    ]

    for title, stats in sections:
        report_lines.extend([f"## {title}", ""])
        for group_name, values in stats.items():
            report_lines.append(f"### {group_name}")
            for key, value in values.items():
                report_lines.append(f"- {key}: {value}")
            report_lines.append("")

    return "\n".join(report_lines).strip() + "\n"


def write_csv(path: Path, rows):
    if not rows:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def main():
    analysis_rows, commune_best_left = build_analysis_rows()
    write_csv(DERIVED / "analysis_left_t2_listes.csv", analysis_rows)
    write_csv(DERIVED / "analysis_left_t2_best_commune.csv", commune_best_left)
    report = make_report(commune_best_left)
    (ROOT / "docs" / "analysis_left_lfi_second_round.md").write_text(report, encoding="utf-8")
    print(report)


if __name__ == "__main__":
    main()
