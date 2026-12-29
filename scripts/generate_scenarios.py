"""Render site/scenarios.html from data/scenarios.json (hand-written, like the
weekly write-ups; the numbers are a snapshot, not recomputed each run).

If newer standings exist than the week the scenarios were written for, the
page shows an out-of-date notice instead of passing old odds off as current.
"""

from pathlib import Path

from jinja2 import Environment, FileSystemLoader

from _common import load_json, sync_assets

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
TEMPLATES_DIR = ROOT / "templates"
SITE_DIR = ROOT / "site"

POOL_NAME = "SUNDAY BEST DIVISIONAL POOL"


def main():
    scenarios = load_json(DATA_DIR / "scenarios.json")
    # Same "latest" rule as the rest of the pipeline; skips *.pending-review.json.
    latest = sorted(
        p for p in (DATA_DIR / "standings").glob("*.json") if not p.name.endswith(".pending-review.json")
    )[-1]
    latest_week = load_json(latest)["week"]

    env = Environment(loader=FileSystemLoader(str(TEMPLATES_DIR)), autoescape=True)
    html = env.get_template("scenarios.html.j2").render(
        pool_name=POOL_NAME, s=scenarios, latest_week=latest_week, stale=latest_week > scenarios["week"]
    )

    SITE_DIR.mkdir(parents=True, exist_ok=True)
    sync_assets(SITE_DIR)
    out_path = SITE_DIR / "scenarios.html"
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"OK -- wrote {out_path}")


if __name__ == "__main__":
    main()
