"""Prideda žaidėjus iš data/extra_players.json į data/players.json (jei jų ten dar nėra) ir paprašo perskaityti jų jau apdorotas rungtynes."""
import json

def run():
    P, X, R = "data/players.json", "data/extra_players.json", "data/rematch.json"
    try: extra = json.load(open(X, encoding="utf-8")).get("players", [])
    except Exception: return
    data = json.load(open(P, encoding="utf-8")); have = {p["id"] for p in data["players"]}
    new = [p for p in extra if p["id"] not in have]
    if not new: return
    data["players"] += new
    json.dump(data, open(P, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    try: rem = json.load(open(R, encoding="utf-8"))
    except Exception: rem = []
    json.dump(sorted(set(rem) | {p["id"] for p in new}), open(R, "w", encoding="utf-8"))
    print("Pridėti žaidėjai:", [p["name"] for p in new])

if __name__ == "__main__": run()
