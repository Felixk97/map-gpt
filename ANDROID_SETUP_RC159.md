# RC159 — Saved package download handoff reliability

Based directly on RC158. Hosted web files, map data and deployment configuration remain unchanged.

- Optional Amap and local terrain upgrade controls are tied to the current package revision, its stored metadata and presence of every listed section. This is a presence check, not a full integrity audit or proof of geographic coverage.
- The controls are disabled during refresh, open map viewing, backgrounding and unvalidated network connectivity. Amap handoff rechecks stored metadata and section presence before opening its manager; duplicate clicks and late checks are suppressed. An incomplete or removed package must be refreshed or repaired first.
- The terrain detail and Amap city downloads remain independent, user-confirmed operations. The local terrain upgrade is not a DEM tile download; the enhanced viewer retains its existing separate DEM download controls.
- Native routing remains optional comparison-only; the existing offline router remains authoritative. No active journey transfer or automatic provider download has been added.

Build prerequisites and signing: follow ANDROID_SETUP_RC156.md. No keys included. Gradle, Android SDK 35 and bundled MapLibre are unavailable in this environment, so compilation, actual storage, live Malaysian SDK entitlement and rendering remain unverified. No live API requests or deployments were made.
