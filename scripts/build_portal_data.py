"""Build the portal's compact JSON files from data/*.csv. Run from the project root: python3 scripts/build_portal_data.py"""
import csv, json, os

D = "portal/data/"
os.makedirs(D, exist_ok=True)
asi = list(csv.DictReader(open("data/asi_protected_monuments_geo.csv", encoding="utf-8")))
tk = list(csv.DictReader(open("data/ticketed_monuments_geo.csv", encoding="utf-8")))

# last field: 1 if the monument has no location or lies within 5 km of a ticketed site (kept out of the "Forgotten" draw)
import math
KM = lambda a, b, c, d: 12742 * math.asin(math.sqrt(math.sin((c - a) * math.pi / 360) ** 2 + math.cos(a * math.pi / 180) * math.cos(c * math.pi / 180) * math.sin((d - b) * math.pi / 360) ** 2))
TLL = [(float(t["lat"]), float(t["lon"])) for t in tk if t["lat"]]
states = sorted({a["state"] for a in asi}); circles = sorted({a["circle"] for a in asi})
Q = {"exact_likely": 3, "same_place_likely": 2, "approximate_town": 1, "district_centroid": 0, "": -1}
rows = []
for a in asi:
    lat = round(float(a["lat"]), 3) if a["lat"] else None
    lon = round(float(a["lon"]), 3) if a["lon"] else None
    rows.append([a["name"], a["locality"], a["district"], states.index(a["state"]), circles.index(a["circle"]),
                 lat, lon, Q[a["geo_quality"]], a["wikidata"],
                 0 if lat is not None and all(KM(lat, lon, x, y) > 5 for x, y in TLL) else 1])
json.dump({"states": states, "circles": circles, "rows": rows}, open(D + "monuments.json", "w"), separators=(",", ":"), ensure_ascii=False)

num = lambda t, k: int(t[k]) if t[k] else None
T = [{"n": t["monument"], "c": t["circle_current"], "s": t["asi_state"],
      "d23": num(t, "domestic_2023_24"), "f23": num(t, "foreign_2023_24"), "d24": num(t, "domestic_2024_25"), "f24": num(t, "foreign_2024_25"),
      "lat": float(t["lat"]) if t["lat"] else None, "lon": float(t["lon"]) if t["lon"] else None, "g": t["geo_confidence"], "w": t["wikidata"]}
     for t in tk]
json.dump(T, open(D + "ticketed.json", "w"), separators=(",", ":"), ensure_ascii=False)

def v(x):
    return None if x in ("", "None") else (float(x) if "." in x else int(x))
P = [{"c": c["circle"], "pm": v(c["protected_monuments"]), "st": v(c["staff_in_position"]), "ss": v(c["staff_sanctioned"]),
      "sp": v(c["conservation_exp_2024_25_cr"]), "tk": v(c["ticketed_monuments"]), "v": v(c["footfall_2024_25"])}
     for c in csv.DictReader(open("data/asi_circle_panel.csv", encoding="utf-8"))]
json.dump(P, open(D + "circles.json", "w"), separators=(",", ":"))
print("wrote", len(rows), "monuments,", len(T), "ticketed,", len(P), "circles")
