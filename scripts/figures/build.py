"""Build portable GLBs. Usage: python scripts/figures/build.py [player-id ...]."""

from pathlib import Path
import json, sys
from concurrent.futures import ProcessPoolExecutor
from sculpt import sculpture

SITE = Path(__file__).resolve().parents[2]


def make(row):
    model = sculpture(row)
    path = SITE / "public/models" / f"{row[0]}.glb"
    model.export(path, row[0])
    return (row[0], path.stat().st_size, len(model.vertices))


if __name__ == "__main__":
    roster = json.loads((SITE / "src/data/roster.json").read_text())
    rows = [
        s.split("|")
        for s in Path(__file__).with_name("styles.tsv").read_text().splitlines()
        if s and not s.startswith("#")
    ]
    assert {p["id"] for p in roster} == {row[0] for row in rows} and len(rows) == len(roster) == 100
    if sys.argv[1:]:
        rows = [row for row in rows if row[0] in sys.argv[1:]]
    (SITE / "public/models").mkdir(exist_ok=True, parents=True)
    with ProcessPoolExecutor(max_workers=5) as pool:
        results = list(pool.map(make, rows))
    print(
        f"{len(results)} GLBs · {sum(r[1] for r in results):,} bytes · maximum {max(r[2] for r in results):,} vertices"
    )
