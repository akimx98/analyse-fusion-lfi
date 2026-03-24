#!/usr/bin/env python3
import sys

from provision_metabase import MetabaseClient, get_database, get_tables_and_fields


COLLECTION_NAME = "Municipales 2026 - Concours critique"
COLLECTION_DESCRIPTION = (
    "Collection dediee a la question critique : peut-on considerer que l'alliance entre LFI et le reste de la gauche "
    "a nuit aux performances electorales de la gauche au second tour des municipales 2026 ?"
)
DASHBOARD_NAME = "Concours - Alliance LFI et reste de la gauche"
DASHBOARD_DESCRIPTION = (
    "Dashboard de travail pour le concours. Il combine plusieurs angles descriptifs : "
    "univers d'analyse, performances au second tour, conversion du potentiel de gauche du t1, "
    "structure des secondes tours, contexte 2020 et tableaux d'audit communal."
)
QUESTIONS_DIR = "bi/metabase/questions_contest"


def native_query_spec(name: str, sql_file: str, display: str, description: str, layout=None):
    return {
        "name": name,
        "kind": "native",
        "sql_file": sql_file,
        "display": display,
        "description": description,
        "layout": layout,
    }


def source_table_spec(name: str, table_name: str, description: str, layout=None):
    return {
        "name": name,
        "kind": "source-table",
        "table_name": table_name,
        "display": "table",
        "description": description,
        "layout": layout,
    }


QUESTION_SPECS = [
    native_query_spec(
        "Concours - KPI alliances explicites avec LFI",
        "01_kpi_explicit_with_lfi_n.sql",
        "scalar",
        "Nombre de communes ou une alliance explicite entre LFI et une autre composante de gauche a ete reconstruite entre les deux tours.",
        {"row": 0, "col": 0, "size_x": 4, "size_y": 3},
    ),
    native_query_spec(
        "Concours - KPI alliances explicites sans LFI",
        "02_kpi_explicit_without_lfi_n.sql",
        "scalar",
        "Nombre de communes ou une alliance explicite de gauche a ete reconstruite sans composante LFI.",
        {"row": 0, "col": 4, "size_x": 4, "size_y": 3},
    ),
    native_query_spec(
        "Concours - Comparaison des univers",
        "03_universe_comparison.sql",
        "table",
        "Comparaison des resultats selon trois univers : toutes les communes avec gauche au t2, communes avec une seule gauche au t2, et alliances explicites seulement.",
        {"row": 0, "col": 8, "size_x": 16, "size_y": 6},
    ),
    native_query_spec(
        "Concours - Metriques centrales alliances explicites",
        "04_explicit_core_metrics.sql",
        "table",
        "Tableau central du concours : score t2, taux de victoire, delta t1 -> t2 en points et en voix, et ratio de voix t2 / t1.",
        {"row": 6, "col": 0, "size_x": 12, "size_y": 6},
    ),
    native_query_spec(
        "Concours - Victoire selon majorite de gauche au t1",
        "05_explicit_t1_majority.sql",
        "table",
        "Lecture cle : comparer le taux de victoire quand la gauche etait deja majoritaire ou non au premier tour.",
        {"row": 6, "col": 12, "size_x": 12, "size_y": 6},
    ),
    native_query_spec(
        "Concours - Alliances explicites par taille de commune",
        "06_explicit_by_population.sql",
        "table",
        "Coupe par taille de commune pour tester si les groupes vivent dans des contextes urbains comparables.",
        {"row": 12, "col": 0, "size_x": 12, "size_y": 6},
    ),
    native_query_spec(
        "Concours - Alliances explicites par force initiale de gauche",
        "07_explicit_by_t1_strength.sql",
        "table",
        "Coupe par niveau de gauche au premier tour pour distinguer potentiel electoral initial et performance finale.",
        {"row": 12, "col": 12, "size_x": 12, "size_y": 6},
    ),
    native_query_spec(
        "Concours - Structure des configurations explicites",
        "08_explicit_structure.sql",
        "table",
        "Nombre de listes au second tour, variation de participation, fragmentation de la gauche au t1 et presence d'une tete de liste sortante.",
        {"row": 18, "col": 0, "size_x": 12, "size_y": 6},
    ),
    native_query_spec(
        "Concours - Point de repere 2020",
        "09_explicit_2020_matched.sql",
        "table",
        "Sous-echantillon des communes explicites qui disposent d'un second tour 2020 observable. Sert a replacer 2026 dans une trajectoire plus longue.",
        {"row": 18, "col": 12, "size_x": 12, "size_y": 6},
    ),
    native_query_spec(
        "Concours - Support commun entre groupes",
        "10_explicit_common_support.sql",
        "table",
        "Resume d'un support commun coarse entre groupes selon la taille de ville, la force de gauche au t1 et la fragmentation initiale.",
        {"row": 24, "col": 0, "size_x": 12, "size_y": 5},
    ),
    native_query_spec(
        "Concours - Resultats selon la configuration du second tour",
        "13_explicit_outcomes_by_second_round_type.sql",
        "table",
        "Permet de distinguer les duels des seconds tours a trois listes ou plus. Lecture utile pour comprendre si le signal de victoire vient d'une configuration particuliere.",
        {"row": 24, "col": 12, "size_x": 12, "size_y": 5},
    ),
    native_query_spec(
        "Concours - Audit des communes explicites",
        "11_explicit_communes_audit.sql",
        "table",
        "Liste complete des communes d'alliances explicites, avec indicateurs de lecture pour auditer les cas un par un.",
        {"row": 29, "col": 0, "size_x": 24, "size_y": 10},
    ),
    native_query_spec(
        "Concours - Gauche majoritaire au t1 mais battue au t2",
        "12_left_majority_losses.sql",
        "table",
        "Cas les plus sensibles politiquement : la gauche etait majoritaire au t1 mais la liste retenue ne gagne pas au t2.",
        {"row": 39, "col": 0, "size_x": 24, "size_y": 8},
    ),
    source_table_spec(
        "Explorer - Concours communes",
        "mart_left_lfi_contest_communes",
        "Question source-table sur le mart principal du concours. Permet de filtrer sans SQL tous les indicateurs utiles a la discussion critique.",
        {"row": 47, "col": 0, "size_x": 24, "size_y": 12},
    ),
    source_table_spec(
        "Explorer - Contexte gauche 2020",
        "mart_2020_left_context_communes",
        "Question source-table sur le contexte communal 2020, utile pour auditer les comparaisons historiques.",
    ),
]


