# RC154 — Native comparison responsiveness and cancellation

Based directly on RC153. The public web application stays at RC135; no web data, Netlify settings, Amap credentials or offline packages were changed.

## What changed

- Native comparison cancellation travels over the existing origin-targeted local WebMessagePort. Turning off comparison, changing the route, closing the planner, or a timeout cancels the old job cooperatively. No file, GPS or network permissions were added.
- A single native worker and one pending slot retain only the latest request. Page navigation invalidates outstanding jobs; obsolete replies cannot clear the current job or update a new page. The four-second cooperative native computation limit remains.
- The native graph message uses bounded token parsing instead of Scanner; graph node, edge and restriction limits are applied earlier during diagnostic conversion. Invalid path replies cannot be reported as matching paths.
- The opt-in comparison remains OFF by default. The JavaScript router is authoritative; no native route is applied to guidance. Diagnostic graph preparation still runs in the route worker and may add overhead for eligible graphs.

## Device workflow

Follow RC153 and RC139 setup instructions. On the installed APK, select two endpoints in a saved driving map, enable Compare native route (experimental), and calculate. Disable comparison or change the route during a pending comparison, then enable it and calculate again. Confirm that a cancelled result never appears, the newest comparison can complete, and the JavaScript route stays available to save. Check timeout and closed-page behaviour with diagnostic instrumentation if needed. Compare local, motorway and toll options on actual downloaded graphs. Do not use native outputs for guidance yet.

Run `python3 android/build-release.py --check-only` to inspect prerequisites without entering credentials. A signed APK still needs Gradle, Android SDK, the installed offline vector engine and the original external keystore. Actual WebView message delivery, Android SDK compilation and Malaysian provider coverage remain unverified. No live requests were used.
