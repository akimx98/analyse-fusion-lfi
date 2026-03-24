#!/usr/bin/env python3
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def load_dotenv(path: Path):
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        os.environ.setdefault(key, value)


def load_env():
    load_dotenv(ROOT / ".env.local")
    load_dotenv(ROOT / ".metabase.env")

    base_url = os.environ.get("METABASE_BASE_URL", "http://localhost:3000").rstrip("/")
    api_key = os.environ.get("METABASE_API_KEY", "").strip()
    if not api_key:
        raise SystemExit(
            "METABASE_API_KEY manquant. Cree une cle API admin dans Metabase et mets-la dans .env.local ou exporte-la."
        )
    return base_url, api_key


def request_json(method: str, path: str, payload=None):
    base_url, api_key = load_env()
    url = f"{base_url}{path}"
    data = None
    headers = {
        "Content-Type": "application/json",
        "X-API-Key": api_key,
    }
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            raw = response.read().decode("utf-8")
            return json.loads(raw) if raw else None
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise SystemExit(f"Metabase API error {exc.code} {exc.reason}: {body}") from exc


def command_ping():
    base_url, _ = load_env()
    health_url = f"{base_url}/api/health"
    with urllib.request.urlopen(health_url, timeout=30) as response:
        print(response.read().decode("utf-8"))


def command_me():
    print(json.dumps(request_json("GET", "/api/user/current"), ensure_ascii=False, indent=2))


def command_databases():
    data = request_json("GET", "/api/database")
    print(json.dumps(data, ensure_ascii=False, indent=2))


def command_collections():
    data = request_json("GET", "/api/collection")
    print(json.dumps(data, ensure_ascii=False, indent=2))


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python3 scripts/metabase_api.py [ping|me|databases|collections]")
    command = sys.argv[1]
    if command == "ping":
        command_ping()
    elif command == "me":
        command_me()
    elif command == "databases":
        command_databases()
    elif command == "collections":
        command_collections()
    else:
        raise SystemExit(f"Commande inconnue: {command}")


if __name__ == "__main__":
    main()

