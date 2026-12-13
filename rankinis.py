"""Rankiniu būdu pridėtos nuorodos: data/rungtynes.txt → data/rankinis.json ir data/media.json.
Priimami tik oficialūs kanalai (konferencijos ir koledžai). Paleidžiama iš fetch_media.py."""
import json, re, requests

TXT, OUT, MEDIA = "data/rungtynes.txt", "data/rankinis.json", "data/media.json"
# visų Division I konferencijų ir oficialių transliuotojų kanalų pavadinimai
CONFS = """acc digital network|atlantic coast conference|big 12 conference|big 12|sec|southeastern conference|big ten|big ten conference|big east|big east conference
|american conference|american athletic conference|atlantic 10|atlantic 10 conference|mountain west|mountain west conference|west coast conference|wcc|pac 12|pac 12 conference
|missouri valley conference|sun belt|sun belt conference|conference usa|mid american conference|mac|coastal athletic association|caa|caa sports|big west|big west conference
|western athletic conference|wac|united athletic conference|the summit league|summit league|horizon league|ivy league|maac|metro atlantic athletic conference|southern conference|socon
|southland conference|ohio valley conference|ovc|big south|big south conference|big sky|big sky conference|america east|america east conference|asun|asun conference|atlantic sun conference
|patriot league|northeast conference|nec|meac|swac|big ten mens basketball|big ten network|btn|pac 12 network|mac sports|mac network|mid american conference|ovc sports|maac sports|socon sports|asun sports|wac sports|uac sports|wcc sports|mvc|mvc sports|missouri valley|cusa|c usa|sun belt sports|mw network|big sky sports|big east network|pac 12 networks|horizon league network|summit league network|ncaa march madness|march madness|ncaa|flocollege"""
ALLOWED = {c.strip() for c in CONFS.split("|")}

def key(s): return re.sub(r"[^a-z0-9]+", " ", (s or "").lower().replace("'", "")).strip()

def school_channels():
    """Koledžų kanalai: „UT Martin Skyhawks“, „UT Martin Athletics“, „Skyhawks Athletics“ ir pan."""
    out = set()
    for full, t in load("data/conferences.json", {}).get("teams", {}).items():
        f, loc = key(full), key(t.get("location"))
        mascot = f[len(loc):].strip() if loc and f.startswith(loc + " ") else ""
        for base in (f, loc, mascot):
            if base: out |= {base + " athletics", base + " sports"}
        if mascot:
            out.add(f)
            if mascot.endswith("s"): out |= {mascot[:-1] + " athletics", mascot[:-1] + " nation"}   # „Sun Devil Athletics“
        if loc: out |= {loc + " mens basketball", loc + " basketball"}
    return out

from functools import lru_cache
school_channels = lru_cache(maxsize=1)(school_channels)

@lru_cache(maxsize=1)
def extra():
    """Jūsų patvirtinti kanalai: data/official_channels.txt (po vieną pavadinimą eilutėje)."""
    try: return {key(l) for l in open("data/official_channels.txt", encoding="utf-8") if l.strip() and not l.lstrip().startswith("#")}
    except FileNotFoundError: return set()

CONF_TOKENS = ["acc", "big 12", "big ten", "sec", "pac 12", "big east", "mountain west", "wcc", "west coast", "missouri valley", "mvc", "sun belt",
               "conference usa", "cusa", "c usa", "mac", "mid american", "caa", "coastal athletic", "big west", "wac", "uac", "united athletic", "summit",
               "horizon", "ivy", "maac", "metro atlantic", "socon", "southern", "southland", "ovc", "ohio valley", "big south", "big sky", "america east",
               "asun", "atlantic sun", "patriot", "nec", "northeast", "meac", "swac", "american athletic", "atlantic 10", "a 10"]
FILL = {"the", "conference", "league", "sports", "network", "athletics", "athletic", "official", "digital", "tv", "basketball", "mens", "mbb", "hoops",
        "front", "row", "media", "live", "coast", "athletic", "association", "valley", "ohio", "west", "east", "south", "sky", "belt", "usa", "mid"}

