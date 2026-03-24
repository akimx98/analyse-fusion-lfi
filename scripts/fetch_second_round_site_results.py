#!/usr/bin/env python3
import csv
import json
import re
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from html.parser import HTMLParser
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
RAW_2026 = ROOT / "data" / "raw" / "elections_2026"
DERIVED = ROOT / "data" / "derived"
REFERENTIAL_URL = "https://www.resultats-elections.interieur.gouv.fr/municipales2026/referentiel-champ-recherche.js"
BASE_URL = "https://www.resultats-elections.interieur.gouv.fr/municipales2026/"
USER_AGENT = "Mozilla/5.0 (compatible; municipales2026-data-fetch/1.0)"
MAX_WORKERS = 8


class CommunePageParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tables = []
        self.current_table = None
        self.current_row = None
        self.current_cell = None
        self.in_caption = False
        self.current_caption = []
        self.current_link = None
        self.h5_text = []
        self.in_h5 = False

    def handle_starttag(self, tag, attrs):
        if tag == "table":
            self.current_table = {"caption": "", "rows": []}
        elif tag == "caption" and self.current_table is not None:
            self.in_caption = True
            self.current_caption = []
        elif tag == "tr" and self.current_table is not None:
            self.current_row = []
        elif tag in {"td", "th"} and self.current_row is not None:
            self.current_cell = []
        elif tag == "a" and self.current_cell is not None:
            attrs_dict = dict(attrs)
            self.current_link = attrs_dict.get("href", "")
        elif tag == "h5":
            self.in_h5 = True
            self.h5_text = []

    def handle_endtag(self, tag):
        if tag == "caption" and self.current_table is not None:
            self.in_caption = False
            self.current_table["caption"] = clean_text("".join(self.current_caption))
        elif tag in {"td", "th"} and self.current_row is not None and self.current_cell is not None:
            cell_text = clean_text("".join(self.current_cell))
            self.current_row.append({"text": cell_text, "href": self.current_link or ""})
            self.current_cell = None
            self.current_link = None
        elif tag == "tr" and self.current_table is not None and self.current_row is not None:
            if self.current_row:
                self.current_table["rows"].append(self.current_row)
            self.current_row = None
        elif tag == "table" and self.current_table is not None:
            self.tables.append(self.current_table)
            self.current_table = None
        elif tag == "h5" and self.in_h5:
            self.in_h5 = False
            self.h5_text = [clean_text("".join(self.h5_text))]

    def handle_data(self, data):
        if self.in_caption:
            self.current_caption.append(data)
        elif self.current_cell is not None:
            self.current_cell.append(data)
        elif self.in_h5:
            self.h5_text.append(data)


def clean_text(value):
    value = value.replace("\u202f", " ").replace("\xa0", " ")
    value = re.sub(r"\s+", " ", value)
    return value.strip()


def ensure_dir(path: Path):
    path.mkdir(parents=True, exist_ok=True)


def fetch_text(url: str) -> str:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=60) as response:
        return response.read().decode("utf-8")


def parse_referential(js_text: str):
    def extract_array(start_marker: str, end_marker: str):
        start = js_text.find(start_marker)
        end = js_text.find(end_marker)
        if start == -1 or end == -1 or end <= start:
            raise RuntimeError(f"Impossible de parser le bloc {start_marker!r}.")
        block = js_text[start + len(start_marker):end].strip()
        block = re.sub(r";\s*$", "", block)
        return json.loads(block)

    communes = extract_array("const communes = ", "const arrondissements = ")
    arrondissements = extract_array("const arrondissements = ", "const regions = ")
    merged = {}
    for item in communes + arrondissements:
        merged[item["code"]] = item
    return merged


def load_target_codes():
    targets = {}
    for path, scope in [
        (RAW_2026 / "municipales_2026_candidatures_t2.csv", "municipales"),
        (RAW_2026 / "plm_2026_candidatures_t2.csv", "plm"),
    ]:
        with path.open("r", encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle, delimiter=";")
            for row in reader:
                code = (row.get("Code circonscription") or "").strip()
                if not code:
                    continue
                targets.setdefault(
                    code,
                    {
                        "code": code,
                        "libelle": (row.get("Circonscription") or "").strip(),
                        "scope": scope,
                    },
                )
    return targets


def normalize_caption(value: str) -> str:
    return clean_text(value).lower().replace("1er", "1 er").replace("2d", "2 d")


