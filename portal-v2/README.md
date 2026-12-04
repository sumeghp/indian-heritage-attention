# Portal v2: Protected Monuments and Visitors in India (3D)

Same data as `../portal` (v1), shown as a full-screen three.js scene styled as a calm study model: ink points on a cool grey ground, matte ultramarine blocks, no glow. Text appears only on click, hover or the "?" button.

- Scale: 1,84,000 particles packed as nested spheres of true volume; each click strips an outer layer down to the 145 ticketed sites.
- Map: the particles settle on monument coordinates to draw India; ticketed sites rise as matte blocks (height = visits 2024-25). Drag to orbit, scroll to zoom, hover/click a column.
- Skyline: the columns line up from most to least visited: the long tail as a horizon. Hover shows the running share of all visits.
- Forgotten: draws a protected monument more than 5 km from any ticketed site; the view moves to it and marks it with a pin.

Built with three.js 0.160.0 and OrbitControls, bundled into vendor/three-bundle.js so the page needs no CDN. Needs WebGL.
Live at https://sumeghp.github.io/india-monuments-visitors/portal-v2/
Preview locally: `cd portal-v2 && python3 -m http.server 8000`, then open http://localhost:8000.
Data files are copies of `../portal/data/monuments.json` and `ticketed.json` (rebuild with `scripts/build_portal_data.py`, then copy).
Not yet in v2: the Care chapter (ASI circles: staff, spending) from v1.
