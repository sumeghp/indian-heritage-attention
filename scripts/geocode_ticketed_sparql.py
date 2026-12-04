"""Geocode ticketed monuments in batched SPARQL (mwapi EntitySearch); accept only Indian items near their district."""
import csv, json, math, sys, time, urllib.parse, urllib.request

linked_p, queries_p, out = sys.argv[1:4]
UA = {"User-Agent": "heritage-research-script/0.1", "Accept": "application/sparql-results+json"}

def km(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 6371 * 2 * math.asin(math.sqrt(h))

def sparql(qs):
    vals = " ".join('("%s" "%s")' % (k, v.replace('"', "")) for k, v in qs)
    query = """SELECT ?sl ?item ?itemLabel ?coord ?ord WHERE {
      VALUES (?sl ?q) { %s }
      SERVICE wikibase:mwapi { bd:serviceParam wikibase:endpoint "www.wikidata.org"; wikibase:api "EntitySearch";
        mwapi:search ?q; mwapi:language "en"; mwapi:limit "7". ?item wikibase:apiOutputItem mwapi:item. ?ord wikibase:apiOrdinal true. }
      ?item wdt:P17 wd:Q668 ; wdt:P625 ?coord .
      SERVICE wikibase:label { bd:serviceParam wikibase:language "en". }
    }""" % vals
    url = "https://query.wikidata.org/sparql?" + urllib.parse.urlencode({"query": query})
    for attempt in range(3):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90))["results"]["bindings"]
        except Exception as e:
            print("retry", attempt, e); time.sleep(65)
    return []

q = [(r["sl_no"], r["query"]) for r in csv.DictReader(open(queries_p, encoding="utf-8"))]
import os
prev = {r["sl_no"]: r for r in csv.DictReader(open(out, encoding="utf-8"))} if os.path.exists(out) else {}
redo = {"130"}
q_all = q
q = [x for x in q if x[0] in redo or not prev.get(x[0], {}).get("geo_method", "").startswith("wikidata search")]
print("to query:", len(q))
cands = {}
for i in range(0, len(q), 25):
    if i: time.sleep(65)
    for b in sparql(q[i:i + 25]):
        lon, lat = map(float, b["coord"]["value"].replace("Point(", "").rstrip(")").split())
        cands.setdefault(b["sl"]["value"], []).append((int(b["ord"]["value"]), b["item"]["value"].rsplit("/", 1)[-1],
                                                       b["itemLabel"]["value"], (lat, lon)))
    time.sleep(1)

qmap = dict(q_all)
rows = list(csv.DictReader(open(linked_p, encoding="utf-8")))
for r in rows:
    ref = (float(r["lat"]), float(r["lon"])) if r["lat"] else None
    r["geo_method"], r["geo_check_km"] = "", ""
    p = prev.get(r["sl_no"])
    if p and p["geo_method"].startswith("wikidata search") and r["sl_no"] not in redo:
        r.update({k: p[k] for k in ("lat", "lon", "wikidata", "geo_method", "geo_check_km")}); continue
    if r["sl_no"] not in qmap:
        r["lat"] = r["lon"] = r["wikidata"] = ""
        r["geo_method"] = "not geocoded: monument not identifiable from source name"
        continue
    chosen = None
    for o, qid, label, pt in sorted(cands.get(r["sl_no"], [])):
        d = km(pt, ref) if ref else None
        if d is None or d <= 90:
            chosen = (qid, label, pt, d); break
    if chosen:
        r["wikidata"], r["lat"], r["lon"] = chosen[0], round(chosen[2][0], 5), round(chosen[2][1], 5)
        r["geo_method"] = "wikidata search: " + chosen[1]
        r["geo_check_km"] = "" if chosen[3] is None else round(chosen[3], 1)
    else:
        r["geo_method"] = "fallback: " + (r.get("geo_source") or "none")

with open(out, "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
ok = [r for r in rows if r["geo_method"].startswith("wikidata search")]
print(f"wikidata search hits: {len(ok)}/{len(rows)}")
for r in rows:
    print(f'{r["sl_no"]:>3} {r["monument"][:36]:36} | {r["geo_method"][:52]:52} {r["geo_check_km"]}')