def parse_mentions_table(rows):
    out = {}
    for row in rows:
        cells = [cell["text"] for cell in row]
        if len(cells) < 4:
            continue
        key = cells[0].lower()
        if key == "inscrits":
            out["inscrits"] = cells[1]
        elif key == "abstentions":
            out["abstentions"] = cells[1]
            out["pct_abstentions_inscrits"] = cells[2]
        elif key == "votants":
            out["votants"] = cells[1]
            out["pct_votants_inscrits"] = cells[2]
        elif key == "blancs":
            out["blancs"] = cells[1]
            out["pct_blancs_inscrits"] = cells[2]
            out["pct_blancs_votants"] = cells[3]
        elif key == "nuls":
            out["nuls"] = cells[1]
            out["pct_nuls_inscrits"] = cells[2]
            out["pct_nuls_votants"] = cells[3]
        elif key == "exprimés":
            out["exprimes"] = cells[1]
            out["pct_exprimes_inscrits"] = cells[2]
            out["pct_exprimes_votants"] = cells[3]
    return out


def parse_results_table(rows):
    result_rows = []
    for row in rows:
        cells = row
        if len(cells) < 6:
            continue
        texts = [cell["text"] for cell in cells]
        if texts[0].lower().startswith("liste des candidatures"):
            continue
        result_rows.append(
            {
                "libelle_liste": texts[0],
                "rappel_candidature_relative_url": cells[0]["href"],
                "conduite_par": texts[1] if len(texts) > 1 else "",
                "nuance": texts[2] if len(texts) > 2 else "",
                "voix": texts[3] if len(texts) > 3 else "",
                "pct_inscrits": texts[4] if len(texts) > 4 else "",
                "pct_exprimes": texts[5] if len(texts) > 5 else "",
                "sieges_cm": texts[6] if len(texts) > 6 else "",
                "sieges_cc": texts[7] if len(texts) > 7 else "",
            }
        )
    return result_rows


def parse_commune_page(code, meta, html):
    parser = CommunePageParser()
    parser.feed(html)
    tables = parser.tables

    results_t2 = None
    mentions_t2 = None

    for table in tables:
        caption = normalize_caption(table["caption"])
        if "résultats" in caption and "2 d tour" in caption and "rappel" not in caption:
            results_t2 = parse_results_table(table["rows"])
        elif "mentions 2 d tour" in caption:
            mentions_t2 = parse_mentions_table(table["rows"])

    if not results_t2 or not mentions_t2:
        return [], None

    commune_row = {
        "code_commune": code,
        "libelle_commune": meta["libelle"],
        "scope": meta["scope"],
        "source_relative_url": meta["url"] + "index.html",
        "source_url": BASE_URL + meta["url"] + "index.html",
        **mentions_t2,
    }

    list_rows = []
    for index, row in enumerate(results_t2, start=1):
        list_rows.append(
            {
                "code_commune": code,
                "libelle_commune": meta["libelle"],
                "scope": meta["scope"],
                "source_url": BASE_URL + meta["url"] + "index.html",
                "rang_liste": index,
                **row,
            }
        )
    return list_rows, commune_row


def write_csv(path: Path, rows):
    ensure_dir(path.parent)
    if not rows:
        return
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def fetch_and_parse_target(code, meta, html_dir: Path):
    url = BASE_URL + meta["url"] + "index.html"
    html = fetch_text(url)
    html_path = html_dir / f"{code}.html"
    html_path.write_text(html, encoding="utf-8")
    return parse_commune_page(code, meta, html)


def main():
    ensure_dir(RAW_2026)
    ensure_dir(DERIVED)
    html_dir = RAW_2026 / "site_pages_t2"
    ensure_dir(html_dir)

    referential_js = fetch_text(REFERENTIAL_URL)
    (RAW_2026 / "site_referentiel_champ_recherche.js").write_text(referential_js, encoding="utf-8")
    referential = parse_referential(referential_js)
    targets = load_target_codes()

    missing = sorted(code for code in targets if code not in referential)
    unresolved_path = DERIVED / "site_resultats_t2_codes_non_resolus.csv"
    if missing:
        write_csv(
            unresolved_path,
            [{"code": code, "scope": targets[code]["scope"], "libelle": targets[code]["libelle"]} for code in missing],
        )
    resolved_codes = [code for code in sorted(targets) if code in referential]

    list_rows = []
    commune_rows = []

    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        futures = {
            executor.submit(fetch_and_parse_target, code, {**targets[code], **referential[code]}, html_dir): code
            for code in resolved_codes
        }
        for future in as_completed(futures):
            rows_t2, commune_t2 = future.result()
            list_rows.extend(rows_t2)
            if commune_t2:
                commune_rows.append(commune_t2)

    list_rows.sort(key=lambda row: (row["code_commune"], row["rang_liste"]))
    commune_rows.sort(key=lambda row: row["code_commune"])

    write_csv(DERIVED / "site_resultats_t2_par_liste.csv", list_rows)
    write_csv(DERIVED / "site_mentions_t2_par_commune.csv", commune_rows)


if __name__ == "__main__":
    main()
