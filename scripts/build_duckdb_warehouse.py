#!/usr/bin/env python3
from pathlib import Path
import sqlite3

import duckdb

from prepare_warehouse_sources import PREPARED, ROOT, prepare_all


WAREHOUSE_DIR = ROOT / "warehouse"
DB_PATH = WAREHOUSE_DIR / "municipales.duckdb"
SQL_ROOT = WAREHOUSE_DIR / "sql"
MARTS_DIR = ROOT / "data" / "marts"
DERIVED_DIR = ROOT / "data" / "derived"
METABASE_SQLITE_PATH = WAREHOUSE_DIR / "metabase_marts.sqlite"


def ensure_dir(path: Path):
    path.mkdir(parents=True, exist_ok=True)


def load_prepared_tables(con):
    con.execute("create schema if not exists prepared")
    for path in sorted(PREPARED.rglob("*.csv")):
        table_name = path.stem
        con.execute(f"drop table if exists prepared.{table_name}")
        con.execute(
            f"""
            create table prepared.{table_name} as
            select * from read_csv_auto(?, header=true, all_varchar=true)
            """,
            [str(path)],
        )


def run_sql_models(con):
    for folder in ["staging", "intermediate", "marts"]:
        for path in sorted((SQL_ROOT / folder).glob("*.sql")):
            sql = path.read_text(encoding="utf-8")
            con.execute(sql)


def run_quality_checks(con):
    checks = [
        (
            "unicite mart_communes",
            """
            select count(*) as n
            from (
              select code_commune
              from marts.mart_communes
              group by 1
              having count(*) > 1
            )
            """,
        ),
        (
            "unicite mart_2026_listes_t1",
            """
            select count(*) as n
            from (
              select code_commune, panneau
              from marts.mart_2026_listes_t1
              group by 1, 2
              having count(*) > 1
            )
            """,
        ),
        (
            "unicite mart_2026_listes_t2",
            """
            select count(*) as n
            from (
              select code_commune, panneau_t2
              from marts.mart_2026_listes_t2
              where panneau_t2 is not null
              group by 1, 2
              having count(*) > 1
            )
            """,
        ),
        (
            "doublons mart_left_lfi_communes_t2",
            """
            select count(*) as n
            from (
              select code_commune
              from marts.mart_left_lfi_communes_t2
              group by 1
              having count(*) > 1
            )
            """,
        ),
    ]
    for label, query in checks:
        value = con.execute(query).fetchone()[0]
        if value != 0:
            raise RuntimeError(f"Echec controle qualite: {label} ({value})")


def export_marts(con):
    ensure_dir(MARTS_DIR)
    mart_tables = con.execute(
        """
        select table_name
        from information_schema.tables
        where table_schema = 'marts'
        order by table_name
        """
    ).fetchall()
    for (table_name,) in mart_tables:
        output = MARTS_DIR / f"{table_name}.csv"
        con.execute(
            f"COPY marts.{table_name} TO ? (HEADER, DELIMITER ',')",
            [str(output)],
        )


def export_compatibility_outputs(con):
    ensure_dir(DERIVED_DIR)
    exports = {
        "marts.mart_left_lfi_listes_t2": DERIVED_DIR / "analysis_left_t2_listes.csv",
        "marts.mart_left_lfi_communes_t2": DERIVED_DIR / "analysis_left_t2_best_commune.csv",
        "marts.mart_left_lfi_explorer_communes": DERIVED_DIR / "explorer_left_lfi_communes.csv",
    }
    for relation, output in exports.items():
        con.execute(f"COPY {relation} TO ? (HEADER, DELIMITER ',')", [str(output)])


def sqlite_type(duckdb_type: str) -> str:
    dtype = duckdb_type.upper()
    if "INT" in dtype or dtype == "BOOLEAN":
        return "INTEGER"
    if any(token in dtype for token in ["DOUBLE", "FLOAT", "REAL", "DECIMAL"]):
        return "REAL"
    return "TEXT"


def export_metabase_sqlite(con):
    if METABASE_SQLITE_PATH.exists():
        METABASE_SQLITE_PATH.unlink()

    sqlite_con = sqlite3.connect(METABASE_SQLITE_PATH)
    sqlite_cur = sqlite_con.cursor()

    mart_tables = con.execute(
        """
        select table_name
        from information_schema.tables
        where table_schema = 'marts'
        order by table_name
        """
    ).fetchall()

    for (table_name,) in mart_tables:
        description = con.execute(f"describe select * from marts.{table_name}").fetchall()
        column_names = [row[0] for row in description]
        column_defs = ", ".join(f'"{row[0]}" {sqlite_type(row[1])}' for row in description)

        sqlite_cur.execute(f'drop table if exists "{table_name}"')
        sqlite_cur.execute(f'create table "{table_name}" ({column_defs})')

        cursor = con.execute(f"select * from marts.{table_name}")
        placeholders = ", ".join(["?"] * len(column_names))
        while True:
            batch = cursor.fetchmany(5000)
            if not batch:
                break
            sqlite_cur.executemany(f'insert into "{table_name}" values ({placeholders})', batch)

        for index_column in ["code_commune", "code_departement", "broad_lfi_group", "alliance_group"]:
            if index_column in column_names:
                sqlite_cur.execute(
                    f'create index "idx_{table_name}_{index_column}" on "{table_name}" ("{index_column}")'
                )

    sqlite_con.commit()
    sqlite_con.close()


def print_summary(con):
    queries = {
        "prepared tables": "select count(*) from information_schema.tables where table_schema = 'prepared'",
        "staging tables": "select count(*) from information_schema.tables where table_schema = 'staging'",
        "intermediate tables": "select count(*) from information_schema.tables where table_schema = 'intermediate'",
        "mart tables": "select count(*) from information_schema.tables where table_schema = 'marts'",
        "communes in mart_communes": "select count(*) from marts.mart_communes",
        "left t2 lists": "select count(*) from marts.mart_left_lfi_listes_t2",
        "left t2 communes": "select count(*) from marts.mart_left_lfi_communes_t2",
    }
    for label, query in queries.items():
        value = con.execute(query).fetchone()[0]
        print(f"{label}: {value}")


def main():
    ensure_dir(WAREHOUSE_DIR)
    print("warehouse: prepare sources", flush=True)
    prepare_all()

    con = duckdb.connect(str(DB_PATH))
    con.execute("PRAGMA enable_progress_bar=false")

    print("warehouse: load prepared tables", flush=True)
    load_prepared_tables(con)
    print("warehouse: run sql models", flush=True)
    run_sql_models(con)
    print("warehouse: quality checks", flush=True)
    run_quality_checks(con)
    print("warehouse: export marts", flush=True)
    export_marts(con)
    print("warehouse: export sqlite mirror for metabase", flush=True)
    export_metabase_sqlite(con)
    print("warehouse: export compatibility outputs", flush=True)
    export_compatibility_outputs(con)
    print("warehouse: summary", flush=True)
    print_summary(con)
    print(DB_PATH)
    print(METABASE_SQLITE_PATH)
    con.close()


if __name__ == "__main__":
    main()
