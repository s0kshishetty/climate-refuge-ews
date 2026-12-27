"""Save raw IDMC responses. Parsing comes after we see the approved response format."""
import argparse, json, os
from . import config
from .http_cache import get_json


def load_env():
    path = config.ROOT / ".env"
    if path.exists():
        for line in path.read_text().splitlines():
            if "=" in line and not line.startswith("#"):
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip())


def fetch(kind):
    load_env()
    client_id, url = os.getenv("IDMC_CLIENT_ID"), os.getenv(f"IDMC_{kind.upper()}_URL")
    if not client_id or not url:
        raise SystemExit("IDMC access is not configured. See docs/idmc_access.md.")
    body = get_json(url, {"client_id": client_id}, source="idmc")
    out = config.RAW / "idmc" / f"{kind}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(body))
    print("Saved", out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("kind", choices=["gidd", "idu"])
    fetch(ap.parse_args().kind)
