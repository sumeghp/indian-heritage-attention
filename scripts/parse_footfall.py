"""Parse Table 4.2.3 (India Tourism Data Compendium 2025): visitors to each ASI ticketed monument, FY 2023-24 & 2024-25."""
import csv, re, sys

src, out = sys.argv[1], sys.argv[2]
L = open(src, encoding="utf-8").read().splitlines()
start = next(i for i, l in enumerate(L) if "Table 4.2.3 : Number of Visitors" in l)
end = next(i for i in range(start, len(L)) if "Grand Total" in L[i])

NUM = re.compile(r"^-?[\d,]+(?:\.\d+)?$|^-$|^NA$")
skip = re.compile(r"Table 4\.2\.3|S\.No\.|^\s*Monuments\s*$|Domestic\s+Foreign|^\s*\d{3}\s*$|DOMESTIC TOURISM|Name of the|2024-25/2023-24")

CIRCLES = {"Agra", "Lucknow", "Jhansi", "Sarnath", "Thrissur", "Chennai", "Thiruchirapalli", "Tiruchirapalli", "Bhopal",
           "Jabalpur", "Dharwad", "Hampi", "Bangalore", "Bengaluru", "Raiganj", "Kolkata", "Rajkot", "Vadodara", "Bhubaneswar",
           "Aurangabad", "Mumbai", "Nagpur", "Chandigarh", "Delhi", "Guwahati", "Goa", "Hyderabad", "Jaipur", "Jodhpur",
           "Leh", "Patna", "Raipur", "Shimla", "Srinagar", "Amaravati", "Puri", "Leh Mini Circle"}
rows, subtotals, circle, cur, after_total = [], {}, None, None, True

def flush():
    global cur
    if cur:
        toks = cur["toks"]
        isdec = lambda t: re.match(r"^-?\d+\.\d+$", t) is not None
        iscnt = lambda t: re.match(r"^[\d,]+$|^-$|^NA$", t) is not None
        g = [i for i, t in enumerate(toks) if isdec(t)]
        lim = g[0] if g else len(toks)                      # counts sit just before the growth rates
        cnt = [i for i in range(lim) if iscnt(toks[i])][-4:]
        drop = set(cnt) | set(g) | {i for i in range(lim, len(toks)) if iscnt(toks[i])}
        vals = [toks[i] for i in cnt]
        words = [t for i, t in enumerate(toks) if i not in drop]
        def v(x):
            return "" if x in ("-", "NA") else int(x.replace(",", ""))
        rows.append({"sl_no": cur["sl"], "circle": cur["circle"], "monument": " ".join(words),
                     "domestic_2023_24": v(vals[0]) if len(vals) > 0 else "", "foreign_2023_24": v(vals[1]) if len(vals) > 1 else "",
                     "domestic_2024_25": v(vals[2]) if len(vals) > 2 else "", "foreign_2024_25": v(vals[3]) if len(vals) > 3 else ""})
    cur = None

for l in L[start:end + 1]:
    s = l.strip()
    if not s or skip.search(l) or s == "continued...":
        continue
    if s.startswith("Total") or s.startswith("Grand Total"):
        flush()
        nums = [int(x.replace(",", "")) for x in re.findall(r"-?\d[\d,]*", s)[:4]]
        subtotals["__grand__" if s.startswith("Grand") else circle] = nums
        after_total = True
        continue
    m = re.match(r"^(\d{1,3})\s+(.*)$", s)
    if m and 1 <= int(m.group(1)) <= 160 and not re.match(r"^\d+\s*$", s):
        flush()
        cur = {"sl": int(m.group(1)), "circle": circle, "toks": m.group(2).split()}
        after_total = False
        continue
    counts_done = cur is not None and sum(1 for t in cur["toks"] if re.match(r"^-?\d+\.\d+$", t)) >= 1
    if (s in CIRCLES and s != circle and (after_total or counts_done)) or (after_total and not re.search(r"\d", s) and s not in CIRCLES and cur is None):
        circle = s  # circle heading follows a Total line
        continue
    if cur:
        cur["toks"] += s.split()
flush()

with open(out, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

# --- checks against the table's own subtotals
bad = 0
for c, tot in subtotals.items():
    rs = rows if c == "__grand__" else [r for r in rows if r["circle"] == c]
    sums = [sum(r[k] or 0 for r in rs) for k in ("domestic_2023_24", "foreign_2023_24", "domestic_2024_25", "foreign_2024_25")]
    if sums != tot:
        bad += 1; print("MISMATCH", c, sums, tot)
print(len(rows), "rows,", len(subtotals) - 1, "circle subtotals,", "all subtotals match" if not bad else f"{bad} mismatches")
