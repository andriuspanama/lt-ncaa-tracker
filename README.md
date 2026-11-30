# LT NCAA Tracker

Neoficialus Lietuvos krepšininkų NCAA Division I sekiklis (statinė svetainė, GitHub Pages).

## Failai (visi repozitorijos šaknyje)
- Puslapiai: `index.html`, `results.html`, `charts.html`, `insights.html`, `metodika.html`, `404.html`
- Kodas: `app.js`, `results.js`, `charts.js`, `insights.js`, `theme.js`
- Stiliai: `style.css`, `extra.css`, `polish.css`, `modern.css` (naujas dizainas), `insights.css` (žurnalo stilius)
- Kortelės: `share.js` (žaidėjo, Top 10 ir palyginimo PNG kortelės)
- Duomenų skriptai: `common.py`, `resolve_ids.py`, `update.py`, `build_ticker.py`, `fetch_gamephotos.py`
- SEO: `robots.txt`, `sitemap.xml`
- `.github/workflows/update.yml` – duomenų atnaujinimas
- `data/` – `players.json`, `stats.json`, `games/` (kuria Action), neprivalomi: `awards.json`, `rankings.json`, `names.json`

## Paleidimas iš planšetės
1. Settings → Pages → Deploy from a branch → `main` / root.
2. Settings → Actions → General → Workflow permissions → Read and write.
3. Actions → Atnaujinti duomenis → Run workflow (vėliau veikia pats, 2 kartus per parą).

## Žaidėjo pridėjimas
`data/players.json` → pieštukas → nukopijuok bet kurį įrašą, pakeisk `id` (mažosiomis, su brūkšneliu), vardą, komandą, konferenciją, ūgį; `espn_id` palik `null`. Paleisk Action – ID bus surastas pats. Žaidėjas pasirodys sąraše. Jei rosteryje nerastas, Action žurnale matysi „NERASTAS ROSTERYJE“.

## Rankiniai failai
- `data/awards.json`: `[{"date":"2026-11-10","player":"motiejus-krivas","text":"Big 12 savaitės žaidėjas"}]`
- `data/rankings.json`: `{"top25":["Duke Blue Devils"]}` (pavadinimai kaip ESPN)
- `data/names.json`: `{"Vardas Pavardė":"Vardo Pavardės"}` – linksnių pataisoms

## Puslapiai
- `index.html` + `home.js` – pradžia: vakaro geriausieji (5 kategorijos), ESPN nuotrauka, dienos rezultatai, savaitės kalendorius. `games.html`/`results.html` nukreipia čia.
- `players.html` + `app.js` – žaidėjų sąrašas. `players/<id>.html` – žaidėjo puslapis (žurnalas po 3 rungtynes, progreso analizė, karštas/šaltas ženkliukas).
- `pnav.js` – bendras laikotarpio pasirinkimas (Turas / Mėnuo / Sezonas + kalendorius) Žaidėjų, Lyderių ir Palyginimo puslapiuose.
- `build_form.py` → `data/form.json`: karšti / šalti žaidėjai ir tendencijos (tik žaidėjams, sužaidusiems ≥10 rungtynių; paskutinės 5 prieš sezono vidurkį).

## Vardai su ESPN klaidomis
`data/players.json` → žaidėjui pridėk `"aliases": ["Gantas Krianauskas"]` – kodas ieškos ir pagal šį vardą. Norėdamas, kad jau apdorotos rungtynės būtų perskaitytos iš naujo, įrašyk žaidėjo `id` į `data/rematch.json` (po paleidimo failas išsivalo pats).

## Nuotraukos Įžvalgose
`fetch_gamephotos.py` ieško ESPN rungtynių nuotraukų su žaidėjo vardu parašuose ir saugo tik nuorodas (`data/gamephotos.json`). Nuotraukos nesaugomos svetainėje, rodomos tiesiogiai iš ESPN su nuoroda į šaltinį.

