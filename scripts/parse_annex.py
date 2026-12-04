"""Parse PIB (Mar 2026) Parliament annexures I, II, IV: circle-wise protected count, staff, conservation spend."""
import csv, re, sys

def circle_rows(path, ncols):
    """Return {circle: [numbers]} from a layout text where rows begin with a circle name (may wrap)."""
    lines = open(path, encoding="utf-8").read().splitlines()
    out, pending = {}, None
    for ln in lines:
        s = re.sub(r"^\s*\d+\.\s+", "", ln).strip()
        if not s:
            continue
        nums = re.findall(r"\d+(?:\.\d+)?", s)
        name = re.split(r"\s{2,}|\s(?=\d)", s)[0].strip()
        if len(nums) >= ncols and re.match(r"[A-Za-z]", name):
            out[name] = [float(x) for x in nums[-ncols:]] if "." in s else [int(x) for x in nums[-ncols:]]
            pending = name
        elif pending and re.fullmatch(r"[A-Za-z\- ]*Circle", s) and "Circle" not in pending:
            out[pending + " Circle"] = out.pop(pending)
            pending = None
    return out

ALIAS = {"Aurangaba": "Aurangabad", "Bhubanesw": "Bhubaneswar", "Tiruchirapal": "Tiruchirapalli",
         "Trichy": "Tiruchirapalli", "Srinagar circle": "Srinagar", "Leh (mini-circle)": "Leh", "Leh (mini-)": "Leh"}
def norm(c):
    c = re.sub(r"\s+", " ", c).replace("Circle", "").strip()
    c = ALIAS.get(c, c)
    return {"Leh Mini-circle": "Leh", "Leh Mini- circle": "Leh", "Leh Mini": "Leh"}.get(c, c).replace(" Mini-circle", "").replace(" Mini-", "")

raw, outdir = sys.argv[1], sys.argv[2]
a1 = circle_rows(f"{raw}/a1.txt", 1)
a2 = circle_rows(f"{raw}/a2.txt", 8)
a4 = circle_rows(f"{raw}/a4.txt", 6)
fp = {norm(r["circle"]): r for r in csv.DictReader(open(f"{outdir}/asi_circle_footfall.csv"))}

keys = sorted({norm(k) for k in list(a1) + list(a2) + list(a4) if "Total" not in k and "Directorate" not in k})
rows = []
for k in keys:
    g1 = next((v for kk, v in a1.items() if norm(kk) == k), [None])
    g2 = next((v for kk, v in a2.items() if norm(kk) == k), [None] * 8)
    g4 = next((v for kk, v in a4.items() if norm(kk) == k), [None] * 6)
    f = fp.get(k, {})
    rows.append({
        "circle": k,
        "protected_monuments": g1[0],
        "staff_sanctioned": g2[0], "staff_in_position": g2[1], "staff_vacancies": g2[2],
        "conservation_alloc_2023_24_cr": g4[0], "conservation_exp_2023_24_cr": g4[1],
        "conservation_alloc_2024_25_cr": g4[2], "conservation_exp_2024_25_cr": g4[3],
        "conservation_alloc_2025_26_cr": g4[4], "conservation_exp_2025_26_to_jan_cr": g4[5],
        "ticketed_monuments": f.get("ticketed_monuments", ""),
        "footfall_2022_23": f.get("footfall_2022_23", ""), "footfall_2023_24": f.get("footfall_2023_24", ""),
        "footfall_2024_25": f.get("footfall_2024_25", ""), "footfall_2025_26_to_jan": f.get("footfall_2025_26_to_jan", ""),
    })
with open(f"{outdir}/asi_circle_panel.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print(len(rows), "circles")
for r in rows:
    print(r["circle"], r["protected_monuments"], r["staff_in_position"], r["conservation_exp_2024_25_cr"], r["footfall_2024_25"])
