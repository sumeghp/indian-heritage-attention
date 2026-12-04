"""Link ticketed monuments (footfall table) to the ASI register row + coordinates, within the same circle."""
import csv, re, sys
from difflib import SequenceMatcher

foot_p, asi_p, wd_p, out = sys.argv[1:5]
STOP = {"the", "of", "and", "at", "in", "on", "with", "group", "monuments", "monument", "ancient", "site", "remains",
        "distt", "district", "temple", "temples", "fort", "caves", "cave", "buddhist", "old", "including", "known", "as"}

def toks(s):
    return {t for t in re.sub(r"[^a-z0-9 ]", " ", (s or "").lower()).split() if len(t) > 2 and t not in STOP}

asi = list(csv.DictReader(open(asi_p, encoding="utf-8")))
wd = [w for w in csv.DictReader(open(wd_p, encoding="utf-8")) if w["protection"] == "national" and w["lat"]]
foot = list(csv.DictReader(open(foot_p, encoding="utf-8")))

def score(a, b_name, b_place=""):
    ta, tb = toks(a), toks(b_name) | toks(b_place)
    ov = len(ta & tb) / (len(ta) or 1)
    return 0.6 * ov + 0.4 * SequenceMatcher(None, a.lower()[:50], b_name.lower()[:50]).ratio()

for f in foot:
    circ = f["circle_current"]
    cands = [a for a in asi if a["circle"].replace(" Circle", "").replace("Leh Mini-circle", "Leh").replace("Tiruchirapalli", "Tiruchirapalli") == circ]
    best = max(cands, key=lambda a: score(f["monument"], a["name"], a["locality"] + " " + a["district"]), default=None)
    s = score(f["monument"], best["name"], best["locality"] + " " + best["district"]) if best else 0
    f["asi_state"] = best["state"] if best else ""
    f["asi_sl_no"] = best["sl_no"] if best else ""
    f["asi_name"] = best["name"] if best else ""
    f["asi_district"] = best["district"] if best else ""
    f["asi_match_score"] = round(s, 2)
    # coordinates: prefer a direct Wikidata name match anywhere in the same state, else the register's linked coords
    st = f["asi_state"]
    w = max((x for x in wd if x["state"] == st), key=lambda x: score(f["monument"], x["name"], x["district"]), default=None)
    ws = score(f["monument"], w["name"], w["district"]) if w else 0
    if w and ws >= 0.45:
        f["lat"], f["lon"], f["wikidata"], f["geo_source"] = w["lat"], w["lon"], w["wikidata"], f"wikidata_name_match({ws:.2f})"
    elif best and best.get("lat"):
        f["lat"], f["lon"], f["wikidata"], f["geo_source"] = best["lat"], best["lon"], best.get("wikidata", ""), "via_register:" + best["geo_quality"]
    else:
        f["lat"] = f["lon"] = f["wikidata"] = ""; f["geo_source"] = ""

with open(out, "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(foot[0])); w.writeheader(); w.writerows(foot)
low = [f for f in foot if f["asi_match_score"] < 0.45]
print(f"linked {len(foot)}; low-confidence register matches: {len(low)}; with coords: {sum(1 for f in foot if f['lat'])}")
for f in low:
    print(f"  {f['monument'][:45]:45} -> {f['asi_name'][:45]} ({f['asi_match_score']})")
