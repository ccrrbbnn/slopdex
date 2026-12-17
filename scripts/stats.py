import json
from datetime import datetime, timezone

HISTORY_LIMIT = 720
LAST_MODIFIED_PREFIX = "! Last Modified:"


def read_previous_urls(path):
    if not path.exists():
        return None

    text = path.read_text(encoding="utf-8").replace("https://www.youtube.com", "")
    return set(text.split())


def read_last_modified(path):
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        if line.startswith(LAST_MODIFIED_PREFIX):
            return line.removeprefix(LAST_MODIFIED_PREFIX).strip()

    return None


def count_entries(path):
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    return len({line.strip() for line in lines if line.strip() and not line.startswith("!")})


def compare(previous, current):
    if previous is None:
        return {"added": 0, "removed": 0}

    current = set(current)
    return {"added": len(current - previous), "removed": len(previous - current)}


def load_stats(path):
    if not path.exists():
        return {}

    return json.loads(path.read_text(encoding="utf-8"))


def save_stats(path, lists, commit):
    previous = load_stats(path)
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    totals = {
        key: sum(item[key] for item in lists.values())
        for key in ("channels", "source_entries", "added", "removed")
    }
    changed = bool(totals["added"] or totals["removed"])

    run = {"time": now, **totals}
    history = [run, *previous.get("history", [])][:HISTORY_LIMIT]

    stats = {
        "last_run": now,
        "last_change": now if changed or not previous else previous.get("last_change"),
        "total_runs": previous.get("total_runs", 0) + 1,
        "tracking_since": previous.get("tracking_since", now),
        "source": {"repository": "override92/aislist", "commit": commit},
        "totals": totals,
        "lists": lists,
        "history": history,
    }

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(stats, indent=2) + "\n", encoding="utf-8")

    return stats
