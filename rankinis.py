"""Rankiniu būdu pridėtos nuorodos: data/rungtynes.txt → data/rankinis.json ir data/media.json.
Priimami tik oficialūs kanalai (ALLOWED). Paleidžiama iš fetch_media.py."""
import json, re, requests

TXT, OUT, MEDIA = "data/rungtynes.txt", "data/rankinis.json", "data/media.json"
ALLOWED = {"big 12 conference", "acc digital network", "ncaa march madness", "march madness",
           "sec", "southeastern conference", "atlantic 10 conference"}

def load(p, d):
    try: return json.load(open(p, encoding="utf-8"))
    except Exception: return d

def video_ids(text):
    ids = []
    for line in text.splitlines():
        if line.strip().startswith("#"): continue
        m = re.search(r"(?:v=|youtu\.be/|/live/|/embed/)([\w-]{11})", line)
        if m and m[1] not in ids: ids.append(m[1])
    return ids

def oembed(vid):
    r = requests.get("https://www.youtube.com/oembed", params={"url": f"https://www.youtube.com/watch?v={vid}", "format": "json"}, timeout=30)
    r.raise_for_status(); return r.json()

def find_event(title, evs, vmap, order):
    import fetch_media as f
    pair = [(e, v) for e, v in evs.items() if v["teams"] <= f.teams_in(title, vmap, order)]
    exact = [e for e, v in pair if f.full_ok(v, title)]
    if exact: return exact[0]
    return pair[0][0] if len(pair) == 1 and not f.OTHER.search(title) and not re.search(r"\(\d+\.\d+\.\d+\)", title) else None

def run(evs, vmap, order):
    try: ids = video_ids(open(TXT, encoding="utf-8").read())
    except FileNotFoundError: return
    old = load(OUT, {}).get("videos", {}); videos = {}
    for vid in ids:
        info = old.get(vid)
        if not info:
            try: j = oembed(vid)
            except Exception as ex: print("Rankinis: nepavyko patikrinti", vid, str(ex)[:60]); continue
            if j.get("author_name", "").strip().lower() not in ALLOWED:
                print("Rankinis: praleista, ne oficialus kanalas:", vid, j.get("author_name")); continue
            info = {"kind": "yt", "id": vid, "title": j.get("title", "")[:160], "ch": j["author_name"], "manual": True}
        info["eid"] = find_event(info["title"], evs, vmap, order) or info.get("eid")
        videos[vid] = info
        print("Rankinis:", info["title"][:60], "→", info["eid"] or "rungtynės neatpažintos")
    media = load(MEDIA, {"events": {}})
    for v in media["events"].values():                      # ištrinta eilutė – ištrinamas ir įrašas
        if v.get("full", {}).get("manual") and v["full"]["id"] not in videos: del v["full"]
    for info in videos.values():
        if info["eid"]: media["events"].setdefault(info["eid"], {})["full"] = info
    media["events"] = {k: v for k, v in media["events"].items() if v}
    json.dump(media, open(MEDIA, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump({"videos": videos}, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
