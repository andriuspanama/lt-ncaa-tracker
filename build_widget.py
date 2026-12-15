"""data/widget.json – mažas „vakaro žaidėjas“ failas valdikliams (KWGT, Scriptable ir pan.) ir widget.html."""
import json, datetime as dt, os

BASE = "https://andriuspanama.github.io/lt-ncaa-tracker"
MON = ["sausio", "vasario", "kovo", "balandžio", "gegužės", "birželio", "liepos", "rugpjūčio", "rugsėjo", "spalio", "lapkričio", "gruodžio"]

def gs(g):
    return (g["pts"] + 0.4 * g.get("fgm", 0) - 0.7 * g.get("fga", 0) - 0.4 * (g.get("fta", 0) - g.get("ftm", 0)) + 0.5 * g["reb"]
            + g.get("stl", 0) + 0.7 * g["ast"] + 0.7 * g.get("blk", 0) - 0.4 * g.get("pf", 0) - g.get("to", 0))

def score(g):
    try: a, b = [int(x) for x in str(g.get("score", "")).split("-")]
    except ValueError: return ""
    h, l = max(a, b), min(a, b)
    return f"{l}–{h}" if g.get("result") == "L" else f"{h}–{l}"

def row(p, g):
    cats = [k for k in ("pts", "reb", "ast", "stl", "blk") if g.get(k, 0) >= 10]
    tag = "TRIPLE-DOUBLE" if len(cats) >= 3 else "DOUBLE-DOUBLE" if len(cats) == 2 else ""
    d = dt.date.fromisoformat(g["date"])
    return {"id": p["id"], "name": p["name"], "team": p["team"], "opponent": g["opponent"], "home": bool(g.get("home")),
            "vs": ("prieš " if g.get("home") else "@ ") + g["opponent"], "result": g.get("result", ""), "score": score(g),
            "pts": g["pts"], "reb": g["reb"], "ast": g["ast"], "stl": g.get("stl", 0), "blk": g.get("blk", 0), "min": g.get("min", 0),
            "fg": f"{g.get('fgm', 0)}/{g.get('fga', 0)}", "line": f"{g['pts']} tšk. · {g['reb']} atk. · {g['ast']} perd.", "tag": tag,
            "date": g["date"], "date_lt": f"{MON[d.month - 1]} {d.day} d.",
            "photo": f"https://a.espncdn.com/i/headshots/mens-college-basketball/players/full/{p['espn_id']}.png" if p.get("espn_id") else "",
            "url": f"{BASE}/players/{p['id']}.html"}

def short_name(n):
    w = n.split()
    return (w[0][0] + ". " + w[-1]) if len(w) > 1 else n

def games_of_day(rows, day, locs):
    """Dienos rungtynės (kiekvienos – vienas įrašas) su lietuvių statistika, geriausios pirmos."""
    by = {}
    for gsv, p, g in rows:
        if g["date"] != day: continue
        e = by.setdefault(g["event_id"], {"gs": -99, "g": g, "p": p, "pl": []})
        e["gs"] = max(e["gs"], gsv)
        e["pl"].append((gsv, short_name(p["name"]), g))
    out = []
    for e in sorted(by.values(), key=lambda x: -x["gs"]):
        g, p = e["g"], e["p"]
        pl = [f"{n} {x['pts']}/{x['reb']}/{x['ast']}" for _, n, x in sorted(e["pl"], key=lambda t: -t[0])]
        out.append({"team": locs(p["team"]), "opp": locs(g["opponent"]), "home": bool(g.get("home")), "result": g.get("result", ""),
                    "score": score(g), "players": pl})
    return out

MON_S = ["saus.", "vas.", "kov.", "bal.", "geg.", "birž.", "liep.", "rugp.", "rugs.", "spal.", "lapkr.", "gruod."]

def team_color(team):
    try: T = json.load(open("data/conferences.json", encoding="utf-8"))["teams"]
    except Exception: return ""
    c = (T.get(team) or {}).get("color") or ""
    return c if len(c) == 6 else ""

def upcoming(players, locs, limit=3):
    """Artimiausios rungtynės su lietuviais (Lietuvos laiku)."""
    try:
        from zoneinfo import ZoneInfo
        tz = ZoneInfo("Europe/Vilnius")
    except Exception: tz = dt.timezone.utc
    try: sched = json.load(open("data/schedule.json", encoding="utf-8"))
    except Exception: return []
    now = dt.datetime.now(dt.timezone.utc); by = {}
    for g in sched:
        if g.get("state") != "pre": continue
        try: t = dt.datetime.strptime(g["date"], "%Y-%m-%dT%H:%MZ").replace(tzinfo=dt.timezone.utc)
        except Exception: continue
        if t < now: continue
        e = by.setdefault(g["event_id"], {"t": t, "g": g, "pl": []})
        e["pl"] += [short_name(p["name"]) for p in players if p["team"] == g["team"]]
    out = []
    for e in sorted(by.values(), key=lambda x: x["t"])[:limit]:
        g, lt = e["g"], e["t"].astimezone(tz)
        out.append({"team": locs(g["team"]), "opp": locs(g["opponent"]), "home": bool(g.get("home")),
                    "when": f"{MON_S[lt.month - 1]} {lt.day} d. {lt:%H:%M}", "players": e["pl"]})
    return out

def make_locs():
    try: T = json.load(open("data/conferences.json", encoding="utf-8"))["teams"]
    except Exception: T = {}
    names = {k: v.get("location") for k, v in T.items() if v.get("location")}
    vals = set(names.values())
    def locs(n):
        if n in names: return names[n]
        w = n.split(); cut = " ".join(w[:-1])
        return cut if cut in vals else n
    return locs

def run():
    players = json.load(open("data/players.json", encoding="utf-8"))["players"]
    rows = []
    for p in players:
        try: games = json.load(open(f"data/games/{p['id']}.json", encoding="utf-8"))
        except FileNotFoundError: continue
        rows += [(gs(g), p, g) for g in games if g.get("min", 0) > 0 and "pts" in g and "reb" in g and "ast" in g]
    if not rows: return
    day = max(g["date"] for _, _, g in rows)
    today = sorted((r for r in rows if r[2]["date"] == day), key=lambda r: -r[0])
    best = row(today[0][1], today[0][2])
    out = {"updated": dt.datetime.now(dt.timezone.utc).isoformat(timespec="minutes"), "title": "Vakaro žaidėjas", **best,
           "top3": [row(p, g) for _, p, g in today[:3]], "games": games_of_day(rows, day, make_locs()), "upcoming": upcoming(players, make_locs()), "color": team_color(best["team"]), "site": BASE + "/index.html"}
    json.dump(out, open("data/widget.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("widget.json:", best["name"], best["line"])

if __name__ == "__main__": run()
