# RC171 Night 3 — startup checks on Android
Cumulative private RC171 source. No new compiled APK.

While the staged map is opening, rapid MapLibre render and idle events share one sample of the rendered pixels every 200 ms. The last quiet frame still gets checked, and the initial load and timeout checks still run immediately. A blank map is not treated as ready. Normal web and hidden offline-download components are unchanged.

Verified the staged Android entry in Chromium with simulated cached tiles and GPS. A deterministic staged-script test also verified 200 rapid callbacks yielded five inspections in one second, idle completion, an offline last-moment valid frame, blank rejection, and fallback. No physical battery, WebView, or live Amap result.
