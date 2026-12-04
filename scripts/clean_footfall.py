"""Post-process parsed footfall table: tidy names, current circle (Puri split), totals, notes."""
import csv, re, sys

src, out = sys.argv[1], sys.argv[2]
r = list(csv.DictReader(open(src, encoding="utf-8")))
FOOT = re.compile(r"\s*(Ministry of Tourism|Government of India|DOMESTIC TOURISM|Domestic Tourism)\s*")
ALIAS = {"Thiruchirapalli": "Tiruchirapalli", "Bengaluru": "Bangalore", "Leh Mini Circle": "Leh"}
PURI = ("Konarak", "Ratnagiri", "Lalitgiri")  # Puri circle was carved out of Bhubaneswar; MoT still reports them together
for x in r:
    n = FOOT.sub(" ", x["monument"]).replace(" - -", " ")
    x["monument"] = re.sub(r"\s+", " ", n).strip().rstrip(",")
    x["circle"] = ALIAS.get(x["circle"], x["circle"])
    x["circle_current"] = "Puri" if any(k in x["monument"] for k in PURI) else x["circle"]
    for y in ("2023_24", "2024_25"):
        d, f = x[f"domestic_{y}"], x[f"foreign_{y}"]
        x[f"total_{y}"] = "" if d == "" else int(d) + int(f)
    x["note"] = "no data reported" if x["domestic_2023_24"] == "" else ""
F = ["sl_no", "circle", "circle_current", "monument", "domestic_2023_24", "foreign_2023_24", "total_2023_24",
     "domestic_2024_25", "foreign_2024_25", "total_2024_25", "note"]
with open(out, "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=F, extrasaction="ignore"); w.writeheader(); w.writerows(r)
print(len(r), "rows;", sum(1 for x in r if x["circle_current"] == "Puri"), "re-assigned to Puri")
