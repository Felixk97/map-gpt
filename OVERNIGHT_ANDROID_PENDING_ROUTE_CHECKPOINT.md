# RC171 Night 5 — keep active guidance if a replacement is interrupted
Cumulative private RC171 source. No compiled APK accompanies this version.

When a replacement route for active driving, walking or cycling guidance is already running and connectivity drops, the stage cancels the request, keeps the route and current GPS watcher, and ignores late results even after reconnect. A later authorized online refresh still works. The previous rule against new offline plans stays in place.

Real staged Chromium used synthetic geometry and GPS, including providers that deliver responses after cancellation. Startup, cached maps and direct offline-route guards were retested. This is not physical Android, live Amap or a claim about initial new searches or ancillary map enrichment.
