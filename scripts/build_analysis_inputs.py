#!/usr/bin/env python3
import csv
import math
import re
from collections import defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
RAW_2026 = ROOT / "data" / "raw" / "elections_2026"
DERIVED = ROOT / "data" / "derived"

LEFT_CODES = {
    "LFI",
    "LUG",
    "LDVG",
    "LSOC",
    "LECO",
    "LVEC",
    "LCOM",
    "LEXG",
}


def normalize_text(value: str) -> str:
    value = (value or "").strip().upper()
    value = re.sub(r"\s+", " ", value)
    return value


def normalize_person(last_name: str, first_name: str) -> str:
    return f"{normalize_text(last_name)}|{normalize_text(first_name)}"


def read_candidate_file(path: Path):
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle, delimiter=";")
        rows = []
        for row in reader:
            commune = (row.get("Code circonscription") or "").strip()
            panel = (row.get("Numéro de panneau") or row.get("Numero de panneau") or "").strip()
            if not commune or not panel:
                continue
            rows.append(row)
        return rows


def build_lists(rows, tour_label):
    lists = {}
    for row in rows:
        key = ((row.get("Code circonscription") or "").strip(), (row.get("Numéro de panneau") or "").strip())
        entry = lists.setdefault(
            key,
            {
                "tour": tour_label,
                "code_commune": key[0],
                "libelle_commune": (row.get("Circonscription") or "").strip(),
                "code_departement": (row.get("Code département") or "").strip(),
                "departement": (row.get("Département") or "").strip(),
                "panneau": key[1],
                "libelle_abrege": (row.get("Libellé abrégé de liste") or "").strip(),
                "libelle_liste": (row.get("Libellé de la liste") or "").strip(),
                "code_nuance": (row.get("Code nuance de liste") or "").strip(),
                "nuance": (row.get("Nuance de liste") or "").strip(),
                "head_last_name": "",
                "head_first_name": "",
                "head_key": "",
                "candidate_count": 0,
                "candidate_keys": set(),
            },
        )

        person_key = normalize_person(
            row.get("Nom sur le bulletin de vote", ""),
            row.get("Prénom sur le bulletin de vote", ""),
        )
        if person_key != "|":
            entry["candidate_keys"].add(person_key)

        entry["candidate_count"] += 1
        if (row.get("Tête de liste") or "").strip().upper() == "OUI":
            entry["head_last_name"] = (row.get("Nom sur le bulletin de vote") or "").strip()
            entry["head_first_name"] = (row.get("Prénom sur le bulletin de vote") or "").strip()
            entry["head_key"] = person_key

    return lists


def write_normalized_lists(path: Path, lists):
    path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = [
        "tour",
        "code_commune",
        "libelle_commune",
        "code_departement",
        "departement",
        "panneau",
        "head_last_name",
        "head_first_name",
        "code_nuance",
        "nuance",
        "libelle_abrege",
        "libelle_liste",
        "candidate_count",
        "is_left",
        "is_lfi_nuance",
        "is_union_left_nuance",
        "manual_lfi_coalition_coding_needed",
    ]
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for entry in sorted(lists.values(), key=lambda x: (x["code_commune"], x["panneau"])):
            writer.writerow(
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
                    "candidate_count": entry["candidate_count"],
                    "is_left": int(entry["code_nuance"] in LEFT_CODES),
                    "is_lfi_nuance": int(entry["code_nuance"] == "LFI"),
                    "is_union_left_nuance": int(entry["code_nuance"] == "LUG"),
                    "manual_lfi_coalition_coding_needed": int(entry["code_nuance"] == "LUG"),
                }
            )


def overlap_count(first_round_list, second_round_list):
    return len(first_round_list["candidate_keys"] & second_round_list["candidate_keys"])


def significant_overlap(first_round_size, n_overlap):
    threshold = max(2, math.ceil(first_round_size * 0.15))
    return n_overlap >= threshold


