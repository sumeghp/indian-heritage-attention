# Portal: Protected Monuments and Visitors in India

Interactive companion to the heritage-attention paper.

- `index.html`: the whole page (HTML, CSS and JavaScript in one file)
- `data/*.json`: compact copies of the CSVs in `../data`, built for the page:
  - `monuments.json`: the 3,698 ASI-protected monuments (name, locality, district, state, circle, lat, lon, location quality, Wikidata id, ticketed flag)
  - `ticketed.json`: the 145 ticketed monuments with Indian and foreign visitors, 2023-24 and 2024-25
  - `circles.json`: the 38 ASI circles (protected, staff, spending, visits)

Live at https://sumeghp.github.io/india-monuments-visitors/portal/
To preview it locally: `cd portal && python3 -m http.server 8000`, then open http://localhost:8000.
(Opening index.html straight from Finder won't load the data, because browsers block file:// fetches.)

Design: one chapter on screen at a time (Scale · Crowds · Map · Care · Forgotten · Sources, also reachable as #scale, #crowds …).
Each chapter is one large figure; explanations appear only when the visitor clicks a shape or the "?" button.

- Scale: true-area squares; click one for its count and note, step with Back/Next.
- Crowds: ranked bars with a cumulative-share line; move along it for "top N take X%", click a bar for that monument.
- Map: India drawn only by monument locations; ticketed sites grow in, sized by visits; click any dot for details.
- Care: ASI circles; switch the measure (visits, spend per monument, staff per monument, vacant posts); circles animate; Table toggle.
- Forgotten: draws a random protected monument more than 5 km from any ticketed site.

In monuments.json the last field of each row is 1 if the monument has no location or lies within 5 km of a ticketed site.