## Ribojimai
Nėra oficialaus NCAA API; naudojami viešieji ESPN endpointai, jie gali pasikeisti. Logotipai ir nuotraukos nenaudojami. Duomenys gali vėluoti.

## Programėlė (PWA) ir pranešimai
- Svetainę galima įdiegti kaip programėlę (Android/Chrome: „Įdiegti“ juosta; iPhone: Safari → Dalintis → Pridėti į pradžios ekraną). Piktogramos: `python make_icons.py` (tas pats NCAA logotipas iš `ncaa-logo.png`).
- `sw.js` – veikimas be tinklo (rodo paskutinius duomenis) ir fono tikrinimas (Android Chrome, įdiegta programėlė).
- **Pranešimai** – tik naršyklės: 🔔 viršuje dešinėje → „Įjungti pranešimus“. Pranešimas parodomas, kai naršyklė aptinka naujus rezultatus (`data/notify.json`): kol svetainė atidaryta (ir fone) arba Android Chrome įdiegtoje programėlėje fono tikrinimo metu. Išorinių paslaugų nereikia (`send_push.py` / OneSignal neprivalomi ir be raktų tiesiog praleidžiami).

## Metimų žemėlapis ir rekordai
- `fetch_shots.py` – ESPN play-by-play metimų koordinatės → `data/shots/<id>.json` (jei ESPN koordinačių nepateikia, žemėlapis nerodomas).
- `build_records.py` → `data/records.json`: sezono rekordai, pasiekimų ženkliukai ir 🏆 „naujas rekordas“ (7 d.).

## Titulinio „Vakaro žaidėjas“ pasirinkimas
1. ESPN video su žaidėju (jei yra) → 2. to vakaro nuotrauka, jei ji praeina kokybės patikrą (`photoScore` / `PHOTO_MIN` faile `home.js`) → 3. gera archyvinė nuotrauka su tuo žaidėju → 4. maketas iš ESPN portreto su 3 išsiskyrusiais rodikliais (galima parsisiųsti kaip PNG per „Dalintis“).
Rankinis pakeitimas: `data/hero.json`, pvz. `{"2026-11-10": "poster"}` (visada maketas) arba `{"2026-11-10": {"photo": "https://...jpg", "caption": "..."}}` (tavo pasirinkta nuotrauka); `"photo"` išjungia video.

## Rungtynių vaizdo įrašai (highlights ir pilnos rungtynės)
- Kiekvienoje rezultatų kortelėje šalia „Boxscore“ atsiranda „Pilnos rungtynės“ ir „Highlights“, **tik jei vaizdo įrašas rastas**. Grotuvas atsidaro kortelės viduje (YouTube per `youtube-nocookie`, ESPN video – jei yra tiesioginė nuoroda, kitaip atveria ESPN). Niekas nesiunčiama ir nesaugoma, laikomos tik nuorodos (`data/media.json`).
- `fetch_media.py` (workflow žingsnis): ESPN rungtynių highlights + YouTube kanalų RSS iš `data/yt_channels.json`. Vaizdo įrašas priskiriamas rungtynėms, jei pavadinime yra abi komandos (pagal `data/conferences.json` pavadinimus) ir jis paskelbtas po rungtynių pradžios per 14 d.
- **Kanalai**: redaguok `data/yt_channels.json` – `kind: "full"` (pilnos rungtynės) arba `"highlights"` (konferencijų kanalai); pakanka `handle` (pvz. `"@BigTen"`) arba `channel_id`. YouTube RSS rodo tik paskutinius ~15 kanalo vaizdo įrašų, todėl workflow turi veikti pakankamai dažnai.
- **Konferencijų kanalai** (Big 12, ACC): imamos tik pilnos vyrų krepšinio rungtynės. `"search": true` + `teams` – senesnių rungtynių paieška kanale, kai RSS jų neberodo. Naujos tikrinamos automatiškai kas 2 val.
