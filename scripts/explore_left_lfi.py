#!/usr/bin/env python3
import argparse
import csv
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PRIMARY_DATASET = ROOT / "data" / "marts" / "mart_left_lfi_explorer_communes.csv"
FALLBACK_DATASET = ROOT / "data" / "derived" / "explorer_left_lfi_communes.csv"

DEFAULT_COLUMNS = [
    "code_commune",
    "libelle_commune",
    "t1_left_count",
    "t1_lfi_count",
    "t1_non_lfi_left_count",
    "t2_left_count",
    "t2_lfi_count",
    "best_left_t2_label",
    "best_left_t2_nuance",
    "best_left_t2_pct_exprimes",
    "surviving_left_label",
    "surviving_left_source_codes_t1",
]


PRESETS = {
    "left_t1": lambda row: int(row["t1_has_left"]) == 1,
    "left_plus_lfi_t1": lambda row: int(row["t1_has_lfi_and_other_left"]) == 1,
    "single_left_t2": lambda row: int(row["t2_single_left_list"]) == 1,
    "single_left_t2_with_lfi_source": lambda row: int(row["t2_single_left_list"]) == 1 and int(row["surviving_left_has_lfi_source"]) == 1,
    "single_left_t2_without_lfi_source": lambda row: int(row["t2_single_left_list"]) == 1 and int(row["surviving_left_has_lfi_source"]) == 0,
    "single_left_after_explicit_fusion_with_lfi": lambda row: int(row["t2_single_left_list"]) == 1 and int(row["surviving_left_explicit_fusion_with_lfi"]) == 1,
    "single_left_after_explicit_fusion_without_lfi": lambda row: int(row["t2_single_left_list"]) == 1 and int(row["surviving_left_explicit_fusion_without_lfi"]) == 1,
    "multiple_left_t2": lambda row: int(row["t2_multiple_left_lists"]) == 1,
    "multiple_left_t2_with_lfi": lambda row: int(row["t2_multiple_left_lists"]) == 1 and int(row["t2_has_lfi_and_other_left"]) == 1,
    "multiple_left_t2_without_lfi": lambda row: int(row["t2_multiple_left_lists"]) == 1 and int(row["t2_lfi_count"]) == 0,
}


def read_rows():
    dataset = PRIMARY_DATASET if PRIMARY_DATASET.exists() else FALLBACK_DATASET
    with dataset.open("r", encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def format_table(rows, columns):
    widths = {col: max(len(col), max((len(str(row.get(col, ""))) for row in rows), default=0)) for col in columns}
    header = " | ".join(col.ljust(widths[col]) for col in columns)
    sep = "-+-".join("-" * widths[col] for col in columns)
    lines = [header, sep]
    for row in rows:
        lines.append(" | ".join(str(row.get(col, "")).ljust(widths[col]) for col in columns))
    return "\n".join(lines)


def command_summary(rows):
    dataset = PRIMARY_DATASET if PRIMARY_DATASET.exists() else FALLBACK_DATASET
    print(f"dataset: {dataset}")
    print(f"n_communes: {len(rows)}")
    for name, fn in PRESETS.items():
        count = sum(1 for row in rows if fn(row))
        print(f"{name}: {count}")


def matches_all(row, preset_names):
    return all(PRESETS[name](row) for name in preset_names)


def command_show(rows, args):
    filtered = [row for row in rows if matches_all(row, args.presets)]
    columns = args.columns.split(",") if args.columns else DEFAULT_COLUMNS
    if args.sort:
        filtered.sort(key=lambda row: row.get(args.sort, ""))
    if args.limit:
        filtered = filtered[: args.limit]
    print(f"presets: {', '.join(args.presets)}")
    print(f"n_rows: {len(filtered)}")
    print()
    print(format_table(filtered, columns))


def command_export(rows, args):
    filtered = [row for row in rows if matches_all(row, args.presets)]
    output_path = Path(args.out)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8", newline="") as handle:
        if filtered:
            writer = csv.DictWriter(handle, fieldnames=list(filtered[0].keys()))
            writer.writeheader()
            writer.writerows(filtered)
    print(output_path)


def build_parser():
    parser = argparse.ArgumentParser(description="Explorateur simple des configurations gauche/LFI entre les deux tours.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    subparsers.add_parser("summary", help="Affiche les effectifs des presets.")

    parser_show = subparsers.add_parser("show", help="Affiche les lignes d'un preset.")
    parser_show.add_argument("presets", nargs="+", choices=sorted(PRESETS))
    parser_show.add_argument("--limit", type=int, default=30)
    parser_show.add_argument("--columns", type=str, default="")
    parser_show.add_argument("--sort", type=str, default="libelle_commune")

    parser_export = subparsers.add_parser("export", help="Exporte les lignes d'un preset vers un CSV.")
    parser_export.add_argument("presets", nargs="+", choices=sorted(PRESETS))
    parser_export.add_argument("--out", required=True)

    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()
    rows = read_rows()

    if args.command == "summary":
        command_summary(rows)
    elif args.command == "show":
        command_show(rows, args)
    elif args.command == "export":
        command_export(rows, args)


if __name__ == "__main__":
    main()
