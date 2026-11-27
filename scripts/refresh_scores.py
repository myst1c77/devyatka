"""Read the latest source tables and write a non-destructive editorial review.

Only the most recent first-team spell and senior national goals can be proposed.
A changed historical club, missing total or unrecognised layout needs human review.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import sys
from urllib.parse import quote

from lxml import html
import requests

ROOT = Path(__file__).resolve().parents[1]
USER_AGENT = "DevyatkaFootballArchive/1.0 (career statistics review; https://github.com/myst1c77/devyatka)"
COUNTRIES = {
    "Аргентина": "Argentina", "Португалия": "Portugal", "Польша": "Poland",
    "Уругвай": "Uruguay", "Франция": "France", "Англия": "England",
    "Бразилия": "Brazil", "Египет": "Egypt", "Норвегия": "Norway",
    "Бельгия": "Belgium", "Германия": "Germany", "Республика Корея": "South Korea",
}

def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))

def cell_text(element):
    text = " ".join(element.itertext())
    return " ".join(re.sub(r"\[[^\]]*\]", "", text).split())

def expand_rows(table):
    """Expand HTML rowspans and colspans to recover inherited club/season labels."""
    pending = {}
    parsed = []
    for row in table.xpath("./tr|./tbody/tr|./thead/tr|./tfoot/tr"):
        cells = row.xpath("./th|./td")
        if not cells:
            continue
        values = {column: value for column, (value, _) in pending.items()}
        pending = {col: (v, remaining - 1) for col, (v, remaining) in pending.items() if remaining > 1}
        column = 0
        for cell in cells:
            while column in values:
                column += 1
            width = int(re.match(r"\d+", cell.get("colspan", "1"))[0])
            height = int(re.match(r"\d+", cell.get("rowspan", "1"))[0])
            value = cell_text(cell)
            for i in range(column, column + width):
                values[i] = value
                if height > 1:
                    pending[i] = (value, height - 1)
            column += width
        parsed.append([values.get(i, "") for i in range(max(values) + 1)])
    return parsed

def positive_or_zero(text):
    if not re.fullmatch(r"\d[\d,]*", text):
        raise ValueError(f"Неизвестное значение голов «{text}»")
    return int(text.replace(",", ""))

def club_spells(doc):
    for table in doc.xpath('//table[contains(@class, "wikitable")]'):
        raw = table.xpath(".//tr")
        if not raw:
            continue
        heading = cell_text(raw[0])
        if not all(word in heading for word in ("Club", "Season", "Total")):
            continue
        rows = expand_rows(table)
        if "Goals" not in rows[1] or rows[1][-1] != "Goals":
            raise ValueError("Изменились заголовки таблицы голов")
        ci, yi = rows[0].index("Club"), rows[0].index("Season")
        # Some archives transpose their first two column labels.
        if re.match(r"^\d{4}", rows[2][ci]) and not re.match(r"^\d{4}", rows[2][yi]):
            ci, yi = yi, ci
        spells = []
        total = None
        for row in rows[2:]:
            if len(row) < 4:
                continue
            club, season = row[ci], row[yi]
            if "career total" in " ".join(row[:3]).lower():
                total = positive_or_zero(row[-1])
                continue
            if not re.match(r"^\d{4}", season) or "total" in club.lower():
                continue
            if not club:
                raise ValueError("У сезона отсутствует название клуба")
            goals = positive_or_zero(row[-1])
            if not spells or spells[-1]["club"] != club:
                spells.append({"club": club, "from": season, "to": season, "goals": 0})
            spells[-1]["goals"] += goals
            spells[-1]["to"] = season
        if total is None or not spells:
            raise ValueError("Отсутствует сводная строка клубной карьеры")
        note = table.xpath('preceding::*[self::p or self::dl or self::div[contains(@class,"hatnote")]][1]')
        date_text = cell_text(note[0]) if note else ""
        match = re.search(r"As of match played (\d{1,2} \w+ 20\d\d)", date_text)
        if not match:
            raise ValueError("В источнике отсутствует дата последнего матча")
        date = datetime.strptime(match[1], "%d %B %Y").date().isoformat()
        return spells, total, date
    raise ValueError("Не найдена таблица клубных турниров")

def team_goals(doc, baseline):
    cards = doc.xpath('//table[contains(@class,"infobox")]')
    if not cards:
        raise ValueError("Не найдена карточка сборной")
    names = {COUNTRIES[name]: name for name in baseline["teams"]}
    values = {}
    for tr in cards[0].xpath(".//tr"):
        row = [cell_text(x) for x in tr.xpath("./th|./td")]
        if len(row) != 4 or row[1] not in names or not re.match(r"^\d{4}", row[0]):
            continue
        name = names[row[1]]
        if name in values:
            raise ValueError(f"Неоднозначные строки сборной {name}")
        values[name] = positive_or_zero(row[-1].strip("() "))
    if values.keys() != baseline["teams"].keys():
        raise ValueError("Не распознаны все взрослые сборные")
    return values

def read_html(player, cache):
    if cache:
        return (cache / f"{player['id']}.html").read_bytes()
    article = quote(player["wiki"].replace(" ", "_"), safe="")
    endpoints = [
        f"https://en.wikipedia.org/api/rest_v1/page/html/{article}",
        f"https://api.wikimedia.org/core/v1/wikipedia/en/page/{article}/html",
        f"https://en.m.wikipedia.org/wiki/{article}",
    ]
    failures = []
    for url in endpoints:
        try:
            res = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=(6, 18))
            res.raise_for_status()
            if b"wgRevisionId" not in res.content and b"Special:Redirect/revision/" not in res.content:
                raise ValueError("В HTML нет номера версии")
            return res.content
        except (ValueError, requests.RequestException) as error:
            failures.append(str(error))
    raise ValueError(" · ".join(failures))

def compare(player, original, content, today):
    doc = html.fromstring(content)
    rev = re.search(rb'"wgRevisionId":(\d+)|/wiki/Special:Redirect/revision/(\d+)', content)
    if not rev:
        raise ValueError("Отсутствует номер версии источника")
    revision = next(part.decode() for part in rev.groups() if part)
    spells, total, date = club_spells(doc)
    if not original["asOf"] <= date <= today:
        raise ValueError(f"Дата источника {date} вне допустимого периода")
    # Includes second teams in the consistency check, then drops them, keeping
    # the same first-team inclusion rule as the reviewed historical data.
    raw_sum = sum(spell["goals"] for spell in spells)
    # A known one-goal discrepancy for Lukaku is recorded in the archived revision.
    # That historical offset stays fixed; a new discrepancy always needs review.
    known_offset = -1 if player["id"] == "romelu-lukaku" else 0
    if total - raw_sum != known_offset:
        raise ValueError(f"Сумма сезонов {raw_sum} расходится с общим итогом {total}")
    eligible = [s for s in spells if not re.search(r" (?:[BC]|II|2)$|indoor|Dynamo-2|Znicz II", s["club"], re.I)]
    previous = original["clubs"]
    if not eligible or not previous or eligible[:-1] != previous[:-1]:
        raise ValueError("Изменился исторический период, его состав или клуб. Проверьте карьеру вручную")
    old, new = previous[-1], eligible[-1]
    if new["club"] != old["club"] or new["from"] != old["from"]:
        raise ValueError("Изменился текущий клуб или начало периода")
    teams = team_goals(doc, original)
    if new["goals"] < old["goals"] or any(teams[k] < original["teams"][k] for k in teams):
        raise ValueError("В новом источнике количество голов уменьшилось")
    if new["goals"] == old["goals"] and teams == original["teams"]:
        return None
    return {"id": player["id"], "previous": {"revision": original["revision"], "asOf": original["asOf"],
            "lastClub": old, "teams": original["teams"]},
            "candidate": {"revision": revision, "asOf": date, "lastClub": new, "teams": teams},
            "source": f"https://en.wikipedia.org/w/index.php?oldid={revision}#Career_statistics"}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True, help="Path for the review JSON")
    parser.add_argument("--html-dir", type=Path, help="Read existing <player-id>.html instead of HTTP")
    parser.add_argument("--player", action="append", help="Check just these active/free player IDs")
    args = parser.parse_args()
    output = args.output.resolve()
    protected = {path.resolve() for folder in (ROOT / "scripts", ROOT / "src/data") for path in folder.glob("*.json")}
    if output in protected:
        parser.error("Write the review to a separate output file")
    roster = read_json(ROOT / "src/data/roster.json")
    careers = read_json(ROOT / "src/data/careers.json")
    evidence = read_json(ROOT / "scripts/scoring-evidence.json")
    active = [p for p in roster if careers[p["id"]]["status"] in ("active", "free")]
    if args.player:
        active = [p for p in active if p["id"] in args.player]
        if set(args.player) != {p["id"] for p in active}:
            parser.error("Unknown player or outside the active/free roster")
    report = {"checkedAt": datetime.now(timezone.utc).isoformat(), "checked": len(active),
              "unchanged": [], "changes": [], "errors": []}
    if not active:
        parser.error("The active roster is empty")
    today = report["checkedAt"][:10]
    def check(player):
        try:
            change = compare(player, evidence[player["id"]], read_html(player, args.html_dir), today)
            return ("changes", change) if change else ("unchanged", player["id"])
        except (OSError, ValueError, IndexError, KeyError, TypeError, AttributeError) as error:
            return "errors", {"id": player["id"], "reason": str(error)}
    with ThreadPoolExecutor(max_workers=3) as pool:
        for field, result in pool.map(check, active):
            report[field].append(result)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{len(active)} checked, {len(report['changes'])} candidates, {len(report['errors'])} errors.")
    for item in report["errors"]:
        print(item["id"], item["reason"], file=sys.stderr)
    return 1 if report["errors"] else 0

if __name__ == "__main__":
    raise SystemExit(main())
