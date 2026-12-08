# RC170 — Map-first Android home and automatic connection recovery

Based on verified RC169. The existing map website interface is bundled inside the APK and served at the project's HTTPS origin. The original website deployment is unchanged. Navigation uses the web map's existing online routing and GPS logic; the native AMap trial is not the default launcher.

Manual offline map download, two selectors, saved-map switching and offline routing buttons are hidden. Legacy code and stored data are not deleted. The existing page and route are retained when connectivity is interrupted. HTTP caching follows provider rules; no guaranteed offline street or terrain coverage. If no map can render, the GPS fallback gives coordinates/accuracy only, and reconnecting retries a failed inactive map. Never automatically resume GPS guidance after app termination. Online routing needs internet and working configured server services.

Android build version RC170. Tests cover launcher, origin boundaries, bundled home, connection transitions and GPS freshness. Physical WebView rendering and live route continuity still require device testing. Existing debug signing and dummy native key limitations remain.
