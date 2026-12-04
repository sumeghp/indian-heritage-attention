"""Wikidata monuments with ASI IDs -> clean geo layer (one row per ASI ID), national + state protected."""
import csv, re, sys

src, out = sys.argv[1], sys.argv[2]
STATE = {"AP": "Andhra Pradesh", "AR": "Arunachal Pradesh", "AS": "Assam", "BR": "Bihar", "CT": "Chhattisgarh",
         "DD": "Daman & Diu", "DL": "Delhi", "GA": "Goa", "GJ": "Gujarat", "HP": "Himachal Pradesh", "HR": "Haryana",
         "JH": "Jharkhand", "JK": "Jammu & Kashmir", "KA": "Karnataka", "KL": "Kerala", "LA": "Ladakh",
         "MH": "Maharashtra", "ML": "Meghalaya", "MN": "Manipur", "MP": "Madhya Pradesh", "MZ": "Mizoram",
         "NL": "Nagaland", "OR": "Odisha", "OD": "Odisha", "PB": "Punjab", "PY": "Puducherry", "RJ": "Rajasthan",
         "SK": "Sikkim", "TG": "Telangana", "TN": "Tamil Nadu", "TR": "Tripura", "UP": "Uttar Pradesh",
         "UT": "Uttarakhand", "UK": "Uttarakhand", "WB": "West Bengal", "CH": "Chandigarh", "DN": "Dadra & Nagar Haveli"}

by = {}
for r in csv.DictReader(open(src, encoding="utf-8")):
    k = r["asiId"].strip()
    if k not in by:
        by[k] = {"qid": r["item"].rsplit("/", 1)[-1], "name": r["itemLabel"], "district": r["distLabel"],
                 "coord": r["coord"]}
    elif not by[k]["coord"] and r["coord"]:
        by[k]["coord"] = r["coord"]

rows = []
for k, v in by.items():
    m = re.match(r"^([NS])-([A-Z]{2})-", k)
    if not m:
        continue
    lat = lon = ""
    c = re.match(r"Point\(([-\d.]+) ([-\d.]+)\)", v["coord"] or "")
    if c:
        lon, lat = round(float(c.group(1)), 5), round(float(c.group(2)), 5)
        if not (6 <= lat <= 37.5 and 68 <= lon <= 98):  # outside India's bounding box
            lat = lon = ""
    rows.append({"asi_id": k, "protection": "national" if m.group(1) == "N" else "state",
                 "state": STATE.get(m.group(2), m.group(2)), "is_component": bool(re.search(r"-[a-z]$", k)),
                 "name": v["name"], "district": v["district"], "lat": lat, "lon": lon, "wikidata": v["qid"]})
rows.sort(key=lambda r: r["asi_id"])
with open(out, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
n = [r for r in rows if r["protection"] == "national"]
s = [r for r in rows if r["protection"] == "state"]
print("national", len(n), "geo", sum(1 for r in n if r["lat"] != ""), "| state", len(s), "geo", sum(1 for r in s if r["lat"] != ""))
