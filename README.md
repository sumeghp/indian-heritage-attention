# Protected Monuments and Visitors in India

Dataset, scripts and an interactive site on which parts of India's protected heritage are documented, protected, funded and visited.

**Site:** https://sumeghp.github.io/india-monuments-visitors/ ([2D version](https://sumeghp.github.io/india-monuments-visitors/portal/) · [3D version](https://sumeghp.github.io/india-monuments-visitors/portal-v2/))

Dataset v0.1, 5 December 2026.

Built from official Government of India sources, with Wikidata used only for coordinates.

## Repository layout

- `data/`: the clean CSVs (below)
- `raw/`: the source PDFs and Wikidata download, with text extracts
- `scripts/`: parsers and builders that turn `raw/` into `data/` and the site's JSON
- `portal/`: the interactive site (2D) · `portal-v2/`: the 3D version

## Files (`data/`)

| File | Rows | What one row is |
|---|---|---|
| `headline_figures.csv` | 10 | A national figure (documented → published → protected → ticketed → visits), with source |
| `asi_protected_monuments_geo.csv` | 3,698 | One centrally protected monument/site on the official ASI list, with coordinates where found |
| `asi_protected_monuments.csv` | 3,698 | Same list, parsed text only (no geo columns) |
| `asi_circle_panel.csv` | 38 | One ASI circle: protected count, staff, conservation money, ticketed count, footfall (4 years) |
| `asi_circle_footfall.csv` | 34 | One circle's ticketed footfall as reported to Parliament (2022-23 to Jan 2026) |
| `monument_footfall_2023_25.csv` | 145 | One ticketed monument: domestic and foreign visitors, FY 2023-24 and 2024-25 |
| `ticketed_monuments_geo.csv` | 145 | Same, plus link to the ASI list row and coordinates with a confidence label |
| `nmma_state_published.csv` | 26 | One state: NMMA built-heritage and antiquity records published online (July 2025) |
| `wikidata_monuments_geo.csv` | 7,771 | Wikidata items carrying an ASI monument ID (national "N-" and state "S-" protected) |

## Sources

1. **ASI list of Centrally Protected Monuments**, state-wise and circle-wise. `asi.nic.in/pdf/CPM_List.pdf` (142 pages). Total 3,698.
2. **Parliament reply, March 2026** (PIB, `static.pib.gov.in/.../2026/mar/doc2026330836{201,301,401,501}.pdf`), four annexures by circle:
   I protected monuments (total 3,686) · II staff sanctioned / in position / vacant · III footfall at ticketed monuments 2022-23 to Jan 2026 · IV conservation allocation and expenditure 2023-24 to Jan 2026.
3. **India Tourism Data Compendium 2025**, Ministry of Tourism, Table 4.2.3 (pp. 203–212), *Number of Visitors to Centrally Protected Ticketed Monuments, 2023-24 & 2024-25*.
   Official copy: `data.tourism.gov.in/mrd/Uploads/tourism_data/India Tourism Data Compendium 2025_1.pdf`.
4. **Lok Sabha Unstarred Question 1177**, answered 28.07.2025: NMMA records published on its website, by state.
5. **PIB Backgrounder (PRID 2274401)**: NMMA documentation totals as of March 2026.
6. **Wikidata** (CC0): items with property P1371 (ASI monument ID), queried 5 Dec 2026, for coordinates only.

## Checks done

- ASI list: parsed count equals the PDF's own totals for every circle and state (3,698; 38 circles).
- Monument footfall: all 30 circle subtotals and the grand total printed in Table 4.2.3 are reproduced exactly from the parsed rows.
- Monument footfall vs Parliament (circle totals): 2023-24 matches exactly for 31 of 33 circles once Puri is separated from Bhubaneswar (Jhansi and Vadodara differ; see known issues).
- NMMA published counts sum exactly to the stated totals (11,406 and 12,41,348).

## Known issues (read before analysis)

- **Two "protected" totals.** The ASI list has 3,698; Parliament's March 2026 reply says 3,686. Use the list for monument-level work and the reply for circle-level ratios, and say which.
- **Documented vs published (NMMA).** NMMA reports 1.84 lakh built-heritage records documented but only 11,406 published online. This gap is itself a finding; do not mix the two.
- **Puri circle.** The Tourism Ministry still counts Konark, Ratnagiri and Lalitgiri under Bhubaneswar. `circle_current` reassigns them to Puri; with that, sums match Parliament exactly.
- **Amaravati 2024-25 footfall** is printed as 34,885 in the Parliament reply; the Compendium gives 340,885. Corrected in both circle files, with a note.
- **2024-25 revisions.** For Delhi, Mumbai, Aurangabad, Sarnath, Vadodara and Jhansi, the March 2026 Parliament figures differ from the Sept 2025 Compendium (2023-24 for Jhansi and Vadodara too). Likely later revision; both are kept, in different files.
- **Ticketed count.** Parliament says 143 ticketed monuments; the Compendium lists 145 (Agra 9 vs 8; Thrissur 4 vs 3, Mattancherry has no data).
- **Row 9 "Mausoleum" (Agra circle, ~5.9 lakh visits)** cannot be identified from the source name. It is kept, but not located.
- **Name/locality split.** About 4% of rows on the ASI list may have part of the name in `locality` (justified PDF columns). These are flagged `parse_flag = check_name_locality_split`.
- **Coordinates for the ASI list** come from fuzzy matching to Wikidata within each state. `geo_quality`:
  `exact_likely` (1,425) · `same_place_likely` (639) · `approximate_town` (342) · `district_centroid` (1,105, mean of matched monuments in the same district) · blank (187).
  Use only the first two for point-level claims; all four are fine for district-level maps.
- **Coordinates for ticketed monuments** (`geo_confidence`): `confirmed_name_search` (102) · `strong_name_match` (11) · `approximate_district` (30) · `not_located` (2).
- **Wikidata IDs** follow an older ASI numbering (before circles were split), so they cannot be joined to the current list by number.

## Reproducing

`raw/` holds the downloaded PDFs and text; `scripts/` holds the parsers. Order:
`parse_cpm.py` → `parse_annex.py` → `build_geo.py` → `link_geo.py` → `parse_footfall.py` → `clean_footfall.py` → `link_ticketed.py` → `geocode_ticketed_sparql.py` → `build_portal_data.py` (then copy `portal/data/*.json` into `portal-v2/data/`).
Wikidata was under a 1-request-per-minute limit on 5 Dec 2026; rerunning the geocoder later may locate more monuments.

## Licence notes

Government of India publications are generally open under the National Data Sharing and Accessibility Policy; check each source's terms and cite them. Wikidata is CC0.
