"""Build the football archive from reviewed club spells and senior A-team goals.

The revision identifier in scoring-evidence.json fixes the exact source for each
observation. Updated evidence can be reviewed and committed without an API key.
Run: python3 scripts/build_scores.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "src" / "data"

def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))

def build_scores():
    roster = read_json(DATA / "roster.json")
    evidence = read_json(ROOT / "scripts" / "scoring-evidence.json")
    if len(roster) != 100 or len(evidence) != 100 or set(evidence) != {p["id"] for p in roster}:
        raise ValueError("Every selected player must have exactly one scoring record")
    players = []
    for player in roster:
        record = evidence[player["id"]]
        stints = record["clubs"]
        teams = record["teams"]
        if not teams or any(n < 0 for n in teams.values()) or any(c["goals"] < 0 for c in stints):
            raise ValueError(f"Invalid goals for {player['id']}")
        if "clubTotal" in record:
            if stints or not record.get("methodology"):
                raise ValueError("A grouped historical club total needs an explanation")
            club_goals = record["clubTotal"]
        else:
            if not stints:
                raise ValueError(f"Missing club career for {player['id']}")
            club_goals = sum(c["goals"] for c in stints)
        national_goals = sum(teams.values())
        sources = list(record.get("extraSources", []))
        sources.append({"label": "Карьерная статистика · версия источника",
                        "url": f"https://en.wikipedia.org/w/index.php?oldid={record['revision']}#Career_statistics"})
        players.append({**player, "goals": club_goals + national_goals,
                        "clubGoals": club_goals, "countryGoals": national_goals,
                        "country": " / ".join(teams), "asOf": record["asOf"],
                        "sources": sources, "clubBreakdown": stints,
                        "nationalTeams": [{"name": name, "goals": goals} for name, goals in teams.items()],
                        "methodology": record.get("methodology", "")})
    players.sort(key=lambda p: (-p["goals"], p["name"]))
    target = DATA / "players.json"
    target.write_text(json.dumps(players, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Built {len(players)} profiles; {sum(len(p['clubBreakdown']) for p in players)} club spells.")

if __name__ == "__main__":
    build_scores()