def conf_like(name):
    """Ar autoriaus vardas atrodo kaip konferencijos kanalas („MAC Sports“, „The Summit League“)? Fanų kanalai („… Fans“) netinka."""
    k = key(name)
    padded = " " + k + " "
    for t in sorted(CONF_TOKENS, key=len, reverse=True):
        if " " + t + " " in padded and all(w in FILL for w in padded.replace(" " + t + " ", " ", 1).split()): return True
    return False

SUFFIX = {"athletics", "athletic", "sports", "basketball", "mens basketball", "hoops", "mbb", "tv", "network", "official", "live", "media", "sports network", "athletics tv", "sports information"}

def official(name, idents=()):
    """idents: abiejų rungtynių komandų pavadinimai (miestas / mokykla / talismanas). Komandos kanalas dažnai vadinasi
    „<Mokykla> Athletics“, „<Talismanas> Sports“ ar tiesiog „<Mokykla>“ – tokie priimami tik tai komandai, kuri žaidė."""
    k = key(name)
    if k in ALLOWED or k in school_channels() or k in extra(): return True
    for i in idents:
        if i and (k == i or (k.startswith(i + " ") and (k[len(i) + 1:] in SUFFIX or k[len(i) + 1:] in idents))): return True
    return False

def load(p, d):
    try: return json.load(open(p, encoding="utf-8"))
    except Exception: return d

def video_ids(text):
    """Eilutės formatas: [full|hl] <YouTube nuoroda> [ESPN rungtynių ID]. Pvz.: hl https://youtu.be/XXXXXXXXXXX 401918059"""
    out = {}
    for line in text.splitlines():
        if line.strip().startswith("#"): continue
        m = re.search(r"(?:v=|youtu\.be/|/live/|/embed/|/shorts/)([\w-]{11})", line)
        if not m or m[1] in out: continue
        kind = re.match(r"\s*(full|hl|highlights?)\b", line, re.I)
        eid = re.search(r"(?<!\d)(\d{9})(?!\d)", line.replace(m[0], ""))
        out[m[1]] = {"kind": ("hl" if kind and kind[1].lower().startswith("h") else "full") if kind else None, "eid": eid[1] if eid else None}
    return out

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
    for vid, opt in ids.items():
        info = old.get(vid)
        if not info:
            try: j = oembed(vid)
            except Exception as ex: print("Rankinis: nepavyko patikrinti", vid, str(ex)[:60]); continue
            if not official(j.get("author_name")):
                print(f"Rankinis: praleista, ne oficialus kanalas „{j.get('author_name')}“ ({vid}). Jei jis oficialus, įrašykite pavadinimą į data/official_channels.txt")
                continue
            info = {"kind": "yt", "id": vid, "title": j.get("title", "")[:160], "ch": j["author_name"], "manual": True}
        info["slot"] = opt["kind"] or ("hl" if re.search(r"highlight|recap|condensed|extended", info["title"], re.I) else "full")
        info["eid"] = opt["eid"] or find_event(info["title"], evs, vmap, order) or info.get("eid")
        videos[vid] = info
        print("Rankinis:", info["slot"], "|", info["title"][:60], "→", info["eid"] or "rungtynės neatpažintos (galite pridėti ESPN rungtynių ID eilutės gale)")
    media = load(MEDIA, {"events": {}})
    for v in media["events"].values():                      # ištrinta eilutė – ištrinamas ir įrašas
        for slot in ("full", "hl"):
            if v.get(slot, {}).get("manual") and v[slot]["id"] not in videos: del v[slot]
    for info in videos.values():
        if info["eid"]: media["events"].setdefault(info["eid"], {})[info["slot"]] = {k: v for k, v in info.items() if k not in ("slot", "eid")}
    media["events"] = {k: v for k, v in media["events"].items() if v}
    json.dump(media, open(MEDIA, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump({"videos": videos}, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
