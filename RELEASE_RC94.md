# RC94 — Building inspection and terrain readiness

- Normalize saved numeric height properties for the vector renderer without rewriting downloaded data. Invalid heights are flat; optional 6 m illustrative estimates remain opt-in. 3D is off by default. If there is no usable height, do not tilt the map as if 3D were available.
- Map layers > Inspect 3D focuses a loaded building with a usable height at close zoom. Map diagnostics exports aggregate counts, zoom/pitch, renderer-reported extrusion hits and terrain grid coverage; it does not include coordinates, map name or route data. Render hits are not proof that visible facades rendered correctly.
- The local preparation service reports whether elevation preparation is enabled and its dependencies are available. Add terrain displays a specific setup error rather than starting a doomed preparation job.
- The existing terrain view is surface shading and contours, not a true elevation-displaced navigation surface. Actual terrain needs a usable saved elevation grid.
- For local testing, after reviewing the Copernicus GLO-30 license (https://documentation.dataspace.copernicus.eu/APIs/SentinelHub/Data/DEM/resources/license/License-COPDEM-30.pdf), stop the server and start with `--auto-terrain`. This requires a Malaysian PBF source, Osmium, Node, curl, rasterio and numpy (unless supplying existing local elevation grids). The server does not enable downloads without explicit opt-in.
- All RC93 functionality retained; no data migration or deployment changes.
- Verification: JS regression suite, six terrain job/readiness tests, simulated browser diagnostics, highlight, connectivity and rail guidance. No actual WebGL or remote DEM test; device and Seputeh data required.
