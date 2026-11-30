"""Rungtynių vaizdo nuorodos → data/media.json   (paleisti: python fetch_media.py)
 • Highlights: ESPN rungtynių puslapio vaizdo įrašai ir / arba YouTube kanalai iš data/yt_channels.json (kind: "highlights")
 • Pilnos rungtynės: YouTube kanalai iš data/yt_channels.json (kind: "full")
Saugomos tik nuorodos (YouTube ID, ESPN adresas); vaizdo įrašai nesiunčiami ir nesaugomi. Pridedamos tik tos rungtynės, kurių vaizdo įrašas tikrai rastas."""
import json, re, os, unicodedata, datetime as dt
import xml.etree.ElementTree as ET
import requests
from common import get, H
from fetch_gamephotos import videos_of

SUMMARY = "https://site.api.espn.com/apis/site/v2/sports/basketball/mens-college-basketball/summary"
FEED = "https://www.youtube.com/feeds/videos.xml?channel_id={}"
CFG, IDS, OUT = "data/yt_channels.json", "data/yt_ids.json", "data/media.json"
ESPN_RECHECK_DAYS = 4      # ESPN highlights atsiranda per kelias valandas – po to nebeieškom
YT_WINDOW_DAYS = 14        # RSS rodo tik paskutinius ~15 kanalo vaizdo įrašų
NS = {"a": "http://www.w3.org/2005/Atom", "yt": "http://www.youtube.com/xml/schemas/2015", "m": "http://search.yahoo.com/mrss/"}

def load(p, d):
    try: return json.load(open(p, encoding="utf-8"))
    except Exception: return d

def nrm(s):
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower().replace("&", " and ")
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9]+", " ", s)).strip()

# ---------- komandų pavadinimai ----------
def build_index(teams):
    """-> (variantas -> {kanoniniai}, rūšiuotas variantų sąrašas). Kanoninis = pilnas pavadinimas (pvz. 'texas longhorns')."""
    vmap = {}
    def add(v, can):
        if len(v) >= 3: vmap.setdefault(v, set()).add(can)
    for full, info in teams.items():
        can = nrm(full); add(can, can)
        loc = nrm(info.get("location") or "")
        if loc:
            add(loc, can)
            add(re.sub(r"\bstate\b", "st", loc), can)
        add(re.sub(r"\bstate\b", "st", can), can)
    return vmap, sorted(vmap, key=lambda v: -len(v))

def canon(name, vmap):
    n = nrm(name)
    if n in vmap: return sorted(vmap[n])[0]
    w = n.split()
    for k in range(len(w) - 1, 1, -1):                      # nukertam komandos „mascot“ galūnę
        if " ".join(w[:k]) in vmap: return sorted(vmap[" ".join(w[:k])])[0]
    return n

def teams_in(title, vmap, order):
    """Kurias komandas mini pavadinimas. Ilgiausi variantai pirmi, kad „Texas Tech“ nebūtų palaikyta „Texas“."""
    t = f" {nrm(title)} "; found = set()
    for v in order:
        p = f" {v} "
        if p in t:
            found |= vmap[v]; t = t.replace(p, " # ")
    return found

# ---------- YouTube ----------
def resolve_handle(handle, ids):
    if handle in ids: return ids[handle]
    h = handle if handle.startswith("@") else "@" + handle
    try:
        r = requests.get("https://www.youtube.com/" + h, headers={**H, "Accept-Language": "en"}, timeout=30)
        m = re.search(r'"(?:channelId|externalId)":"(UC[\w-]{22})"', r.text) or re.search(r"channel/(UC[\w-]{22})", r.text)
        if m: ids[handle] = m.group(1); return m.group(1)
    except Exception as e: print("  nepavyko rasti kanalo ID:", handle, str(e)[:60])
    return None

def parse_feed(xml_text):
    out = []
    for e in ET.fromstring(xml_text).findall("a:entry", NS):
        vid = e.findtext("yt:videoId", namespaces=NS); title = e.findtext("a:title", namespaces=NS); pub = e.findtext("a:published", namespaces=NS)
        if vid and title and pub: out.append({"id": vid, "title": title, "pub": pub})
    return out

def fetch_feed(cid):
    r = requests.get(FEED.format(cid), headers=H, timeout=30); r.raise_for_status(); return parse_feed(r.text)

def tparse(s): return dt.datetime.fromisoformat(s.replace("Z", "+00:00"))