def classify_transitions(first_round_lists, second_round_lists):
    t1_by_commune = defaultdict(list)
    t2_by_commune = defaultdict(list)
    for entry in first_round_lists.values():
        t1_by_commune[entry["code_commune"]].append(entry)
    for entry in second_round_lists.values():
        t2_by_commune[entry["code_commune"]].append(entry)

    transitions = []
    for commune, lists_t1 in sorted(t1_by_commune.items()):
        lists_t2 = t2_by_commune.get(commune, [])

        for src in lists_t1:
            best = None
            for dst in lists_t2:
                n_overlap = overlap_count(src, dst)
                if best is None or n_overlap > best["overlap_candidates"]:
                    best = {
                        "dst": dst,
                        "overlap_candidates": n_overlap,
                    }

            if not lists_t2:
                status = "pas_de_second_tour"
                target = None
                overlap = 0
                source_count = 0
            elif best and significant_overlap(src["candidate_count"], best["overlap_candidates"]):
                target = best["dst"]
                overlap = best["overlap_candidates"]
                source_count = sum(
                    1
                    for candidate in lists_t1
                    if significant_overlap(candidate["candidate_count"], overlap_count(candidate, target))
                )
                if src["head_key"] and src["head_key"] == target["head_key"] and source_count == 1:
                    status = "maintenue"
                elif source_count > 1:
                    status = "fusion"
                else:
                    status = "rattachement_probable"
            else:
                status = "retiree_ou_non_identifiee"
                target = best["dst"] if best else None
                overlap = best["overlap_candidates"] if best else 0
                source_count = 0

            transitions.append(
                {
                    "code_commune": commune,
                    "libelle_commune": src["libelle_commune"],
                    "code_departement": src["code_departement"],
                    "departement": src["departement"],
                    "panneau_t1": src["panneau"],
                    "head_last_name_t1": src["head_last_name"],
                    "head_first_name_t1": src["head_first_name"],
                    "code_nuance_t1": src["code_nuance"],
                    "nuance_t1": src["nuance"],
                    "libelle_liste_t1": src["libelle_liste"],
                    "candidate_count_t1": src["candidate_count"],
                    "status_t2": status,
                    "panneau_t2": target["panneau"] if target else "",
                    "head_last_name_t2": target["head_last_name"] if target else "",
                    "head_first_name_t2": target["head_first_name"] if target else "",
                    "code_nuance_t2": target["code_nuance"] if target else "",
                    "nuance_t2": target["nuance"] if target else "",
                    "libelle_liste_t2": target["libelle_liste"] if target else "",
                    "candidate_count_t2": target["candidate_count"] if target else "",
                    "overlap_candidates": overlap,
                    "n_significant_sources_in_target": source_count,
                    "heuristic_note": "Heuristique basee sur le recouvrement des candidats entre tours. A verifier pour les cas limites.",
                }
            )
    return transitions


def write_csv(path: Path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        return
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def main():
    t1_path = RAW_2026 / "municipales_2026_candidatures_t1.csv"
    t2_path = RAW_2026 / "municipales_2026_candidatures_t2.csv"

    if not t1_path.exists() or not t2_path.exists():
        raise SystemExit("Les fichiers de candidatures 2026 sont manquants. Lancez d'abord bash scripts/fetch_data.sh")

    t1_rows = read_candidate_file(t1_path)
    t2_rows = read_candidate_file(t2_path)

    t1_lists = build_lists(t1_rows, "t1")
    t2_lists = build_lists(t2_rows, "t2")

    write_normalized_lists(DERIVED / "listes_2026_t1_normalized.csv", t1_lists)
    write_normalized_lists(DERIVED / "listes_2026_t2_normalized.csv", t2_lists)

    transitions = classify_transitions(t1_lists, t2_lists)
    write_csv(DERIVED / "fusions_desistements_2026_heuristique.csv", transitions)


if __name__ == "__main__":
    main()
