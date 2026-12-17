from datetime import datetime
from pathlib import Path

README_PATH = Path("README.md")
RECENT_RUNS = 10

TEMPLATE = """## Stats

**{channels:,} channels indexed**

| List | Indexed | In AiSList | Added | Removed | Source updated |
| --- | ---: | ---: | ---: | ---: | --- |
{list_rows}

| | |
| --- | --- |
| Last run | {last_run} |
| Last change | {last_change} |
| Total runs | {total_runs:,} |
| Tracking since | {tracking_since} |
| Source commit | [`{short_commit}`](https://github.com/override92/aislist/commit/{commit}) |

## Recent runs

| Time | Channels | Added | Removed |
| --- | ---: | ---: | ---: |
{run_rows}
"""


def format_date(value):
    return datetime.fromisoformat(value[:10]).strftime("%d/%m/%Y")


def format_time(value):
    moment = datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ")
    return moment.strftime("%d/%m/%Y %I:%M %p")


def write_readme(stats):
    list_rows = "\n".join(
        f"| {name.title()} | {item['channels']:,} | {item['source_entries']:,} "
        f"| {item['added']:,} | {item['removed']:,} | {format_date(item['source_last_modified'])} |"
        for name, item in stats["lists"].items()
    )
    run_rows = "\n".join(
        f"| {format_time(run['time'])} | {run['channels']:,} | {run['added']:,} | {run['removed']:,} |"
        for run in stats["history"][:RECENT_RUNS]
    )
    commit = stats["source"]["commit"]

    content = TEMPLATE.format(
        channels=stats["totals"]["channels"],
        list_rows=list_rows,
        run_rows=run_rows,
        last_run=format_time(stats["last_run"]),
        last_change=format_time(stats["last_change"]),
        total_runs=stats["total_runs"],
        tracking_since=format_time(stats["tracking_since"]),
        commit=commit,
        short_commit=commit[:7],
    )
    README_PATH.write_text(content, encoding="utf-8")
