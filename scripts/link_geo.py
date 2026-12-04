"""Attach Wikidata coordinates to the official ASI list by fuzzy match within state (name + locality + district)."""
import csv, re, sys
from difflib import SequenceMatcher

asi_p, geo_p, out = sys.argv[1:4]
STATE_FIX = {"Tamilnadu": "Tamil Nadu", "N.C.T. of Delhi": "Delhi"}

def toks(s):
    s = re.sub(r"[^a-z0-9 ]", " ", (s or "").lower())
    stop = {"the", "of", "and", "at", "in", "on", "with", "old", "ancient", "near", "site", "remains", "temple", "group", "district", "mandal", "taluk", "tehsil"}
    return {t for t in s.split() if len(t) > 2 and t not in stop}

geo = [g for g in csv.DictReader(open(geo_p, encoding="utf-8")) if g["protection"] == "national" and g["lat"]]
by_state = {}
for g in geo:
    by_state.setdefault(g["state"], []).append(g)

rows = list(csv.DictReader(open(asi_p, encoding="utf-8")))
used, hits = set(), 0
for r in rows:
    st = STATE_FIX.get(r["state"], r["state"])
    r["state"] = st
    best, score = None, 0.0
    place = toks(r["locality"]) | toks(r["district"])
    name = toks(r["name"])
    for g in by_state.get(st, []):
        gt = toks(g["name"]) | toks(g["district"])
        ov_place = len(place & gt) / (len(place) or 1)
        ov_name = len(name & gt) / (len(name) or 1)
        sim = SequenceMatcher(None, r["name"].lower()[:60], g["name"].lower()[:60]).ratio()
        s = 0.45 * ov_place + 0.25 * ov_name + 0.30 * sim
        if g["asi_id"] in used:
            s -= 0.15
        if s > score:
            best, score = g, s
    if best and score >= 0.42:
        r.update(lat=best["lat"], lon=best["lon"], wikidata=best["wikidata"], wd_asi_id=best["asi_id"],
                 geo_match_score=round(score, 2))
        used.add(best["asi_id"]); hits += 1
    else:
        r.update(lat="", lon="", wikidata="", wd_asi_id="", geo_match_score=round(score, 2) if best else "")
    loc = r["locality"]
    r["parse_flag"] = "check_name_locality_split" if (len(loc.split()) > 3 or loc[:1].islower() or loc.endswith(",")) else ""

with open(out, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print(f"{hits}/{len(rows)} matched ({hits/len(rows):.0%})")
