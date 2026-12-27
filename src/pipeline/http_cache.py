"""GET JSON once, then reuse the saved copy."""
import hashlib, json, time
from datetime import datetime, timezone
import requests
from . import config

SECRET = {"client_id"}


def get_json(url, params=None, source="misc", refresh=False, pause=1.0, retries=4):
    params = params or {}
    public = {k: v for k, v in params.items() if k not in SECRET}  # never write keys to disk
    key = hashlib.sha256(json.dumps([url, public], sort_keys=True).encode()).hexdigest()[:24]
    path = config.CACHE / source / f"{key}.json"
    if path.exists() and not refresh:
        return json.loads(path.read_text(encoding="utf-8"))["body"]
    for attempt in range(retries):
        try:
            r = requests.get(url, params=params, timeout=120)
        except requests.RequestException as err:
            problem = type(err).__name__  # the full message could contain the key
        else:
            if r.ok:
                body = r.json()
                path.parent.mkdir(parents=True, exist_ok=True)
                meta = {"url": url, "params": public, "fetched_at": datetime.now(timezone.utc).isoformat()}
                path.write_text(json.dumps({**meta, "body": body}), encoding="utf-8")
                time.sleep(pause)
                return body
            problem = f"HTTP {r.status_code}"
            if r.status_code < 500 and r.status_code != 429:
                break
        time.sleep(2 ** attempt * 2)
    raise RuntimeError(f"Request failed ({problem}): {url}")