MANAGED_QUESTION_NAMES = {spec["name"] for spec in QUESTION_SPECS}


def load_sql(sql_file: str) -> str:
    path = QUESTIONS_DIR + "/" + sql_file
    with open(path, "r", encoding="utf-8") as handle:
        return handle.read().strip()


def ensure_collection(client: MetabaseClient):
    collections = client.request("GET", "/api/collection")
    for collection in collections:
        if collection["name"] == COLLECTION_NAME:
            return collection["id"]
    created = client.request(
        "POST",
        "/api/collection",
        {"name": COLLECTION_NAME, "description": COLLECTION_DESCRIPTION},
    )
    return created["id"]


def cleanup_managed_content(client: MetabaseClient, collection_id: int):
    dashboards = client.request("GET", "/api/dashboard")
    for dashboard in dashboards:
        if dashboard.get("collection_id") == collection_id and dashboard["name"] == DASHBOARD_NAME:
            client.request("DELETE", f"/api/dashboard/{dashboard['id']}")
            print(f"metabase: deleted existing dashboard '{DASHBOARD_NAME}'", flush=True)

    cards = client.request("GET", "/api/card?f=all")
    for card in cards:
        if card.get("collection_id") == collection_id and card["name"] in MANAGED_QUESTION_NAMES:
            client.request("DELETE", f"/api/card/{card['id']}")
            print(f"metabase: deleted existing card '{card['name']}'", flush=True)


def create_dashboard(client: MetabaseClient, collection_id: int):
    created = client.request(
        "POST",
        "/api/dashboard",
        {
            "name": DASHBOARD_NAME,
            "description": DASHBOARD_DESCRIPTION,
            "collection_id": collection_id,
        },
    )
    print(f"metabase: created dashboard '{DASHBOARD_NAME}'", flush=True)
    return created["id"]


def build_dataset_query(spec, database_id: int, table_map):
    if spec["kind"] == "native":
        return {
            "type": "native",
            "native": {"query": load_sql(spec["sql_file"])},
            "database": database_id,
        }
    table_id = table_map[spec["table_name"]]["id"]
    return {
        "type": "query",
        "query": {"source-table": table_id},
        "database": database_id,
    }


def create_cards(client: MetabaseClient, database_id: int, collection_id: int, dashboard_id: int, table_map):
    created_cards = []
    for spec in QUESTION_SPECS:
        payload = {
            "name": spec["name"],
            "display": spec["display"],
            "description": spec["description"],
            "visualization_settings": {},
            "dataset_query": build_dataset_query(spec, database_id, table_map),
            "collection_id": collection_id,
        }
        if spec.get("layout"):
            payload["dashboard_id"] = dashboard_id
        card = client.request("POST", "/api/card", payload)
        created_cards.append(card)
        print(f"metabase: created card '{spec['name']}'", flush=True)
    return created_cards


def layout_dashboard(client: MetabaseClient, dashboard_id: int, cards):
    dashboard = client.request("GET", f"/api/dashboard/{dashboard_id}")
    dashcard_by_card_id = {
        dashcard.get("card_id"): dashcard
        for dashcard in dashboard.get("dashcards", [])
        if dashcard.get("card_id") is not None
    }
    desired = []
    for spec in QUESTION_SPECS:
        layout = spec.get("layout")
        if not layout:
            continue
        card = next(card for card in cards if card["name"] == spec["name"])
        dashcard = dashcard_by_card_id.get(card["id"])
        if not dashcard:
            raise RuntimeError(f"Dashcard introuvable pour la carte '{card['name']}'")
        desired.append(
            {
                "id": dashcard["id"],
                "card_id": dashcard["card_id"],
                "row": layout["row"],
                "col": layout["col"],
                "size_x": layout["size_x"],
                "size_y": layout["size_y"],
                "parameter_mappings": [],
                "series": [],
                "inline_parameters": [],
            }
        )
    client.request("PUT", f"/api/dashboard/{dashboard_id}/cards", {"cards": desired})
    print(f"metabase: dashboard layout updated ({len(desired)} cards)", flush=True)


def summarize(cards, collection_id: int, dashboard_id: int):
    print("metabase: contest done", flush=True)
    print(f"collection_id: {collection_id}")
    print(f"dashboard_id: {dashboard_id}")
    print(f"cards_created: {len(cards)}")


def main():
    client = MetabaseClient()
    database = get_database(client)
    table_map = get_tables_and_fields(client, database["id"])

    collection_id = ensure_collection(client)
    cleanup_managed_content(client, collection_id)
    dashboard_id = create_dashboard(client, collection_id)
    cards = create_cards(client, database["id"], collection_id, dashboard_id, table_map)
    layout_dashboard(client, dashboard_id, cards)
    summarize(cards, collection_id, dashboard_id)


if __name__ == "__main__":
    if len(sys.argv) > 1:
        raise SystemExit("Usage: python3 scripts/provision_metabase_contest.py")
    main()
