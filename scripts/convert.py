import re
import sys
from pathlib import Path

import stats
from readme import write_readme

CHANNEL_URL = "/channel/"
CHANNEL_ID_PATTERN = re.compile(r"UC[0-9A-Za-z_-]{22}")

LISTS = ("blocklist", "warnlist")
STATS_PATH = Path("api/stats.json")


def read_entries(path):
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        entry = line.strip()

        if entry and not entry.startswith("!"):
            yield entry


def build_urls(path):
    urls = []

    for entry in dict.fromkeys(read_entries(path)):
        if CHANNEL_ID_PATTERN.fullmatch(entry):
            urls.append(CHANNEL_URL + entry)
        else:
            print(f"Skipped invalid entry in {path.name}: {entry!r}", file=sys.stderr)

    return urls


def write_urls(path, urls):
    path.write_text("\n".join(urls) + "\n", encoding="utf-8")


def process_list(name, source_dir, output_dir):
    id_path = source_dir / f"aislist_{name}_channelids.txt"
    handle_path = source_dir / f"aislist_{name}.txt"
    output_path = output_dir / f"{name}_urls.txt"

    previous = stats.read_previous_urls(output_path)
    urls = build_urls(id_path)

    if not urls:
        sys.exit(f"No channel IDs found in {id_path.name}")

    write_urls(output_path, urls)
    print(f"{output_path.name}: {len(urls)} URLs")

    return {
        "channels": len(urls),
        "source_entries": stats.count_entries(handle_path),
        **stats.compare(previous, urls),
        "source_last_modified": stats.read_last_modified(id_path),
        "file": output_path.as_posix(),
    }


def main():
    if len(sys.argv) != 4:
        sys.exit("Usage: convert.py <source_dir> <output_dir> <source_commit>")

    source_dir = Path(sys.argv[1])
    output_dir = Path(sys.argv[2])
    output_dir.mkdir(parents=True, exist_ok=True)

    lists = {name: process_list(name, source_dir, output_dir) for name in LISTS}
    write_readme(stats.save_stats(STATS_PATH, lists, sys.argv[3]))


if __name__ == "__main__":
    main()
