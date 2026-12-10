# Marauder's Map RC174 overnight 1, source only

Base: GitHub development/rc174 commit 8f2aa407ce601da7b8afdf852d359d9e37e27ec6. This private source update is not the existing debug APK and has not been pushed or deployed.

If the map loses its graphics context while the Android location permission dialog is open, a valid permission result now waits briefly for the map to render, then starts location once. An intervening journey edit, connection loss, backgrounding, or starting guidance cannot reuse that pending action. Timeout tells the user to retry. Existing acquisition limits and offline behavior are unchanged.

Verification: actual Chromium/MapLibre, visible Locate button, simulated Android permission/GPS callbacks, genuine WebGL context loss/restoration, cancelled obsolete attempts and duplicate readiness. Full staged map-home browser suite, 572 applicable JavaScript checks and Android workspace staging passed. No native Java parity/build, physical Android location or live provider testing.
