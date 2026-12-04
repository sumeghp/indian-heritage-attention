"""Parse ASI 'Centrally Protected Monuments' list (pdftotext -layout output) into CSV."""
import csv, re, sys

src, out = sys.argv[1], sys.argv[2]
lines = open(src, encoding="utf-8").read().splitlines()

CIRCLE_LINE = re.compile(r"^\s*\(?([A-Z][A-Za-z\- ]+?)\s+(Mini-)?[Cc]ircle\)?\s*$")
ROW = re.compile(r"^(\s*)(\d{1,3})\s*\.?\s+(\S.*)$")
HEADER = re.compile(r"Sl\.?\s*No", re.I)

rows, state, circle = [], None, None
cols = None          # (name_start, loc_start, dist_start)
cur = None
started = False

def split_cols(line):
    """Split a line into (start, text) chunks separated by 2+ spaces."""
    return [(m.start(), m.group().strip()) for m in re.finditer(r"\S+(?: \S+)*", line)]

def place(chunks):
    """Assign chunks to name/locality/district by column position."""
    out = {"name": [], "locality": [], "district": []}
    for pos, txt in chunks:
        if cols is None:
            out["name"].append(txt); continue
        n, l, d = cols
        if pos < (n + l) / 2 and pos < l - 6: out["name"].append(txt)
        elif abs(pos - d) <= abs(pos - l): out["district"].append(txt)
        else: out["locality"].append(txt)
    return out

i = 0
while i < len(lines):
    ln = lines[i]
    if "jurisdiction of" in ln:
        started = True
        rest = ln.split("jurisdiction of", 1)[1].strip()
        j = i + 1
        head = rest
        while j < len(lines) and lines[j].strip() and not HEADER.search(lines[j]) and len(head) < 160:
            head += " " + lines[j].strip(); j += 1
            if ")" in head or head.strip() in ("Manipur", "Meghalaya", "Mizoram", "Nagaland", "Sikkim", "Tripura"):
                break
        head = re.sub(r"\s+", " ", head).strip()
        m = re.match(r"(.*?)\s*\((.*)\)\s*$", head)
        if m and "Circle" in m.group(2):
            state, inside = m.group(1), m.group(2)
            if re.match(r"^U\.?T\.?$", inside.strip()):
                inside = ""
        else:
            state, inside = head, ""
        state = re.sub(r"\s*\(U\.?\s*T\.?\)\s*", "", state).strip() or head
        circs = re.findall(r"([A-Za-z]+(?:\s+Mini)?)[\- ]+[Cc]ircle", inside)
        circle = (circs[0] + " Circle") if len(circs) == 1 else None
        if cur: rows.append(cur); cur = None
        i = j; continue
    if not started:
        i += 1; continue
    if HEADER.search(ln):
        a = ln.find("Name"); b = ln.find("Locality"); c = ln.find("District")
        if a >= 0 and b > a and c > b:
            cols = (a, b, c)
        i += 1; continue
    m = CIRCLE_LINE.match(ln)
    if m and len(ln.strip()) < 40:
        if cur: rows.append(cur); cur = None
        circle = ln.strip().strip("()").strip()
        i += 1; continue
    if not ln.strip() or re.match(r"^\s*\d{1,3}\s*$", ln):
        i += 1; continue
    m = ROW.match(ln)
    if m and (cols is None or m.start(2) < cols[0] - 1):
        if cur: rows.append(cur)
        body = " " * (m.start(3)) + m.group(3)
        p = place(split_cols(body))
        cur = {"state": state, "circle": circle, "sl_no": int(m.group(2)),
               "name": " ".join(p["name"]), "locality": " ".join(p["locality"]),
               "district": " ".join(p["district"])}
    elif cur:
        p = place(split_cols(ln))
        for k in ("name", "locality", "district"):
            if p[k]:
                cur[k] = (cur[k] + " " + " ".join(p[k])).strip()
    i += 1
if cur: rows.append(cur)

NE = {"Manipur": "Aizawl Circle", "Mizoram": "Aizawl Circle", "Tripura": "Aizawl Circle",
      "Meghalaya": "Guwahati Circle", "Nagaland": "Guwahati Circle", "Sikkim": "Raiganj Circle"}
for r in rows:
    if not r["circle"]: r["circle"] = NE.get(r["state"], "")
    r["circle"] = re.sub(r"Leh Mini[\- ]?[Cc]ircle", "Leh Mini-circle", r["circle"])
    for k in ("name", "locality", "district"):
        r[k] = re.sub(r"\s+", " ", r[k]).strip()

with open(out, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=["state", "circle", "sl_no", "name", "locality", "district"])
    w.writeheader(); w.writerows(rows)
print(len(rows), "rows")
