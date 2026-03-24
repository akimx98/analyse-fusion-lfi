#!/usr/bin/env python3
import csv
from collections import defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DERIVED = ROOT / "data" / "derived"

LEFT_CODES = {"LFI", "LUG", "LDVG", "LSOC", "LECO", "LVEC", "LCOM", "LEXG"}


def read_csv(path: Path):
    with path.open("r", encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def join_codes(values):
    return "|".join(sorted(v for v in values if v))


def join_labels(values):
    return " || ".join(sorted(v for v in values if v))


def build_t1_index():
    rows = read_csv(DERIVED / "listes_2026_t1_normalized.csv")
    out = defaultdict(lambda: {"libelle_commune": "", "left_codes": [], "left_labels": []})
    for row in rows:
        code = row["code_commune"]
        out[code]["libelle_commune"] = row["libelle_commune"]
        if row["code_nuance"] in LEFT_CODES:
            out[code]["left_codes"].append(row["code_nuance"])
            out[code]["left_labels"].append(f"{row['code_nuance']}::{row['libelle_liste']}")
    return out


def build_t2_index():
    rows = read_csv(DERIVED / "listes_2026_t2_normalized.csv")
    out = defaultdict(lambda: {"libelle_commune": "", "left_codes": [], "left_labels": []})
    for row in rows:
        code = row["code_commune"]
        out[code]["libelle_commune"] = row["libelle_commune"]
        if row["code_nuance"] in LEFT_CODES:
            out[code]["left_codes"].append(row["code_nuance"])
            out[code]["left_labels"].append(f"{row['code_nuance']}::{row['libelle_liste']}")
    return out


def build_left_t2_results_index():
    rows = read_csv(DERIVED / "analysis_left_t2_listes.csv")
    by_commune = defaultdict(list)
    for row in rows:
        by_commune[row["code_commune"]].append(row)
    return by_commune


def main():
    t1 = build_t1_index()
    t2 = build_t2_index()
    left_t2_results = build_left_t2_results_index()

    all_codes = sorted(set(t1) | set(t2) | set(left_t2_results))
    output = []

    for code in all_codes:
        t1_data = t1.get(code, {"libelle_commune": "", "left_codes": [], "left_labels": []})
        t2_data = t2.get(code, {"libelle_commune": "", "left_codes": [], "left_labels": []})
        t2_result_rows = left_t2_results.get(code, [])
        best_left = max(t2_result_rows, key=lambda row: float(row["pct_exprimes_t2"] or 0)) if t2_result_rows else None
        surviving_left = t2_result_rows[0] if len(t2_result_rows) == 1 else None

        output.append(
            {
                "code_commune": code,
                "libelle_commune": t1_data["libelle_commune"] or t2_data["libelle_commune"] or (best_left["libelle_commune"] if best_left else ""),
                "t1_left_count": len(t1_data["left_codes"]),
                "t1_lfi_count": sum(1 for value in t1_data["left_codes"] if value == "LFI"),
                "t1_non_lfi_left_count": sum(1 for value in t1_data["left_codes"] if value != "LFI"),
                "t1_has_left": int(len(t1_data["left_codes"]) >= 1),
                "t1_has_lfi_and_other_left": int(any(v == "LFI" for v in t1_data["left_codes"]) and any(v != "LFI" for v in t1_data["left_codes"])),
                "t1_left_codes": join_codes(t1_data["left_codes"]),
                "t1_left_labels": join_labels(t1_data["left_labels"]),
                "t2_left_count": len(t2_result_rows),
                "t2_lfi_count": sum(1 for value in t2_data["left_codes"] if value == "LFI"),
                "t2_non_lfi_left_count": sum(1 for value in t2_data["left_codes"] if value != "LFI"),
                "t2_has_left": int(len(t2_result_rows) >= 1),
                "t2_has_lfi_and_other_left": int(any(v == "LFI" for v in t2_data["left_codes"]) and any(v != "LFI" for v in t2_data["left_codes"])),
                "t2_single_left_list": int(len(t2_result_rows) == 1),
                "t2_multiple_left_lists": int(len(t2_result_rows) >= 2),
                "t2_left_codes": join_codes(t2_data["left_codes"]),
                "t2_left_labels": join_labels(t2_data["left_labels"]),
                "best_left_t2_label": best_left["libelle_liste_t2"] if best_left else "",
                "best_left_t2_nuance": best_left["nuance_t2"] if best_left else "",
                "best_left_t2_pct_exprimes": best_left["pct_exprimes_t2"] if best_left else "",
                "best_left_t2_gagnante": best_left["gagnante_t2"] if best_left else "",
                "best_left_t2_source_codes_t1": best_left["source_codes_t1"] if best_left else "",
                "best_left_t2_left_source_codes_t1": best_left["left_source_codes_t1"] if best_left else "",
                "surviving_left_label": surviving_left["libelle_liste_t2"] if surviving_left else "",
                "surviving_left_nuance": surviving_left["nuance_t2"] if surviving_left else "",
                "surviving_left_pct_exprimes": surviving_left["pct_exprimes_t2"] if surviving_left else "",
                "surviving_left_gagnante": surviving_left["gagnante_t2"] if surviving_left else "",
                "surviving_left_has_lfi_source": surviving_left["has_lfi_source"] if surviving_left else "0",
                "surviving_left_has_non_lfi_left_source": surviving_left["has_non_lfi_left_source"] if surviving_left else "0",
                "surviving_left_explicit_fusion_with_lfi": surviving_left["explicit_left_fusion"] if surviving_left else "0",
                "surviving_left_explicit_fusion_without_lfi": surviving_left["left_multi_source_without_lfi"] if surviving_left else "0",
                "surviving_left_source_codes_t1": surviving_left["source_codes_t1"] if surviving_left else "",
                "surviving_left_left_source_codes_t1": surviving_left["left_source_codes_t1"] if surviving_left else "",
            }
        )

    output_path = DERIVED / "explorer_left_lfi_communes.csv"
    with output_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(output[0].keys()))
        writer.writeheader()
        writer.writerows(output)

    print(output_path)


if __name__ == "__main__":
    main()
