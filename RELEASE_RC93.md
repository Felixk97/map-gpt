# Marauder’s Map 1.0 RC93

Consolidated MacBook feedback update based on RC92.

- Independent Explore category selections, per-category results, smaller remote searches, local data first, bounded fallback retry, five-minute in-memory cache.
- Visible version in main and offline map headers. Removed Waze/Google Maps outward links and passenger fare interfaces; driving toll references remain.
- Prefer highways ranks already-returned routes using reported motorway classes; not a separate highway-forced routing service. Provider coverage and toll prices remain incomplete.
- Saved map selector exposed in full-screen offline viewer. Prefer current coverage, last saved area, or sole saved map. Online recovery returns automatically when safe; active navigation is protected. Offline index startup uses the saved map manager.
- Consistent offline shortcut grid; collapsible vector layers. Selected street drawn with orange line and white outline in Canvas and vector renderers. Zoom closer when selecting a street.
- Rail reference alternatives include both Maluri–Universiti itineraries. Scheduled results retain separate unverified rail-only alternatives. Station names are more visible on network and selected rail journeys. No live train timing added.
- 3D camera zoom/pitch adjusted; actual footprints with mapped height or explicitly enabled illustrative heights are required. Actual WebGL extrusion and downloaded terrain not verified. Terrain requires a valid saved elevation grid, source data, and successful preparation. Existing maps are kept during terrain upgrades. If consenting to optional Copernicus elevation downloads, start with --auto-terrain and use Manage maps > Add terrain. Amap and deployment unchanged.

Validation: 355 JavaScript checks (including new Maluri alternative and removed-UI checks), five selected browser simulation scripts, public preflight (69 cached resources), clean install and upgrade with a local data test file retained. Actual online providers, user IndexedDB data, physical GPS, WebGL and elevation acquisition not verified. Two older cache-version expectations were updated. Retest on MacBook before field use.
