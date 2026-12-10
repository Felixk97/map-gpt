# Marauder's Map RC175 — consolidated overnight source

Base: supplied RC174 Dec10 overnight 15 archive; earlier verified GitHub RC174 commit 8f2aa407ce601da7b8afdf852d359d9e37e27ec6 remains unchanged.

- Preserves overnight map graphics recovery, offline GPS re-centering, weather/mobile layout, public transport walking and wheelchair improvements.
- Adds a foreground GPS acquisition watchdog: if the first provider reading is silent for eight seconds, a single bounded retry watch starts; the total acquisition remains limited to 24 seconds. An obsolete journey cancels a pending acquisition within a 250 ms check even when the GPS provider sends nothing. Late callbacks cannot mutate the origin or replace the status of an edited route. Permission refusal stops the old offline watcher. A successful offline recenter now reports success directly.
- Adds four deterministic unit tests for silent-provider retry, journey edit cancellation, denied permission, timeout cleanup and ignored late callbacks. Includes the existing dedicated graphics-recovery browser fixture in normal Android CI and optional browser self-test.
- Android staged UI and version identifiers advanced to RC175; deployed website RC135 remains unchanged. Manual offline map downloads remain paused.

Local verification: 580/580 Node checks, all 17 Android synthetic/pure Java stages, public preflight (12 pages, 71 cache files, 222 references). Local full Chromium/MapLibre is not verified because the pinned distribution is unavailable. APK compilation, Android permissions and physical navigation still require verification. This is source, not an APK. Historical imported-ci workflow copies are excluded from this import archive because the existing repository retains them; active workflow source remains included.