def title_ok(kind, title):
    hl = bool(re.search(r"highlight|recap|condensed", title, re.I))
    return hl if kind == "highlights" else not hl

def match(ev, vids, kind, vmap, order):
    """Geriausias vaizdo įrašas rungtynėms: abi komandos pavadinime, paskelbtas po rungtynių pradžios per YT_WINDOW_DAYS."""
    best = None
    for v in vids:
        if not title_ok(kind, v["title"]): continue
        if not ev["teams"] <= teams_in(v["title"], vmap, order): continue
        d = (tparse(v["pub"]) - ev["dt"]).total_seconds() / 86400
        if d < -0.2 or d > YT_WINDOW_DAYS: continue
        if best is None or d < best[0]: best = (d, v)
    return best[1] if best else None

if __name__ == "__main__":
    teams = (load("data/conferences.json", {}) or {}).get("teams", {})
    vmap, order = build_index(teams)
    sched = load("data/schedule.json", [])
    players = load("data/players.json", {"players": []})["players"]
    lt_events = set()
    for p in players:
        for g in load(f"data/games/{p['id']}.json", []): lt_events.add(g["event_id"])
    evs = {}
    for g in sched:
        if g.get("state") != "post" or g["event_id"] not in lt_events or g["event_id"] in evs: continue
        evs[g["event_id"]] = {"dt": tparse(g["date"]), "teams": {canon(g["team"], vmap), canon(g["opponent"], vmap)}, "name": f"{g['team']} – {g['opponent']}"}
    out = load(OUT, {"events": {}, "updated": ""}); out.setdefault("events", {})
    now = dt.datetime.now(dt.timezone.utc)
    print("Rungtynių su lietuviais:", len(evs))

    # --- ESPN highlights ---
    n_espn = 0
    for eid, ev in evs.items():
        cur = out["events"].setdefault(eid, {})
        if cur.get("hl") or (now - ev["dt"]).days > ESPN_RECHECK_DAYS: continue
        try: j = get(SUMMARY, event=eid)
        except Exception as ex: print("ESPN klaida", eid, str(ex)[:60]); continue
        hv = [v for v in videos_of(j) if re.search(r"highlight", v["headline"], re.I) and (v["thumb"] or v["src"] or v["link"])]
        if hv:
            v = hv[0]; cur["hl"] = {"kind": "espn", "title": v["headline"][:160], "thumb": v["thumb"], "src": v["src"], "link": v["link"], "dur": v["duration"]}; n_espn += 1
            print("ESPN highlights:", ev["name"])

    # --- YouTube kanalai ---
    cfg = load(CFG, {"channels": []}); ids = load(IDS, {}); n_yt = 0
    for ch in cfg.get("channels", []):
        cid = ch.get("channel_id") or (resolve_handle(ch["handle"], ids) if ch.get("handle") else None)
        if not cid: print("Praleistas kanalas (nėra ID):", ch); continue
        try: vids = fetch_feed(cid)
        except Exception as ex: print("RSS klaida", ch.get("name") or cid, str(ex)[:70]); continue
        kind = ch.get("kind", "full"); hit = 0
        for eid, ev in evs.items():
            if (now - ev["dt"]).days > YT_WINDOW_DAYS: continue
            cur = out["events"].setdefault(eid, {}); key = "full" if kind == "full" else "hl"
            if key in cur and cur[key].get("kind") == "yt": continue
            m = match(ev, vids, kind, vmap, order)
            if m:
                cur[key] = {"kind": "yt", "id": m["id"], "title": m["title"][:160], "ch": ch.get("name") or "", "pub": m["pub"]}; hit += 1; n_yt += 1
                print(f"YouTube ({kind}):", ev["name"], "←", m["title"][:70])
        print(f"Kanalas {ch.get('name') or cid} [{kind}]: vaizdo įrašų RSS: {len(vids)}, priskirta rungtynių: {hit}")
        if hit == 0 and vids: print("  pavyzdžiai:", [v["title"][:50] for v in vids[:3]])
    out["events"] = {k: v for k, v in out["events"].items() if v}
    out["updated"] = now.isoformat(timespec="seconds")
    json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(ids, open(IDS, "w"), indent=1)
    print(f"Baigta. Naujų ESPN highlights: {n_espn}, naujų YouTube: {n_yt}, rungtynių su media: {len(out['events'])}")
