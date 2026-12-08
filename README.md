## RC106 — address search

See [RELEASE_RC106.md](RELEASE_RC106.md).

# Marauder’s Map Malaysia — 1.0 RC105

Current development baseline: [RC105 release notes and local testing](RELEASE_RC105.md). Earlier sections are historical.

# Marauder’s Map Malaysia — 1.0 RC11

Current web master candidate: see [RC10 regional offline package infrastructure and setup](RELEASE_RC10.md). Earlier notes are retained as history.

# Marauder’s Map Malaysia — 1.0 RC2

Security-update candidate: see RELEASE_RC2.md for current validation and deployment gates. Historical development notes below are retained.

Current web release candidate: **1.0.0-rc.1** (previously V91, internal build 92). See [RC1 release notes and local MacBook testing](RELEASE_RC1.md). Earlier sections below are retained historical documentation.

# V87 transit guide visual redesign

See [V87_RELEASE_NOTES.md](V87_RELEASE_NOTES.md). The Android and CarPlay projects are unchanged from V86.

# V84 update

See `V84_RELEASE_NOTES.md` for the current changes, deployment and verification.

# Marauder's Map V82 — consolidated development release

Based on the three V81 ZIPs, not a rebuild from an older branch. All seven requested areas assessed; the features below are not all complete. No deployment or repository changes were made.

| Requested task | V82 deliverable | Remaining limitation |
|---|---|---|
| Online/offline continuity | Opt-in selected-route preservation retries every 5 seconds while the loss banner is visible, refreshes the resume checkpoint, and avoids duplicate saves for the same snapshot | Browser GPS still requires explicit restart in a separate viewer; no seamless background rerouting; connection event is not an API health check |
| Motorway/toll routing | Downloaded-area preview supports explicit toll road opt-in, preserves one-way and supported turn constraints, rejects other toll tag variants/conditional and dimensional restrictions | Fresh maps required for toll data; barriers/toll booths and unsupported restrictions may prevent a path; no toll prices, nationwide map or legal turn guarantee |
| Road level | GPS heading advisory for crossing mapped levels (speed >=4 m/s, accuracy <=15 m, direction within 25 degrees of mapped axis) | Parallel roads may remain ambiguous; not actual physical level identification; guidance still pauses |
| Tunnel | Native mounted-phone orientation drift >20 degrees invalidates bounded estimate; indicative uncertainty heuristic | Still max 18 seconds / 150 m and before maneuver/end; no continuous positioning or turn/arrival from estimates |
| Native public transport | Native offline station topology planner, 167 records from seven existing Rapid KL references; Dijkstra stop/transfer weighting, explicit interchange pairs, preview then save; existing platform/direction check and station GPS advisory | No current schedule, operating status, real-time positions, fares, live platform, street routing, KTM/ERL or general bus planner; static directions must be checked; no generated platform number |
| Android Auto & CarPlay | Separate opt-in debug build workflow for existing Android parked preview, selectable imported route in iOS parked preview and unsigned simulator build workflow | Not live vehicle guidance; SDK compile, host validation, navigation sessions, entitlements and vehicle testing required |
| APK | Existing phone build workflow includes sixth Java test; separate car debug build workflow | No SDK, Gradle or physical device here; workflows not run; no APK/IPA produced |

Verification: 66 Node test files, 6 pure Java test classes, temporary Java integration check of the actual 167-record dataset (selected routes and transfers), V81 simulated phone regression (offline restoration + transit export), 91 JS source/inline syntax checks and Swift syntax parsing passed. No Android framework compilation, iOS SDK type checking, physical navigation, deployed app, actual offline reload or operator feed verification. The sensor uncertainty number is illustrative, not a calibrated confidence bound. The source packages include their historical documentation.

Use the web ZIP for Netlify/GitHub. Android and iOS archives are separate project roots, not Netlify assets. Do not deploy the combined ZIP. To build Android, use Android Studio with SDK 35, JDK 17, Gradle 8.9 or the included manual GitHub Actions workflow. The car debug build is not for distribution. Use Xcode/macOS and Apple-approved signing/entitlements for CarPlay. Do not rely on previews for driving or transport until device-tested.

---

# V81 — Offline recovery, motorway preview and Android transit export

Base: exact V80 Netlify archive. Existing route, transit, platform, arrival, fare and accessibility features retained. No deployment or GitHub push performed.

- Opt-in automatic preservation of the selected route on a browser offline event. The online page stays open; the route is saved locally if capacity permits, without evicting another route. A ten-minute, one-use session marker reopens the exact route in the offline viewer if it is opened while offline. GPS still needs explicit restart. The manual V80 cache-checked handoff remains. Prepare the offline viewer online first. No automatic live reroute or automatic network/provider health verification. Reconnection clears the pending marker and preserves the route. No claim of seamless automatic online/offline navigation.
- Downloaded-area car routing adds an explicitly opted-in motorway preview for mapped motorway/motorway_link ways with explicit one-way direction, connected OSM nodes and supported simple junction restrictions. Existing exclusions for toll-tagged roads (even toll=no), dimensions/weight, access/conditional tags and unsupported complex turns remain. Endpoint snapping uses eligible non-motorway nodes; no motorway-only endpoint snap, no invented connectors. Refresh areas for new metadata. Saved motorway previews block automatic local recovery to avoid losing the chosen profile. This is limited mapped-area preview, NOT full Malaysian motorway routing or legal/safety verification.
- Offline GPS displays competing mapped layer IDs when multiple road levels are nearby. It still pauses ambiguous guidance and cannot identify actual vehicle elevation, ramp or flyover from phone GPS alone.
- Offline saved transit journeys have an Export for Android button (bounded JSON with planned legs, platforms, directions, station coordinates and transfer instructions). The Android V81 companion imports this data, independently verifies boarding and offers background station-proximity reminders when complete matching station coordinates exist. No live platform assignments or schedules are invented. Private journey data should be shared only with trusted devices.
- Cache V81, prepare again after deploying. Tests: 65 Node regression files, 74 JS syntax checks, V80 handoff and V81 recovery/export browser simulations plus historical offline platform browser regression. Updated only old cache-version expectations in tests v64/v65 (other explicit cache strings updated where necessary). Real service-worker network loss/reload, live maps/GTFS, actual road and station navigation remain unverified.

Outstanding: truly seamless online/offline switching and multi-leg transfer, complete regional motorway/complex-turn routing, measured physical road-level detection, validated continuous tunnel navigation, native transit journey planning/live replanning, Android Auto and CarPlay vehicle navigation and APK compilation. Separate V81 Android and iOS prototypes are supplied. AMap and authoritative operator data dependencies unchanged.

# V80 — Direct offline handoff and native floating guidance

Base: V79 web and Android packages. Existing platform verification, alighting alerts, route library and offline maps retained.

- When the browser reports loss of connectivity, the existing handoff notice offers **Open current route offline** for a still-selected driving, standalone walking/wheelchair, cycling or motorcycle route. Explicit confirmation while safely stopped is required. The current geometry, mapped cues and existing restriction flags are saved in the local route library only after checking the V80 offline viewer cache and active worker. Equivalent saved routes are reused; a full library is not overwritten. Invalid or changed selections are rejected. The offline viewer opens that exact saved route, with GPS stopped until the user explicitly restarts it. No automatically downloaded map tiles or automatic route switching. The online return continues to require a fresh accurate fix and explicit restriction review. Does not transfer a multi-leg transit journey or a rest-stop/multi-leg driving itinerary as a complete itinerary. Connection detection uses browser connectivity events, not a live provider health guarantee. Prepare the offline viewer online again after upgrade.
- Android companion source includes opt-in picture-in-picture for current saved-route instruction and remaining distance, plus optional offline English voice cues with deduplication by maneuver offset and a minimum interval. Existing GPS pause and arrival advisories remain; closing PiP does not stop the foreground service. Stop explicitly from the main screen or notification. See Android README for constraints. Android source is not a compiled APK.
- Validation: 64 Node test files, three simulated Chromium phone regression scripts (V76, V79, V80), JS syntax checks, three pure Java test classes and ZIP integrity. Actual online-to-offline network loss/reload, physical navigation, Android compilation/runtime, PiP, voice delivery and deployed Netlify behavior remain unverified. No new mandatory credentials, no GitHub push or deployment.
- Outstanding: automatic seamless switching and multi-leg handoff, full motorway/turn-aware offline routing, physical road-level detection, sensor-fused tunnel tracking, native public transport navigation, full app parity and APK validation, Android Auto/CarPlay, authoritative fares/platform changes/carriage and door guidance, indoor station and lift-status data, and AMap authorization.

# V79 — Comfort-aware GPS rerouting and companion arrival reliability

Based on the recovered V78 Netlify archive, not the older V46 branch. All previous files retained. No automatic map downloads, new mandatory key, fuel estimator, live train countdown or changes to 999-only emergency assistance.

- Select a shelter or lighting comparison alternative (or keep the current route and preference) to opt into rechecking that preference during GPS walking reroutes. A bounded ORS alternative request retains wheelchair profile, mapped restrictions and selected obstacle exclusions. Returned routes must have valid geometry, positive time/distance, compatible profile and endpoints within 30 m. OpenStreetMap mapped-tag ranking is limited to those alternatives. Missing map information explicitly falls back to the shortest compatible returned route; unavailable alternatives use the ordinary compatible route if returned. If no compatible response is available or the request times out, the old route remains. No guarantee of shelter, lighting or physical accessibility. Future searches share route coordinates with the existing routing and OSM providers. User-selected preference is saved in offline GPS backups; compatible offline graph recovery retains it. A new route search resets the preference unless carried by the current walking workflow.
- Walking reroute response is discarded if the latest GPS fix is no longer usable or the passenger has moved more than 35 m from the request origin. Existing navigation remains open. The offline service-worker cache and preparation manifest are V79; prepare the offline viewer online again after deployment.
- Android companion V79 adds a once-per-session advisory notification near the saved destination, only after two distinct matched accurate positions near the actual endpoint. Does not confirm access or end navigation. This is for imported saved paths, not a native train arrival tracker. The debug build workflow includes the new Java arrival test.

## Verification
63 Node regression files passed, including actual inline walking refresh callback with mocked providers, compatible profile/restriction retention and comfort lookup fallback. Five simulated browser scripts (V57, V60, V77, V78, V79) passed. HTML inline JS syntax checks and both native pure-Java tests passed. The Android SDK/Gradle build, live provider routing, real GPS, actual offline service worker reloading and notification delivery remain unverified. No GitHub or Netlify deployment performed.

## Outstanding
Full turn-aware motorway routing; actual road-level identification; sensor-based tunnel navigation; seamless online/offline switching; globally optimal shelter/lighting routing; authoritative fares, carriage, door and facility data; operator lift/disruption feeds and complete verified step-free journey/indoor navigation; native app parity, APK/device validation, Android Auto, CarPlay, PiP and AMap authorization.

# V78 — Online walking comfort and published accessible pathways

Based on V77. Existing offline areas, app icon, 999-only emergency calling, no fuel estimator and no live train countdown retained. No automatic street-map downloads or mandatory new credentials.

- Optional online walking comparison: from a calculated standalone walking or wheelchair route choose **Compare online routes for shelter** or **Compare online routes for lighting**. Requests up to three ORS alternatives using the existing configured `ORS_API_KEY` and original profile, wheelchair restrictions and obstacle exclusions. Rejects malformed, duplicate, incompatible or distant-endpoint alternatives. Compares current path plus returned candidates against bounded OpenStreetMap lookups; weights positively mapped sections 1x, unknown 2x, negative 3x. Coverage is a proximity estimate and ranking is limited to returned candidates, not global optimisation. Select a replacement explicitly. Automatic online rerouting preserves accessibility and obstacle restrictions but does not recheck the comfort preference. No additional service key required for existing ORS users. Provider limits or unsupported alternative combinations can prevent comparison; current route remains. Documentation: https://giscience.github.io/openrouteservice/hosted-api-restrictions and https://github.com/GIScience/openrouteservice-py/blob/master/openrouteservice/directions.py .
- Browser and server GTFS timetable planners search published indoor pathway alternatives excluding stairs, escalators, moving walkways and explicitly inaccessible nodes. For initial boarding, an explicitly accessible published entrance is required; subsequent transfers require a continuous published path from the previous arrival platform. Wheelchair guidance selects this candidate instead of the ordinary indoor path, or warns if unavailable. Lift operation, slope, width, gates and the whole journey remain unverified. Does not change the scheduled departure search or claim physical step-free access.
- Offline navigation: explicit nonzero road layers now trigger the same ambiguity pause as bridges and tunnels when competing mapped levels are nearby. Does not infer actual vertical position. Cache version V78; prepare offline viewer again online. Existing downloaded maps remain user-selected.
- Android companion separately supplied: sorted cues, defensive coordinate copying, timestamp validation and rejection of out-of-order fixes during recovery. Added a manually triggered GitHub Actions debug APK build/lint workflow (not executed here). Java matcher tests passed; Android APK and actual runtime remain unverified. No GitHub repo modified.
- Operator disruption feeds remain blocked: https://developer.data.gov.my/realtime-api/gtfs-realtime.en documents only vehicle positions, not service alerts. Retain manual operator checks and exclusions. No invented lift status, carriage/door-side data or integrated fares.

## Testing
62 Node test files passed, including mocked alternatives, route preference ranking, wheelchair/obstacle retention, browser/server indoor pathway parity, and simulated service-worker cache. Seven selected browser regression scripts passed (V57, V60, V64, V73, V76, V77, V78); the old V57 selector needed to identify the exact details summary because multiple summaries now exist. Pure Java native matcher passed. No physical device, live provider, service-worker offline reload or deployed Netlify test. Android SDK/Gradle unavailable locally. APK workflow is unverified.

## Outstanding
Full motorway/complex-turn offline navigation, actual flyover level identification, sensor-based tunnel navigation, seamless automatic online/offline switching, globally optimal sheltered/lighting routing and comfort-aware automatic online rerouting, authoritative fare/carriage/door/facility data, lift/disruption feeds, complete step-free journey planning and indoor maps, native app parity, APK/device validation, Android Auto, CarPlay and PiP. AMap authorization pending. This is not a claim that every pending job is completed.

# V77 — Targeted completion pass

Based on V76 ZIP. No preloaded offline street maps or automatic map downloads. Existing preferences and 999-only emergency call retained.

- Offline area planner: optional shortest, prefer shelter, or prefer lighting mode for walking and wheelchair. Weighted graph cost penalises unknown (2x) and explicitly unlit/uncovered (3x) sections; actual distance remains unweighted. Displays positively mapped and unknown distances. Conflicting shelter/lighting observations across overlapping regions become unknown. Refresh downloaded areas manually for explicit negative tags. This is a preference, not a guarantee of sheltered or illuminated conditions. Saved route recovery preserves the selected comfort preference and wheelchair restrictions.
- Saved GPS route viewer: optional automatic replacement-preview calculation after at least three accurate off-route fixes spanning eight seconds, 60-second cooldown, no silent route replacement. Current route remains active until explicit acceptance when safely stopped. Automatic stale previews expire when location changes. Existing restriction checks remain. Future-dated GPS fixes rejected before updating the timestamp gate.
- Public transport: the documented accessibility comparison incorporates recent personal lift reports and offers a filter excluding alternatives with recorded barriers. Unknown information remains unknown; this is not an end-to-end verified step-free router and does not generate new timetable alternatives.
- Companion Android source is supplied separately from the Netlify ZIP: import a saved-route JSON backup, start an explicit foreground location service, view estimated guidance via an ongoing notification, optionally expose instruction text on the lock screen, and stop or delete the imported route. No network or cloud sync in this companion. Only the pure Java route-matching core was compiled and tested here. APK build, native integration and device behavior remain unverified.
- Still outstanding: full motorway-compatible routing and complex restrictions, automatic route switching with confirmed safety, actual road-level disambiguation, sensor-fused tunnel dead reckoning, online sheltered/lighting optimization, authoritative integrated fares and station-level carriage/door/accessibility data, operator-confirmed disruptions and lift status, indoor navigation, full native app parity, Android Auto, Apple CarPlay, PiP. AMap authorization still required. Native companion is a starting implementation, not a replacement for the full web app.
- Verification: all 60 Node regression files passed (including simulated service-worker cache checks); five selected simulated browser scripts (V77, V76, V70, V60, V64) passed. Actual local service-worker test blocked by administrator network policy before page load. Live APIs, physical GPS, TalkBack/VoiceOver, Netlify deployment and Android runtime behavior not verified. No GitHub changes made.

# V76 — Pending-task reliability and regression release

Based on the V75 Netlify ZIP. Existing file paths retained. No preloaded street maps, automatic street-map downloads, fuel estimate, live train countdown, additional mandatory key or shared database. Emergency assistance remains 999 only.

## Implemented
- Offline vehicle graph now permits explicitly one-way mapped trunk/link classes (not motorways), with existing access, dimensional, toll-tag and unsupported-turn restrictions. Same-way no-U-turn relations no longer block straight continuation; immediate reverse edges remain excluded. Pedestrian conditional tags are treated conservatively. Refresh manually downloaded areas to obtain newly supported road classifications.
- Offline saved GPS guidance pauses for nearby mapped road-level conflicts; it does not determine actual vertical position. Display-only tunnel estimate uses last reliable matched fix, mapped tunnel reference and speed; expires after 25 seconds from last fix, is capped at 250 m and stops before a maneuver/endpoint. Does not advance instructions or trigger arrival. No sensor-based dead reckoning.
- Same-screen replacement requires current GPS within 15 m, a preview no older than 60 seconds, a fix no older than 10 seconds and no more than 20 m displacement from the preview origin. User confirmation remains required while safely stopped.
- Endpoint edits invalidate obsolete offline path overlays and disable saving; old saved routes remain untouched. Saved online driving routes with toll avoidance or extra exclusions are flagged against incompatible local recovery, like walking obstacle exclusions. Older routes may not retain these restrictions; always review.
- Explicit online handoff transfers fresh GPS origin, saved destination and profile name via same-tab session storage, once, expiring after two minutes. No automatic online request; review all restrictions and select corresponding route button. No full automatic connectivity switching.
- Cache namespace upgraded to V76. Users must prepare offline viewer again while connected.

## Tests
59 Node test files passed, including a service-worker simulation covering all 44 listed cached resources, offline fallback and old-cache cleanup. 18 selected simulated mobile scripts passed (V56, V58, V59, V60, V61, V62, V64, V65, V66, V68–V76); V68 initially exposed stale route preview and was fixed and rerun, together with affected tests. 79 standalone JS files and HTML inline scripts passed syntax checks. The local real-browser service-worker test was attempted but blocked by ERR_BLOCKED_BY_ADMINISTRATOR on loopback; actual offline reload remains unverified. Provider integrations, real device GPS/voice, accessibility and deployed Netlify behaviour not verified.

## Still open
Motorway/complex-turn offline routing; automatic vehicle reroute and seamless online/offline switching; sensor-based tunnel dead reckoning and reliable vertical matching; complete fares/carriage/door-side/station accessibility data and reliable operator alerts; sheltered and illuminated route optimisation; native APK/background GPS/lock-screen/Android Auto/CarPlay and device testing. No Android SDK available. No claim of full checklist completion.

# V75 — Offline recovery and navigation confidence

- Saved-route GPS viewer: preview a replacement locally using an existing downloaded-area library and a fresh accurate GPS fix (15 m accuracy, at most 10 seconds old). User must be safely stopped and confirm preview and replacement separately. The original route remains saved until replacement is confirmed. No automatic download or new network request. The preview still excludes motorways and unsupported restrictions, shows unrouted endpoint gaps, and does not guarantee legal turns or actual wheelchair access. Saved-route library rejects a seventh route rather than evicting the oldest.
- New locally calculated wheelchair paths preserve the selected width, incline and smoothness in the saved record and during recovery; online wheelchair restrictions are stored as reference and comparable values prefill the manual offline planner. Review those settings before replanning. Older records may lack settings. Saved obstacle-avoidance routes cannot use the new direct recovery or the recovery shortcut because the offline graph cannot honour those exclusions; use online recovery instead. No change to the provider-supported kerb restrictions online.
- Vehicle/cycling saved-route GPS guidance suppresses progress if reliable moving GPS heading strongly contradicts the matched path away from segment endpoints. New downloaded road records retain bridge/tunnel/layer tags; the offline map colours mapped bridges and tunnels differently and the saved-route viewer warns of nearby candidate roads at different mapped levels when downloaded references are available. This does not infer the actual road level or elevation. Refresh areas manually for the new tags. Reference: https://wiki.openstreetmap.org/wiki/Key:layer .
- Prior GPS recovery, KTM route sequences, live-provider integrations, accessibility settings, pinch zoom, optional user downloads and 999-only SOS retained. No native Android APK, background GPS, lock-screen guidance, Android Auto, sensor-based tunnel dead reckoning or complete motorway routing implemented. No claims of verified real-world positioning.
- Tests: new V75 Node and phone-sized mock browser tests cover recovery, metadata, GPS heading, grade proximity, preview and explicit replacement. V74 and V70 simulated browser regressions pass. Actual device GPS, service-worker reload, live map downloads and Netlify deployment not verified.

# V74 — Offline guidance continuity and regional KTM

- Saved route viewer displays two following maneuvers and opt-in spoken advance cues; repeat button clears when positioning is uncertain. Uses browser speech synthesis, which may require connectivity or a downloaded device voice. Geometry-derived instructions remain approximate. Route offset continuity rejects physically implausible jumps between accepted raw GPS observations; it does not identify an elevated road or infer tunnel position.
- Saved-route replan link transfers the saved destination and mode through a local route ID to the downloaded-area planner. User must supply fresh origin and confirm calculation. No automatic map downloads; no route is fabricated if coverage is missing. Saved wheelchair paths do not store the original individual restrictions; review them before recalculating. Offline motor routing remains conservative and excludes motorways, restricted roads and complex turns.
- Offline railway planner adds KTM Komuter Utara Padang Besar–Butterworth and Butterworth–Ipoh, and southern Paloh–JB Sentral and Kempas Baru–Pasir Gudang. 35 additional line-specific stop records (13+13+7+2), existing bundled KTM coordinate snapshot. Station order references: https://www.train36.com/padang-besar-to-butterworth-komuter-train.html ; https://www.train36.com/jadual-komuter-utara.html ; https://www.bernama.com/en/general/news.php?id=2589909 ; https://ktmb.com.my/TrainTime.html . Not current timetables or exact track paths; verify service operation and limited-stop exceptions. No live train countdown.
- Cache advanced to V74; old stored maps/routes retained, user-selected downloads only. No native APK, background GPS, lock-screen or Android Auto integration, and no claim of true flyover matching or tunnel dead reckoning. Existing 999-only emergency shortcut unchanged.
- Validation: 56 Node test files, V71/V72/V73/V74 simulated browser tests, JS syntax and archive checks. No physical device GPS, live voice, actual map download, native build, or deployed service worker reload verification.

# V73 — Active motorcycle and cycling guidance

- Online motorcycle and cycling route results now include an opt-in foreground GPS guide, two upcoming provider maneuvers, remaining mapped distance, proportional time estimate, marker smoothing and optional voice prompts. Stop guidance when changing routes or leaving the page. Voice depends on device/browser support; route instructions are not confirmation of a legal or safe movement.
- Manual replanning uses a fresh accurate fix. Optional automatic replanning requires at least three off-route fixes spanning eight seconds, with a 45-second request cooldown. Both use the original mode and destination; provider failures retain the previous route. Requests are cancelled on stopping. The online route can still be saved explicitly for offline GPS. No silent driving-profile fallback.
- Offline saved-route viewer now keeps its GPS freshness watchdog armed even when a fix is weak or ambiguous, and suppresses progress until the recovery filter reports ready. Cache version advanced to V73; existing saved map/route keys retained. Prior cache-version-only assertions updated.
- Tests: 55 Node files and V72/V73 phone-sized mocked browser tests passed. Inline script syntax and archive integrity checked. No physical motorcycle/cycling navigation, live provider calls, real voice output, native Android build or service-worker offline reload verified. Full offline motor-vehicle navigation, reliable flyover/ground-level matching, background GPS, lock-screen navigation, Android Auto and additional KTM coverage remain outstanding. No preloaded street maps, fuel estimator, live train countdown or new mandatory credentials; 999 emergency shortcut retained.

# V72 — Turn-aware local routes, online mobility previews and GPS recovery

Based on V71. All original project file paths retained. No preloaded street maps or automatic area downloads; existing two-finger area selector and storage limits retained. No fuel estimator, live train countdown, mandatory database or paid Google API. Emergency calls remain 999 only.

- Offline routing records OSM way identities and simple unconditional generic node-via `no_*` / `only_*` turn restrictions. Search state retains the incoming way and node; immediate reversals are conservatively excluded. Unsupported, malformed, conditional, mode-specific, via-way or except-tagged restrictions still exclude affected ways. Same-way restrictions can be overly restrictive. The graph is a local preview, not a fully verified driving engine; motorways remain excluded, mapped road access is incomplete, and turn/lane cues remain geometric. Refresh downloaded areas manually to get turn rules. Existing older maps retain conservative routing. Cross-region connectivity remains based on actual shared nodes.
- Cycle and Motorcycle buttons use profile-specific server requests with the existing request budget. Cycling requires configured `ORS_API_KEY` (cycling-regular); motorcycle requires configured `TOMTOM_API_KEY` (travelMode=motorcycle). No fallback to car/walking. Routes show provider instructions when returned and may be saved for offline GPS tracking. Online active two-wheel guidance and rerouting are not implemented. Provider availability, coverage and pricing are account-dependent. No credentials embedded.
- GPS recovery helper is used by online driving and saved offline route viewers: rejects weak/stale samples, waits for two time-separated consistent readings after signal loss, and smooths small marker movements only. Raw GPS still controls route matching, arrival, safety warnings and rerouting. No dead reckoning or guessed tunnel position. Ground-level versus elevated road identification remains unverified.
- Offline-only rail planner includes 61 station records across two Klang Valley KTM Komuter lines (34 + 27, counting shared stations separately). Published station sequence from KTMB map and May 2026 timetable, coordinates from the existing bundled Nawira KTMB GTFS snapshot. Segambut Utara is omitted because coordinates are absent. This is a schematic connection reference, not current timetable or operational coverage; station skipping, temporary closures, actual transfer paths and platforms are unverified. Northern/southern KTM not included. Existing main online fallback network is not changed by the KTM extension.
- Service worker and preparation cache updated to v72; previous map and saved-route storage keys retained. Older regression tests updated only for cache version expectations.
- Tests: 54 Node test files passed; V71 wheelchair route/persistence, V66 offline GPS/rail and V72 GPS recovery/KTM phone-sized browser simulations passed. Inline JS syntax and archive integrity checked. Provider requests tested with mocks, not live credentials. Real physical GPS, offline reload on deployment, app installation, and actual road/rail journeys remain unverified.
- Native Android APK, background location, lock-screen turn instructions and Android Auto remain outstanding. Android SDK/Gradle/device testing not available here. No claim of native implementation or certification.

Sources: https://www.ktmb.com.my/assets/pdf/2025/thaipusam2025.pdf ; https://www.ktmb.com.my/assets/pdf/2026/TM-PK-TM%20Weekday2026_Segambut%20Utara%2011%20Mei%202026%20%281%29.pdf ; https://ktmb.com.my/TrainTime.html ; https://giscience.github.io/openrouteservice/v9.10.0/run-instance/configuration/engine/profiles/ ; https://developer.tomtom.com/assets/downloads/mapssdk/APIReferences/JavaDocRouting_2.4.771/com.tomtom.online.sdk.routing.route.description/-travel-mode/index.html

# V71 — Connected offline regions and saved path cues

- Based on the complete V70 release. No preloaded street-map downloads or automatic map downloads. User-selected map regions, pinch zoom, and 4 km per-side / five-region limits are unchanged.
- In Offline neighbourhood map → Calculate a local offline path, enable **Use connected downloaded regions** to plan between endpoints in separate saved maps. Connections require shared OSM node IDs; coincident coordinates alone do not connect roads. Conflicting coordinates, blocked nodes and contradictory direction/access observations across regions are excluded. The displayed neighbourhood clips the route at its edges; save the full route and open Saved routes to see the whole schematic. Profiles other than walking require all selected maps to have V70 profile data; refresh old maps manually if needed. A route can fail because of missing coverage, restrictions or disconnected topology.
- Geometry-derived bend and road-change cues appear in the local path preview and are saved for GPS reference, including cycling and motorcycle paths. These cues are approximate geometry information, NOT verified intersection turns, lanes, road legality, or full offline turn-by-turn driving navigation. Existing conservative motor-vehicle exclusions remain. Wheelchair mapping requirements remain strict. Saved route tracking ignores duplicate or out-of-order GPS fixes and displays connection changes. Returning online is user-initiated; no automatic navigation interruption or map downloads.
- Offline service worker and cache preparation updated together to V71, including the cue module. Existing saved routes and map database keys remain unchanged. No additional mandatory API key or database, no fuel estimates or live train countdowns, emergency shortcut 999 only.
- Verification: 53 Node test files passed (older cache-version assertions updated to V71), V70 wheelchair browser regression, V71 cue preview/persistence simulation, V66 offline GPS/rail browser regression. Live Overpass downloads, real multi-area navigation, phone GPS and service-worker reload on a deployed site remain unverified. Offline KTM, full turn-aware motor routing, online cycling/motorcycle providers, native background/lock-screen navigation and tunnel/flyover matching remain outstanding.

# V68 — Redesigned mobile app icon, multi-area offline maps and pedestrian path preview

- Redesigned Marauder’s Map artwork applied to 192/512 px PWA icons, 180 px Apple touch icon, 32 px favicon, and Android maskable icon. Updated the offline cache to V68. Devices may require a refreshed or reinstalled home-screen shortcut to show the new icon.
- Keep up to five neighbourhood downloads (24 MB combined serialized JSON limit, subject to browser quota). Existing single-area data migrates on the next successful save. Download failure does not replace stored areas. Select a saved region and delete individually. No cross-region route stitching.
- New downloads retain OSM way node IDs and pedestrian-access metadata. Local shortest-path search uses shared node IDs on a limited subset of pedestrian ways, respects known direction and access restrictions, excludes mapped barrier nodes and stairs, and refuses disconnected networks. Start/destination must be in the same area, close to a mapped node (35 m maximum); endpoint gaps are displayed, not routed. Use fresh GPS for start or select a named place in search to fill destination. This is a pedestrian path preview, not verified safe turn-by-turn guidance. Older maps need redownloading for node metadata. No offline wheelchair-profile or driving routing, live barriers, turn-restriction engine, or indoor-level validation. Map and route data remain local to browser. OSM attribution retained.
- Existing V67 online navigation, offline saved routes, rail planner, accessibility functions and 999-only emergency shortcut retained. No new mandatory API, fuel cost or live train countdown. All 50 Node test files passed, along with V67 and V68 simulated mobile tests; legacy cache-version assertions updated for V68. Actual phone installation, service-worker offline reload, live downloads and Netlify deployment not verified.

# V67 — Downloadable neighbourhood reference maps and route backups

- From the Offline reference section, open **Offline neighbourhood map**. Enter a centre (latitude, longitude) or request a fresh GPS fix, choose a 500 m, 1 km or 2 km square, and explicitly download while connected. One area is stored in IndexedDB; a failed download retains the previous area. The download is limited to 4,000 features and 100,000 coordinates, and rejects incomplete Overpass responses. Streets, pedestrian paths, buildings and selected mapped points are displayed without internet after preparing the offline viewer. Search named streets and places in the downloaded area, zoom and pan, and optionally track a fresh GPS position with an accuracy circle. GPS tracking pauses on stale/weak or outside-area fixes. This is a north-up local reference map, not a street-routing engine or verified accessible path. No tile bulk download. Data © OpenStreetMap contributors (ODbL); public Overpass service is rate-limited and can be unavailable. Coordinates are sent only when the user presses Download area. Do not assume mapped access, crossing safety or operational facilities. https://www.openstreetmap.org/copyright ; https://dev.overpass-api.de/overpass-doc/en/full_data/bbox.html
- Overlay compatible locally saved routes in blue on the downloaded map. This is a reference overlay, not newly calculated navigation. Offline route library now exports and imports a versioned JSON backup. Validation, duplicate detection and the existing six-route limit preserve existing routes; imports do not overwrite or silently evict them. Backups contain private journey coordinates and should be stored securely. Imported paths are not independently verified. Existing V66 storage key retained.
- Offline cache manifest updated to V67 with the new page and scripts; prepare the offline viewer again while connected. All previous paths retained. Existing 999-only emergency assistance, no live train countdown and no fuel estimates remain unchanged. No new API key or required database.
- Tests: all 49 Node test files passed (two historical cache-version assertions updated for V67). V66 mobile simulated GPS and rail planner regression passed; V67 simulated download/search/overlay/GPS/deletion passed with mocked network and storage. Actual service worker offline integration test timed out in this environment; live Overpass requests, real persistent browser storage/reload, mobile GPS, deployment and actual physical navigation remain unverified. Full regional offline street routing, native background/lock-screen guidance, indoor floor plans and external operator data remain pending.

---

# V64 — 999-only emergency assistance

- User-requested simplification: direct, explicitly labelled Call 999 native dialler links in the map header, driving and walking/public transport guides. Removed emergency facility searches, phone-number lookup, emergency GPS requests and coordinate copying. Ordinary navigation location features are unchanged.
- Static emergency page and existing saved-journey call link work without JavaScript. Emergency page remains in the optional offline cache, now V64. Telephone service and a compatible dialler are required; the app never initiates a call automatically.
- V63 notes below are historical and superseded for emergency functionality.

# V63 — Emergency contact panel

- Emergency / SOS opens an accessible modal from the map header, passenger guide and driving guidance. The primary `tel:999` link invokes the device dialler only on user selection. Malaysia's official number covers police, medical and fire/rescue emergencies; never delay an emergency call for facility searches. Source: https://www.malaysia.gov.my/en/topics/mers-999-emergency-line
- An explicit location request obtains a fresh device GPS fix and displays coordinates with estimated accuracy. Copy is optional; no automatic sharing or location storage. The nearby lookup sends coordinates to public Overpass only after the user selects that action. Up to five mapped hospitals, police and fire stations per category within 10 km are sorted by straight-line distance, not driving time. Low-accuracy fixes, timeouts, offline state and missing numbers are handled without blocking 999. OSM phone/contact:phone tags are normalized to plausible Malaysian numbers, labelled unverified, and missing contacts are never invented. Hospital emergency department status is shown only as a map tag, not confirmation of live service. Source: https://wiki.openstreetmap.org/wiki/Key:amenity
- Emergency information page is linked from the offline viewer and included in the optional service worker cache. Corrected the offline-init cache name mismatch. Nearby search still needs internet; calls require available telephone service. No automatic dispatch, caregiver tracking or new mandatory API credentials. Full map offline operation remains outside scope.
- Verified 46 Node test files and simulated V63, V62 and V61 phone browser tests. Mock facilities and GPS only; no real calls, live lookup, physical location accuracy or deployed Netlify tests performed. GitHub unchanged.

# V62 — Dedicated pedestrian navigation dashboard

- In an active walking or transfer step, use **Full-screen walking** to expand the map and keep the scrollable walking guide available. Exit the expanded view or end the journey to restore the standard layout. This is an in-app layout, not OS fullscreen. The original transit and driving guidance remains available.
- **Follow walking direction** is opt-in. It uses two recent GPS fixes with accuracy <=15 m, 3–15 seconds apart, movement larger than the combined reported accuracy (and at least 8 m), and a plausible pedestrian speed. Updates are throttled; stale/weak fixes pause rotation. North-up returns on disabling follow or leaving the walking step. GPS heading is movement direction, not phone orientation; the existing optional compass is separate.
- Displays the next two supplied walking instructions and a north-up schematic of the mapped route within approximately 35 m before/after a maneuver when within 80 m. It is not a surveyed junction, does not show other roads, and cannot tell a user when to cross. Missing route instructions or weak GPS suppress the relevant preview.
- Final approach appears within the final 50 mapped metres based on the existing unambiguous GPS match; it explicitly warns of a >30 m endpoint-to-target gap. No automatic arrival confirmation or invented entrance path. Optional voice cues use previously requested mapped landmark data; nearby features may be on another path or across a road. Existing voice toggle applies.
- Apply a display/comfort preset under Accessible route preferences before searching. Standard, low vision, limited mobility, wheelchair display/comfort and visual-alert settings update large text, contrast, simple mode, time allowance and rest interval. Routing profile and user-entered wheelchair restrictions are never silently changed; select the actual wheelchair route separately. Presets do not imply a fully accessible route. Existing optional vibration remains independently controlled.
- Saved text itineraries now include walking steps and Malaysia emergency number 999; existing device-local offline library retains diagrams and steps, now saves routed distances and displays emergency information. No offline tiles or offline rerouting, automatic dispatch, live location sharing, or guarantee of phone connectivity. Official reference: https://www.malaysia.gov.my/en/topics/mers-999-emergency-line .
- Tests: 45 Node test files, V58–V62 simulated phone browser tests, inline/modified JS syntax, archive integrity. Physical walking, GPS/compass accuracy, full live map rendering, screen-reader/device testing and Netlify deployment not verified. No fuel estimation, live train countdown, new mandatory credential or GitHub changes.

# V61 — Pedestrian conditions, personal obstacle detours and arrival accuracy

- Optional bounded OpenStreetMap geometry lookup for explicitly mapped lighting (`lit`), surface, smoothness, pedestrian bridges, tunnels/building passages and stairs. Approximate 30 m sampling and 8 m path proximity; missing or conflicting lighting/surface tags remain unknown. Structures and barriers are proximity cues, not confirmed route instructions. No night safety guarantee, automatic illuminated-route optimization or live streetlight status. References: https://wiki.openstreetmap.org/wiki/Guidelines_for_pedestrian_navigation and https://wiki.openstreetmap.org/wiki/Key:smoothness .
- Walking/transfer guide shows approximate percentage completed and remaining mapped distance only on an accurate, unambiguous GPS match. If the V60 optional coarse terrain preview was loaded for the same route geometry, shows estimated remaining terrain rise/fall. Not actual ramp gradient or indoor/bridge elevation. A changed route invalidates the old preview.
- Save a personal obstacle type at a recent GPS fix with accuracy <=20 m; reports remain local to this browser, expire from active display after six hours, and can be cleared individually or all at once. Up to 30 retained records. No automatic community sharing or official lift status. Nearby report warnings are proximity only. Save while safely stopped.
- Standalone walking preview can explicitly request an alternative avoiding a selected personal report. Existing ORS key required for this optional feature; up to three separated areas, bounded 35 m half-width boxes. Backend passes GeoJSON avoid_polygons and existing wheelchair restrictions to ORS, without ordinary walking or Mapbox fallback for exclusions. Returned geometry must clear all selected points by at least approximately 35 m; incompatible profiles, excessive endpoint gaps (>30 m for the initial detour) and unchanged/blocked paths are rejected. The previous route is retained until the alternative is accepted. Selected exclusion points are sent to the routing provider only on explicit detour request or subsequent routing of that plan. Active plan exclusions persist on rerouting and rest-stop/entrance route checks until new search. Other reported obstacles, actual safety and access are not verified. Source: https://giscience.github.io/openrouteservice/api-reference/endpoints/directions/routing-options . No automatic detour selection or indoor avoidance.
- For an exact selected OSM building way, mapped entrance candidates have an optional actual pedestrian-route check (distance, time, endpoint gap); selected wheelchair profile/restrictions retained. Entrance ranking deprioritises mapped steps without a positive ramp tag, and excludes explicit foot=no/private entrances. No fabricated entrance, complete hospital/mall directory, or verified indoor navigation.
- Tested: all 44 Node test files, V61 mocked phone UI with simulated storage, V58–V60 browser regressions, JS syntax and ZIP integrity. Live API coverage, physical accessibility, assistive technology, full-map integration and deployed Netlify performance remain unverified. No fuel-cost estimator, live train countdown or mandatory additional key. GitHub unchanged.

# V60 — Walking comfort, mapped shelter comparison and rest stops

- Walking comfort panel compares mapped sheltered, explicitly uncovered and unknown distances using bounded OpenStreetMap geometry lookups. Nearby geometries are sampled approximately every 20 m; conflicting tags remain unknown. Parallel paths/levels, actual shelter, opening, access and weather protection are unverified. No automatic rain-optimal routing or physical accessibility certification.
- Optional non-commercial Open-Meteo terrain preview uses up to 85 sampled coordinates along the direct route, approximately 120 m spacing, Copernicus GLO-90 DEM (90 m grid). Source: https://open-meteo.com/en/docs/elevation-api. Coarse terrain, not actual footpath gradient, indoor levels, stairs, bridges or wheelchair safety. Commercial users need appropriate service authorization. No mandatory key introduced. Explicit lookups send route coordinates to external services.
- Search for mapped benches/shelters near the current route, compare direct route with two separately routed walking legs via a selected stop, and choose the two-leg journey. Profile and wheelchair restrictions are preserved in both requests; incompatible responses and endpoints more than 30 m away are rejected. Explicit wheelchair=no stop is rejected in wheelchair mode. Rest duration excluded, access unverified. User confirms completion of first leg; automatic rerouting is intentionally disabled for this two-leg plan to avoid skipping the stop. Return to direct walk for replanning. Optional requests count toward existing quotas.
- Compare available transit journey options by documented barrier checks then unknown checks; no guarantee of a step-free journey, no claims of verified safest option. Counts may favor shorter journeys and reflect incomplete data. Added mapped clinics, hospitals and pharmacy shortcuts in walking results (proximity only; access, availability and opening unverified). Existing accessibility, transit and driving features retained.
- Tested 43 Node test files, V59 and V60 mocked mobile browser tests, inline/new JS syntax and ZIP integrity. Live service coverage, actual map rendering/routing, physical conditions and Netlify deployment remain unverified. No fuel estimator, live train countdown or GitHub changes.

# V59 — Landmark-assisted walking and published boarding accessibility

- Optional **Landmarks & crossing preview** in standalone walking results and active walking/transfer instructions. A bounded OpenStreetMap/Overpass request (up to 5 km of route) finds named mapped landmarks within 45 m and crossing nodes within 15 m of the path. Results are ordered by approximate projected distance; they are not verified on-route crossings or turn instructions. GPS-based preview requires a fresh fix within 20 m accuracy and 20 m of the path. No camera recognition, obstacle detection, or safe-to-cross prediction. Lookups are opt-in and send a bounding area to Overpass; unavailable, incomplete and empty responses do not establish absence of barriers. Rerouting invalidates the old preview.
- Walking results and guidance flag gaps over 30 m between the returned pedestrian path endpoint and the selected destination/access point. Selected building entrance retains building name. No straight-line final shortcut or indoor positioning.
- Both timetable planners retain explicit GTFS wheelchair_accessible trip and wheelchair_boarding stop flags in boardingInfo. Accessibility checklist and active boarding display distinguish positive, restrictive and unknown flags. No inherited flags assumed or step-free guarantee; this is not an accessibility-based transit route exclusion. Source: https://gtfs.org/documentation/schedule/reference/ .
- Staff assistance card lets users select a planned service and show a request for step-free access and boarding help in English, Bahasa Melayu or Chinese; no message is sent automatically. Existing operator contacts retained.
- Tested 42 Node test files, V58 and V59 simulated phone scripts, JavaScript syntax and ZIP integrity. Live Overpass/GTFS coverage, actual walking routes, VoiceOver/TalkBack, deployment and physical accessibility remain unverified. Covered-route optimization, fully step-free transit planning and live lift data remain pending. No new mandatory key, live train countdown or fuel estimation. GitHub unchanged.

# V58 — Personalised accessibility & outdoor walking recovery

- Open Accessible route preferences before searching. Optional maximum incline, sloped kerb height, minimum width and surface smoothness are sent to configured OpenRouteService wheelchair routing via validated `profile_params.restrictions`. Defaults remain provider defaults. The selected restrictions are preserved during standalone GPS rerouting and used in wheelchair outdoor station access checks. No ordinary walking fallback or live accessibility guarantee. Missing mapping can still hide barriers; verify with staff and local signage. No new mandatory credentials; ORS configuration is required for wheelchair routes.
- Optional comfortable walking distance warns when a standalone route exceeds the selected distance; it does not constrain route finding. Optional foreground walking-step rest reminders (5/10/15/20 min), break/resume/reset and English/Malay/Chinese reminder language. The timer is not a physical movement or fatigue detector. Voice and vibration are device-dependent; full UI/provider-instruction translation is not included. Simple guidance reduces supplementary displays but retains safety alerts and platform/exit instructions.
- Opt-in automatic recovery extends to the final mapped outdoor walking leg after a station exit. Multiple fresh accurate fixes and the existing cooldown are required; the same profile/preferences are used and a failed request retains the previous route. Indoor routes and intermediate transfers are not automatically recalculated; users can still request a full journey replan. GPS does not identify which actual exit was used. Updated route geometry is shown on the map.
- Explicit mapped OKU parking and wheelchair-tagged drop-off candidates are searchable near destinations. Availability, eligibility, stopping permissions and accessible connections are unknown; no automatic routing into them. Exact mapped building entrances now show ramp, step count and door/path width tags where present. Hospitals, malls and offices are supported when the selected OSM building way contains entrance data; no comprehensive facility-specific survey.
- Tested 41 Node test files, V56/V57/V58 simulated phone regressions, JavaScript syntax and ZIP integrity. Live ORS restrictions, actual device voice/assistive technology, physical route accessibility and Netlify deployment remain unverified. Covered route optimisation, automatic operator lift outage information and offline routing remain pending. No fuel estimates or live train countdowns. GitHub unchanged.
- ORS reference: https://giscience.github.io/openrouteservice/api-reference/endpoints/directions/routing-options

# V57 — Journey accessibility and walking support

- New journey-wide accessibility checklist in planned routes and the active guide: distinguishes mapped wheelchair outdoor routes, published accessible entrances, unknown boarding/vehicle access, and published paths mentioning stairs or escalators. It never certifies a continuous step-free trip. Existing wheelchair routing is retained.
- Personal lift problem notes are stored locally per station and line for six hours and can be cleared; no live lift feed, station exclusion or automatic dispatch. Check staff and operator status. Assistance links: https://myrapid.com.my/ (Rapid KL 03-7885 2585), https://www.ktmb.com.my/faq.html (KTMB 03-9779 1200), https://www.kliaekspres.com/help-centre/.
- Optional text itinerary sharing via device share sheet or copy; no automatic send, live tracking, recipient database or new server storage. The itinerary includes chosen stops, directions and published boarding platforms.
- Walking results can search mapped crossings with kerb, tactile paving and audible-signal tags, and mapped covered/indoor/building-passage paths near the route. Explicit online lookup sends route coordinates to Overpass; returned places are proximity candidates only, not a proven accessible crossing or sheltered route, and missing tags remain unknown. No automatic covered-route optimisation.
- Screen-reader improvements: announce changed walking instructions, avoid repeated identical text writes and focus the active guidance title when starting. Actual VoiceOver/TalkBack compatibility not verified.
- Tests: 40 Node test files, V57 simulated phone assistance/share controls and V56 automatic wheelchair rerouting regression, inline and updated asset syntax. Live services, physical accessibility, live lift alerts, full step-free routing, full offline maps and Netlify deployment remain unverified or pending. No new required keys, fuel estimates, live train arrival countdowns or direct GitHub changes.

# V56 — Accessible pedestrian journeys

Based on the V55 archive. No fuel estimates, live train countdown or new mandatory paid API. 

- Standalone walking: fix V55's Open walking guidance shortcut (starts the existing guide, no duplicate controls); Start from my location obtains a fresh sufficiently accurate fix rather than reusing cached coordinates. The route result includes optional mapped rest benches, shelters and explicitly tagged wheelchair-accessible toilet searches along the selected path (within 500m, up to 20km). These searches send route coordinates to public Overpass, display candidate map points, and do not claim detour, facility condition, access or opening availability. Building entrances are ranked by explicit wheelchair access (in wheelchair mode), main entrance and origin proximity; not verified shortest pedestrian route. Known wheelchair=no entrance candidates cannot be chosen in wheelchair mode. Only exact OSM way member entrances are searched.
- Accessibility settings in the journey guide: larger text and controls, high contrast, repeat current instruction, vibration test, optional walking time allowance (remaining walking estimate only), and existing compass, voice, notification and turn vibration controls. Preferences stored on the device; they are not medical profiles. Not a substitute for a mobility aid, cane, guide dog or station staff. Full screen reader and real-device accessibility audits pending.
- Opt-in automatic standalone walking rerouting requires sustained off-path GPS evidence (two fresh accurate readings separated by at least five seconds), connectivity and an available configured pedestrian provider. Explicitly enabling it sends location to the routing provider. A new route is applied in the existing guidance session, retaining the selected normal/wheelchair profile, and refreshes the displayed map and remaining instructions. Automatic requests have cooldown and retry backoff; failed responses retain the old route. Manual Replan here also updates the active standalone guide where GPS is sufficiently accurate. Public transport wrong-exit recovery uses existing passenger-initiated journey replanning; no automatic indoor or transit rerouting. GPS can be unreliable indoors.
- Optional public transport outdoor wheelchair-access check chooses an explicitly accessible published station entrance/exit where available; it calls configured ORS wheelchair routing for corresponding outdoor access legs only. Other/unknown sections remain unverified and are not given ordinary walking fallback paths. This does not certify train, bus, lift availability, platform gaps, indoor transfers, curb ramps or the whole trip; ask staff. Station route suggestions still use the timetable planner. Existing station and interchange references retained. No new verified nationwide accessibility/covered walkway dataset. Covered path optimisation, indoor positioning, full offline maps/rerouting and background navigation remain pending; integrated fares, disruptions, train carriage/door references and AMap retain prior coverage and limitations.
- Tested: 39 Node test files, V56 simulated mobile accessibility/GPS rerouting test, V54 simulated station progression and walking heading regression, JS syntax and archive integrity. Live Overpass/ORS, actual disabled-user usability, physical routes, assistive technologies and Netlify deployment unverified. GitHub not modified by this release.

# V44 — Platform-first public transport and published indoor pathways

- Boarding cards now show the exact selected GTFS platform/bay (if published), operator service direction, first stop after boarding, train/service number and level when explicitly provided. The upcoming service is previewed during outdoor walking and after the preceding ride. Alighting labels appear in itinerary cards. No direction-to-platform-number assumptions or invented assignments.
- Before advancing the boarding step, passengers must confirm that they checked the service and direction. Entering a different platform blocks the step unless the passenger explicitly confirms that the changed platform was verified with station signs/staff. Platform input is optional because some operators do not publish platform labels. This is passenger confirmation, not automatic GPS recognition or real-time verification. Checks reset at each boarding step. Existing GPS wrong-direction reminders remain.
- Browser and Netlify planners now parse optional GTFS pathways.txt and levels.txt. Published directed connections can yield entrance-to-platform and platform-to-platform transfer instructions, with pathway type, explicit level and sign labels when available. Only nodes with coordinates retained by the planner are supported. The selected path is a shortest-hop published connection, not a guaranteed fastest or accessible indoor route; no path is fabricated if data is missing. Indoor routes are textual and are not used to recalculate transfer time. Follow staff and local signage.
- Save journey for offline reference downloads a plain-text itinerary (including published platform, direction, first stop, alighting platform and timetable). It works offline once saved; this is not an offline map, tile downloader or rerouting engine.
- Optional Netlify environment variable ROUTING_INSTANCE_DAILY_LIMIT (positive integer) caps outbound routing-provider attempts in each warm function instance per UTC day, including fallback attempts. Defaults to off to preserve current behavior. This is not a project-wide billing cap: cold starts, concurrent instances, public OSRM browser fallback and other APIs are not covered. Configure provider account quotas for actual spending limits. No database or extra key required.
- AMap map and lane integration, live traffic signal countdown, live parking availability, full offline mapping/rerouting, verified live platform changes and complete integrated fare tables still require operator/provider data or separate infrastructure. Existing driving and fare features retained.
- Data reference: https://developer.data.gov.my/realtime-api/gtfs-static.en and https://gtfs.org/documentation/schedule/reference/. Actual platform and pathway coverage has not been checked against live feeds in this release.

# V43 — Journey viability, mapped station access and GPS refinements

Based on the uploaded V42 ZIP, not the older GitHub repository. All V42 data and files retained. Both GTFS schedule engines now compute two backward deadlines for the fixed stop/route chain and original service days: a 2-minute boarding allowance (last possible estimated start) and a 7-minute allowance (buffered latest start). Neither is a network-wide guarantee; updated walking times can invalidate these deadlines. Route cards and the active journey show connection risk, a minimum 3-minute transfer walking allowance, explicit published minimum transfer times when available, and remaining mapped walking time where GPS permits. Late connection warnings prompt passenger-initiated replanning. No guarantee of live train departures or large-interchange traversal times.

- Explicit GTFS entrance/exit candidates are selected by straight-line proximity to the outdoor origin/destination; when within 500 m of the station reference, the existing pedestrian provider routes the outdoor access leg to/from the mapped entrance/exit. A 3-minute estimated access reserve is included for indoor traversal; indoor paths are unverified. No extra request is made per walking leg. Transfer legs still use their existing stop-to-stop paths. Missing access points show a station location, not a fabricated entrance. Accessibility is displayed when explicitly listed; no wheelchair-safe route guarantee. Exact boarding/alighting platform or bus bay is shown only when supplied; optional observed-sign comparison is passenger-entered, not automatic platform recognition.
- Wrong-direction alerts include earlier stops and up to twelve distinct same-route alternative branches from published trip patterns. Two time-separated accurate fixes progressing along one candidate are required, excluding planned-stop proximity. Passenger may dismiss the alert or replan. GPS does not identify the actual vehicle; underground and parallel services may remain undetectable.
- Walking mode displays remaining mapped distance/time when the GPS match is unambiguous, safety cues only when provider instructions mention crossings/stairs/bridges/underpasses/lifts, and possible off-route warning from two good fixes. Existing two-fix auto-advance and manual next controls retained. Whole-leg completion remains manual. No automatic accessibility or crossing safety validation.
- Driving speech now avoids interrupting an existing utterance for ordinary guidance; turn announcements retry on later fixes rather than queuing stale turns. Existing driving route/lane/traffic features retained. Provider module exposes capability flags and AMap/Mapbox/TomTom/ORS fallback ordering. AMap map renderer and individual lane guidance remain disabled pending authorization and actual data; existing explicit AMap routing opt-in and independent preview retained. No new paid API or credentials added.
- Tests: 27 Node offline suites, V38/V41/V42 transit mock browser regressions and V37 driving mock browser regression, inline and standalone JS syntax. Live feeds/providers, actual mobile/road navigation, full-map browser integration and Netlify deployment unverified. Pending external dependencies: live signals/parking, authoritative integrated fare tables, indoor pathways, offline routing/map packages, project-wide billing limits. GitHub unchanged by this ZIP release.

# V42 — Platform guidance and safer public transport journeys

- Both server and browser GTFS planners retain explicit `platform_code`, stop-specific headsign, station parent/entrance records and wheelchair flags. Platform and bus bay details are shown in journey cards and active guidance, including before boarding. Missing numbers remain unknown; check station signage. Entrance/exit candidates are ranked by straight-line proximity to the preceding/following walking endpoint, not by indoor route length; the optional map button marks the published access point. No invented station access or platform numbers.
- A backward timetable calculation identifies the latest estimated start for the chosen fixed stop/route chain on the selected service days, using the original transfer/walking estimates and a two-minute boarding buffer. This is not a global last-train search. The separate connection-risk assessment uses routed walk times when present and checks downstream selected departures and final-service cutoffs; it is conservative during ongoing legs and does not promise a successful connection.
- Optional GPS detects potential reverse travel only after boarding is confirmed and two distinct earlier stops on the same trip are encountered in reverse order with adequate accuracy. It cannot detect all opposite branches, wrong platforms or underground movement; no automatic replan or alighting.
- Walking maneuver auto-advance requires two fresh accurate readings near the target along the mapped path; ambiguous geometry or weak GPS pauses advancement. Manual next remains available. Whole-leg completion is passenger-confirmed.
- Existing driving navigation, AMap feature flags and map preview remain unchanged; no paid APIs added. No live Malaysian feed coverage, real-world GPS or indoor station connectivity verified. Platform assignments may change operationally.
- Tests: 26 Node offline test suites, V38/V41 simulated phone regressions, V42 simulated phone platform/access/GPS tests, inline JS syntax and archive integrity.

# V41 — Walking instructions, final-service warnings and next-leg continuation

- Use **Walk** beside Find route to calculate a standalone pedestrian route. Mapbox walking or configured ORS provides real mapped paths and turn instructions; no straight-line directions are fabricated. Public transport walk/transfer legs use the same provider steps. In the journey guide, use **Next walking instruction** and manually confirm each walking phase. Optional GPS displays approximate distance along the mapped path only with sufficiently accurate fresh fixes; it does not auto-advance turns or claim indoor positioning. Walk route replanning is user-triggered. No new mandatory API key; existing routing quotas apply.
- Both browser and Netlify GTFS timetable engines now attach the last available departure for the selected service day, exact boarding/alighting stop IDs and same route. Calendar exceptions and service times past midnight are respected; frequency-derived departures are explicitly estimates. The boarding guide displays that time and warns within 30 minutes or after the final departure, with an optional spoken reminder. This is not a guarantee of the final possible connecting journey, live service availability or overnight service across subsequent service days. Bundled non-timetable routes cannot provide this warning.
- For a planned ordered itinerary, after the existing GPS arrival check at an intermediate stop, the navigation screen offers **Confirm stop & start next leg**. Confirm only when safely stopped. The next precomputed leg loads and starts GPS navigation without manually closing guidance and reopening the itinerary. Existing manual next-leg workflow remains available. This uses earlier leg estimates, not continuous waypoint optimization; the GPS session is restarted for the next leg and travel times can become stale. No automatic skipping of stops. If the destination no longer matches the planned stop, the continuation is not offered.
- Tested: 25 Node offline test files (including schedule fixture assertions and new pedestrian and final-service tests), V38/V40 simulated browser regressions, V41 simulated phone guide/next-leg UI, inline JavaScript syntax and archive integrity. No live provider calls, full-map browser end-to-end tests, actual road/walking journeys, or deployed Netlify verification in this release.
- Pending: actual AMap lane data and full navigation map (authorization), traffic light phase/countdown and live parking (source data), complete authoritative cross-line fares, full offline mapping/routing, automatic wrong-direction detection, indoor station guidance and project-wide billing caps. No claims of completion for these. No credentials added or GitHub changes made.

# V40 — Consolidated journey tools, preferences and connectivity

- Open Driving → Journey tools. Add up to five ordered intermediate stops by address or coordinates (confirm geocoded result), reorder or remove them, then calculate the complete itinerary. Load each precomputed leg separately; start guidance, close it at the stop, confirm arrival while safely stopped and load the next leg. This is **not** automatic continuous waypoint routing or optimization. Leg estimates are calculated together, exclude dwell time, and can become stale. Rerouting within each leg preserves its next stop and selected extra exclusions. Search edits and mode changes invalidate the itinerary.
- In Parking & route facilities, use Estimate detour & add stop. It calculates origin→facility→destination and compares with the current selected route only if provider, toll classification and exclusion preferences match. Estimate is based on earlier route time versus newly calculated legs, not simultaneous traffic measurements. The chosen stop is not made a destination until the user loads its leg.
- Save destinations with labels such as Home, Work or favourites. Stored in local browser storage only, with remove controls; no accounts, no synchronization. Only save private locations on a trusted browser. Preferences are also stored locally. Extra highway, ferry and unpaved-road exclusions are Mapbox-only and explicitly fail without configured Mapbox or if the provider reports violations; no silent fallback. Provider data may be incomplete. Existing toll selection applies.
- Connectivity: while the existing page remains open, route geometry and instructions are retained in memory. Offline warning shown and new routing/rechecks paused; on reconnection fresh GPS can resume rerouting. Offline map tile download, offline reload and local routing engine are not included. Battery saver throttles camera animations to at most one every 2.5 seconds during follow mode, not GPS readings or safety checks. Actual battery savings unmeasured.
- API panel displays server configuration flags, not live connectivity. Optional limit of 10/25/50 routing-function attempts per tab (off by default); counts attempts/failures only, resets on reload, does not track provider billing or enforce project-wide limits. Third-party direct calls and vendor retries are not measured. Existing AMap authorization controls retained; independent preview requires deliberate approval and credential entry. No keys embedded or new paid services enabled.
- Remaining dependencies: verified AMap lane data/full map integration; live traffic-light phase/countdown; live parking occupancy; authoritative complete cross-line fares; full offline maps/routing and background GPS; remaining advanced public transport features (verified last-train connections, wrong-direction detection, turn-by-turn walking and station exit routing); project-wide API quotas. No claim of completion for those features.
- Testing: 24 offline test files, mocked phone journey-tools UI, V37 road alerts, V38 transport and V39 facility browser tests, inline JavaScript syntax and archive integrity. No live API requests, physical driving, real GPS, device battery testing or end-to-end deployment verification. GitHub remains unchanged; replace files with extracted ZIP contents.

# V39 — Destination parking, mapped entrances and route facilities

- After calculating a driving route, press **Parking & route facilities** or open the panel above the route cards. Local searches use the bundled Nawira snapshot (25 Nov 2026): parking within 1.5 km of the destination, and petrol, EV charging, R&R and clinics within 500 m of the selected route geometry. Results ordered by distance from destination or along the planned route, not driving detour. No live spaces, chargers, access or rates inferred.
- Optional **Refresh parking from OSM** fetches parking tags via a bounded Overpass lookup, adds mapped fee/charge/access/hours when supplied, and merges nearby duplicates. Online restaurant/toilet searches use a bounded 500 m route corridor (up to 20 km, simplified with 25 m tolerance and at most 120 vertices). Public services may be rate limited or unavailable. The online request shares the selected coordinates or route with the public Overpass service. No new API key required.
- **Mapped entrances** queries only entrance nodes belonging to the exact selected OSM way; node/relation destinations or missing identities are reported unavailable. Explicitly private/no-access and service/emergency/exit-only entrances are excluded from online results. A mapped entrance is not necessarily drivable. No entrance fabricated from a building centre. Parking access from bundled data is unverified.
- Parking walking check is explicit, using the existing Netlify walking endpoint (Mapbox or ORS). It returns routed distance/time if configured and available. It may count toward existing provider quota. Otherwise show unavailable. No air-distance substitution. No parking-to-destination multi-leg itinerary or waypoint insertion yet.
- **Show on map** uses an independent marker. **Plan route to here** or **Use entrance as destination** requires confirmation and replaces (not appends to) the destination; no automatic rerouting via a facility. The panel is hidden and actions blocked in active driving navigation. Results clear on route selection/reset and stale lookups cannot overwrite new results.
- Existing V38 public transport navigation, V37 driving alerts/rerouting and all provider activation settings retained. AMap stays disabled by default. No live API credentials added. Offline JavaScript suites (23) and simulated V39, V38 and V37 browser tests passed; inline JS syntax and ZIP integrity checked. Live Overpass/parking/entrance coverage, end-to-end map rendering, real walking paths and physical road tests remain unverified.

---

# V34 — Optional AMap overseas Web Service routing (experimental)

- Existing Mapbox/ORS/TomTom and browser OSRM fallbacks remain. AMap is OFF by default; creating an API key alone does not activate requests. Do not enable until AMap confirms overseas routing authorization, cost/quotas and permission to show routes on the existing MapLibre map. Official docs: https://mapsplatform.opnavi.com/api/web-service/guide/routes
- Store a replacement `AMAP_API_KEY` only in Netlify Functions environment variables. Never embed the key in HTML or share it. Once permissions and price are accepted, add `AMAP_ROUTING_ENABLED=true` to Functions environment and redeploy. With both configured, driving routes try AMap first, falling back on provider errors. Set the flag false to return to existing routing. Enabling is not a spending cap; requests may be billable, including recalculations. Keep disabled if no acceptable quota/plan is confirmed. Walking remains unchanged.
- `/.netlify/functions/config-status` reports `amapConfigured` and `amapRoutingEnabled` booleans only. It does not contact AMap or verify authorization. No secret returned.
- Uses documented overseas v3 driving endpoint, English actions, step geometry, reported traffic segments and traffic-light count where supplied. Directional lane instructions enter left/right/middle/turn lane are passed to the existing visual/voice navigation. No per-lane arrow arrays or exact lane counts are generated by this adapter. It does not mix Mapbox lane arrows from a separate route with AMap instructions. Existing Mapbox lanes continue on Mapbox routes. AMap traffic segments are shown by the existing optional provider traffic overlay, not refreshed continuously. No AMap toll amounts in RM, signal countdown, incident feed, Places, JS map, or native SDK integration. Avoid-toll AMap routes require explicitly zero reported tolls and toll distance; otherwise fallback. Geometry is validated and disconnected steps rejected.
- 18 offline JavaScript suites including mocked AMap directions passed. No live API calls, permission, Malaysian coverage, route instruction position, browser rendering or physical navigation verified. Existing Excel fare matrix remains pending. Treat as experimental until live testing and permission confirmation.

---

# V33 — Free destination opening hours and ETA alerts

- No Google API, billing, or scraping. Existing Mapbox configuration remains unchanged.
- Exact selected Malaysian OSM element lookup remains the automatic default. If it has a website tag, a direct website verification link is shown. Google Maps opens as a separate manual reference via its search URL; results are not retrieved by the app.
- For missing/incorrect opening hours, open **Enter or correct hours**, enter e.g. `Mo-Su 10:00-22:00` or `Mo-Fr 09:00-18:00; Sa 10:00-14:00; Su off`, and apply. `24/7` and supported split/overnight intervals work. Manual overrides stay in memory for the current tab and exact destination, including switching driving/transit. Reloading clears them. The user is responsible for verifying their entries.
- Optional curated official-site data: a site administrator may set `OFFICIAL_HOURS_JSON` in Netlify Functions environment variables. Format: an object keyed by exact `N:123`, `W:123` or `R:123` OSM identity, each containing `hours` (supported weekly syntax), `website` (HTTP(S) exact branch source), and `checked` (YYYY-MM-DD). Records older than 30 days are rejected. The registry is empty by default; only add verified and permitted data. This is a maintained reference, not automated arbitrary website scraping or live website extraction. The function never requests user-supplied website URLs.
- Shows current listed status and next opening, expected arrival status, closing-soon (30 minutes remaining at arrival), and next opening after a closed arrival. Complex rules such as holiday exceptions remain unknown rather than guessed. Last order is not inferred.
- In GPS navigation, non-repeating spoken warnings follow the existing voice preference, and are deferred until a valid GPS fix with no imminent lane/turn prompt and no speech in progress. ETA changes including reroutes update the visible warning. These are foreground in-app notices, not background push alerts. All schedule evaluation is Malaysia time.
- Tests: 17 offline JS suites and simulated V31/V32/V33 browser tests. Live OSM/website data, device audio and physical road tests remain unverified.

---

# Marauder’s Map V30 — navigation interface

- Integrated blue maneuver banner and lane strip; white arrows identify provider-reported route-compatible lanes.
- Floating lane bubble is projected at the next reported junction, follows camera movement, hides if off-screen or obstructed, and clears on guidance pause or exit. In GPS mode it appears only within 500 m of the event. No lane is invented and no actual vehicle lane is identified.
- Full-map navigation in portrait and landscape; dark bottom journey card includes destination, approximate Malaysia-time ETA, distance, toll estimate and progress. ETA is based on the remaining fraction of the route duration, not a continuously refreshed prediction.
- Navigation uses a blue selected route and hides alternative routes; exit restores original route colours. Traffic overlays remain optional. Both 3D roads and 3D buildings remain manually activated. The existing road-view renderer approximates road geometry; no surveyed Mapbox 3D Lanes imagery is included.
- Existing V29 fare database is unchanged. The separately supplied Excel fare matrix is reserved for a subsequent update.
- No new mandatory API keys. Existing Netlify `MAPBOX_ACCESS_TOKEN` remains the same.
- Testing: run `node tests/*.test.js` individually (e.g. `for t in tests/*.test.js; do node "$t" || exit 1; done`). The optional `tests/v30-browser.py` checks the navigation UI with simulated map/route responses using Python Playwright and Chromium. It does not test live maps or GPS.

---

# V28 additions
- Configure MAPBOX_ACCESS_TOKEN in Netlify project environment variables (Functions scope), redeploy. `/.netlify/functions/config-status` reports whether the key is configured, not whether it works.
- Current-lane detection UI and hooks removed; route-compatible lane recommendations remain.
- Mapbox route-specific incident markers and list, based on data returned when routing. No Waze feed or continuous refresh.
- Shah Alam fare matrix transcribed manually from supplied Rapid Rail image (20 stations, cash/cashless/concession); only applied to single-ride Shah Alam itineraries. Other uploaded matrices are too low resolution to transcribe reliably; no inferred amounts.

# Marauder’s Map V26 — Mapbox routing and mapped traffic signals

## Configure in Netlify
Set `MAPBOX_ACCESS_TOKEN` to your Mapbox **public** `pk.` token, with Functions scope. No token is bundled. Redeploy after setting it. Mapbox Directions is tried first for walking and traffic-aware driving; existing configured ORS/TomTom services and browser OSRM driving fallback remain. Use is billable according to your Mapbox plan. If a restricted token rejects server-side requests, consult Mapbox token restrictions before creating a separate least-privilege token. No live provider call was made during packaging. Routes are held in session memory, not stored as a reusable database. The application does not add Mapbox Search, Map Matching or native 3D Lanes in this revision.

GrabMaps example requires OAuth client credentials, not a Mapbox token. See https://developer.maps.grab.com/documentation/authentication. GrabMaps is not connected yet; do not paste the client secret into HTML. Its map style is a separate base-map integration, and its route signal count is not a live red/green countdown. Keep current MapLibre base map for compatibility with road/building layers. Do not add fake signal timing.

## Traffic signals
Bundled 12,845 coordinates from Nawira export 25 Nov 2026 `map/traffic_lights.csv` (Nawira / OpenStreetMap contributors, ODbL 1.0; source README in data/nawira). The map shows neutral icons for mapped signals within 18 m of route geometry, groups adjacent positions within 35 m along the path, and reports approximate remaining groups and distance along the route during accurate GPS guidance. Parallel roads, flyovers, duplicate lights and unmapped lights can cause incorrect counts. Not a live signal state or confirmed approach. No countdown or permission-to-proceed indication.

## Transit fixes
Backup walking legs now have endpoint coordinates and explicit feature indices. Automatically request pedestrian geometry for selected itinerary; report routed distance/time separately from initial timetable assumptions, warn if longer walking may affect connections. Missing paths remain explicitly straight-line estimates. Only published rail shapes matched by line name are used to replace schematic rail geometry; station sequences are never promoted to verified solid paths. No new surveyed railway shapes bundled. Exact schedule replanning with routed access times remains pending.

## Testing
All previous 12 test files and new V26 mock tests passed; inline script syntax and ZIP integrity checked. Actual Mapbox authentication, Malaysian routing coverage, browser rendering and real GPS remain unverified.

---

# Marauder's Map V25

## Added in V25
- Public transport route geometry now prefers mapped line shapes instead of simple station-to-station displacement when line data is available.
- Walking and transfer legs now auto-refresh to a routed path when the routing function is reachable.
- Backup rail route view now also uses mapped line geometry when available.

## Notes
- If Netlify Functions are unavailable, walking sections fall back to straight or estimated geometry.
- Some rail services may still remain schematic if official shapes are not available in the loaded data.

---

# Marauder’s Map V22 — Optional 3D road view

- Select a driving route, open **Navigation**, then tap **3D roads**. This mode uses the existing MapLibre engine with a pitched camera and geographic road-surface layers, keeping 3D buildings independently controlled and OFF on startup. Toggle the same control to restore normal route styling and pitch. Overview returns to the ordinary map; Follow restores the road mode if selected.
- The selected path follows the actual routing-provider centreline and is highlighted blue with directional chevrons in V30 navigation. Blue means the selected route, **not traffic conditions**. Route alternatives are hidden in navigation and restored on exit. The car marker is a stylized GPS-position marker, not lane-level localization.
- Local roads are requested from OpenStreetMap through Overpass only while the road view is enabled (bounded nearby query, timeout, short-lived in-memory cache). Width uses mapped `width` where present, otherwise estimated using lane count or road class. Divider counts are generated only when `lanes` is explicitly mapped. Divider placement and pattern are schematic, not verified markings. Bridge geometry uses mapped `bridge`/`layer` attributes with estimated display heights; tunnels are omitted from the surface overlay. The routing line itself is not elevation-aware. Parallel carriageways, levels, widths and ramp merges may not align exactly. Use road signs, never the rendering alone, for lane decisions.
- If Overpass is unavailable, a 7.5 m illustrative road ribbon follows the local selected route, without fabricated lane markings. Status text explains the data source and approximation. No true HD lane data or Amap imagery is bundled. Existing provider-derived junction lane recommendations remain in the lane panel. No new API key or graphics library required. OpenStreetMap data © OpenStreetMap contributors, ODbL; https://www.openstreetmap.org/copyright .
- Road-level historical congestion colours and separate mapped signboards are not implemented in this revision; existing historical traffic estimates and available provider road/exit text remain. No festive traffic prediction added.
- Testing: existing eight offline suites plus two new road geometry/controller suites passed. Inline and changed script syntax verified. Live Overpass and MapLibre rendering, actual mobile GPS and road testing remain unverified.

Deploy the entire extracted ZIP through the existing Netlify build workflow. No Supabase required.

---

# V19 — Amap-inspired navigation interface

- Upgrades V18’s navigation display only: dark maneuver header, provider-derived vector lane arrows, perspective schematic of the reported approach lanes with an independent route geometry inset, and bottom journey summary (duration, distance, total estimated tolls).
- Tap Navigation after selecting a driving route. The mobile navigation view expands the map and restores the previous planning layout on close. It does not activate 3D buildings. Use Hide junction to reclaim map space.
- V30 white lane arrows are route-compatible; muted blue arrows indicate other lanes. The roadway schematic highlights compatible lanes; it does not represent surveyed road widths, precise lane positions or the actual view through the windshield. A route shape inset comes from the selected route geometry. No proprietary Amap SDK or map imagery is used.
- GPS-assisted remaining duration and distance are coarse proportional estimates, not a fresh traffic ETA. The toll amount is for the entire selected route, not the remaining portion. The existing V18 GPS accuracy guard, voice and rerouting logic is retained; only use navigation if it is safe to do so and follow road signs.
- Tests: seven existing Node test suites passed; isolated Chromium navigation UI tests with simulated route data passed at 390×844, 360×640 and 1280×800, including compatible lane highlighting, diagram toggle and close/restore. Live map services, GPS, and route imagery were not tested.
- Reference: https://lbs.amap.com/api/navigation-sdk-for-android/guide/custom-ui/custom-ui-elements — visual hierarchy only.

Deploy the entire extracted project using Netlify build configuration as before. No extra API key is needed for this UI revision.

---

# Marauder’s Map V15 — Nawira data and navigation interface

## Deploy
Extract the ZIP. Deploy the entire project through Netlify Git integration or `npx netlify-cli deploy --prod --build` (after logging in and linking your site). Static drag-and-drop of index.html alone will not deploy functions. Node 22. No Supabase, no npm dependencies. Netlify quotas apply. The existing parchment intro, weather and map are retained.

### Optional environment variables (Netlify project settings → Environment variables)
- `ORS_API_KEY`: OpenRouteService API key for mapped walking paths. On a selected public transport journey, choose **Check actual walking paths**. The app calls the pedestrian directions service for each walking/transfer leg and warns if the revised walking time could miss a connection. Without a key or usable response, the route remains an estimate. The initial transit search uses straight-line distances with a 35% detour allowance at 4 km/h, not pedestrian routing; a verified path does not re-optimize the entire timetable journey. Transfer access and station gates may not be mapped.
- `TOMTOM_API_KEY`: TomTom Routing API key for traffic-adjusted driving times, delays and toll-road sections. If missing or unavailable, the app falls back to OSRM and explicitly labels times as standard estimates. Toll avoidance is requested independently and is not a guarantee of zero charges. API quotas and provider terms apply. Keys remain server-side.

## Timetable public transport (no vehicle tracking)
- Source: official Malaysia GTFS Static API, CC BY 4.0: https://developer.data.gov.my/realtime-api/gtfs-static . Uses Rapid Rail KL, KTMB, Rapid KL buses, MRT feeder buses and Rapid Penang buses where available.
- Select a departure date/time in Malaysia time (UTC+8), or Depart now. Search compares train + walk, bus + walk, train + bus + walk. Reads calendar.txt, calendar_dates.txt, trips, stop_times and frequencies; handles trips after midnight (GTFS extended times), service exceptions and scheduled pickup/dropoff restrictions. Frequency services without exact_times=1 use an estimated departure grid based on the published headway. No realtime positions or arrival promises.
- Shows published/estimated departure and arrival, waiting time, walking, transfers and total duration. Uses nearby stops up to 2.5 km straight-line, mapped passenger routes, explicit GTFS transfer links and proximity candidates. Allows two minutes boarding margin; transfer links use minimum times where supplied. Search horizon is eight hours; returns one candidate per journey type, not exhaustive alternatives. No service with missing/invalid calendar or stop times is silently assumed; incomplete trips may be skipped. Frequency-based times, estimated walking, service changes, access restrictions and transfer feasibility must be confirmed with the operator. Dashed coloured route lines are schematic when GTFS geometry is unavailable. No live vehicle positions.
- Fare calculation only for unambiguous route-specific flat MYR GTFS legacy fare rules, where provided. Sums separate-ticket fares only if every ride has a price. Does not model integrated fares, zone pricing, passes or discounts. Otherwise shows unavailable and operator links. No fabricated prices.
- Feed downloads/parsing cached for one hour per warm instance; cold start downloads or search may exceed Netlify limits, particularly with large feeds. Partial failures are disclosed. Live GTFS endpoints were not accessible in the development environment; actual coverage/performance must be verified after deployment.

## Driving and toll prices
- Distinct alternative colours and selectable routes retained. With/without mapped tolls comparison retained. Traffic-aware if configured; otherwise OSRM fallback.
- Manual class 1 toll calculator loads the independent Kadar Tol Malaysia dataset (https://mohdsyahid.github.io/kadar-tol-malaysia/), derived from LLM rates. Select a highway, entry and exit plaza, then add segments to total selected charges in RM. This is NOT automatically matched to your route, and some flat/barrier tolls are missing. Verify using https://www.llm.gov.my/ or the concessionaire. Dataset availability and freshness are not guaranteed; no prices guessed. No automatic nationwide toll total.

## Tests
Run `node tests/schedule.test.js`. Synthetic tests verify rail+bus, waiting, missed connection, calendar exceptions, weekend, frequency departures, and flat fares. Node syntax checked for all functions and inline JavaScript. Live GTFS, toll dataset, ORS and TomTom calls, browser rendering, and real journeys have not been verified in this environment. No API keys included.

## V13 — independent rail network and resilient transit search

The public transport tab automatically enables the rail network. Use **Rail lines / Hide rail lines** on the map to toggle it in other modes. The network does not depend on a successful journey search. It shows route names, colours, stations and published GTFS shapes; dashed coloured lines represent schematic stop-to-stop geometry when shapes are absent. Muted OpenStreetMap rail infrastructure is the fallback, not a verified passenger route. OSM tile coverage, tags and zoom levels affect that fallback. No invented geometry or timetables. Existing journey, driving, weather, parchment and optional API features are retained.

**Deploy via Git or Netlify CLI with `--build`**: the build command `node scripts/prepare-data.js` retrieves and validates the published GTFS ZIPs, saves them under `data/`, and prepares a separate rail network JSON file. The included ZIP does not contain live GTFS feeds; network access was unavailable in the development environment. The worker first uses deployed snapshots (if older than 24 hours, it tries a fresh official download first). Direct official downloads depend on the user's network and CORS permissions. If browser processing fails, the app tries the Netlify rail function. The network map has a separate rail-only endpoint and does not download bus schedules to draw lines. Kuala Lumpur journey queries no longer load Rapid Penang feeds. The worker caches feed downloads within a page session, and displays progress and data timestamps. Rebuild/redeploy regularly to refresh static snapshots, especially KTMB daily timetables. A static drag-and-drop deployment without a build may still work if direct API access is permitted, but cannot guarantee snapshots or serverless fallbacks. Keep `assets/`, `data/`, `scripts/`, `netlify/`, `netlify.toml` and `index.html` together. Do not deploy only index.html.

If unavailable, the app reports place-search failure, dataset download/processing errors or unavailable server endpoint separately. Google Maps transit is an external fallback, not a result calculated by this app. No real-time bus tracking. Data: data.gov.my (CC BY 4.0); OpenStreetMap contributors and OpenFreeMap.

Test commands: `node tests/schedule.test.js` and `node tests/network.test.js`. Tests use synthetic data to exercise scheduled routes, ZIP decompression in browser-compatible code, partial feeds, rail shapes, missing-shape fallback and station markers. Live feeds and Netlify deployment are unverified.


## V14 — 2D default, route labels and mobile layout
- Flat 2D default, with extruded buildings disabled until the user manually activates 3D buildings. Route searches never enable buildings automatically. Grey-to-charcoal buildings appear only where map tiles contain building data and zoom is sufficiently close (12.5+). The selected building visibility persists through searches, Clear and mode changes during the page session. Reload starts in 2D.
- Driving alternatives retain distinct colours and display selectable duration markers along their paths, plus a matching scrollable on-map route bar. Toll-avoidance labels reflect provider results, not guaranteed toll amounts.
- The desktop sidebar scrolls internally. On mobile the map and independently scrollable details share the dynamic viewport; Expand map / Show details switches to full-map view. Search results scroll into view; the line legend is collapsible.
- Bundled station sequences are embedded in index.html, so eight Rapid KL routes can display without an API call. 187 station entries (interchange stations may appear in multiple lines). Covers Ampang, Sri Petaling, Kelana Jaya, Kajang, Putrajaya, Monorail, Shah Alam and Sunway BRT. Source: Prasarana GTFS, CC BY 4.0, processed by https://github.com/mohdsyahid/rapidkl-malaysia/tree/main/docs/data, snapshot generated 31 Aug 2026; coordinates and ordered station sequences transcribed into assets/rail-backup.js. The embedded data is schematic, not exact tracks, and does not contain schedules, fares or live status.
- If both endpoints are close enough to supported stations, the bundled route planner shows a suggested sequence of lines, direction, boarding/alighting stations and estimated straight-line access. Candidate ranking uses a heuristic, not published journey times. Transfers use same-name stations and a short list of named interchanges, with a distance constraint; physical access is not verified. Suggested routes are NOT confirmed services for the selected departure time. Confirm operating hours and last services, particularly at night. Regular buses, KTM and actual timetables still require GTFS. The official timetable worker and server endpoint are tried concurrently, and replace the backup route on success. The fallback remains visible when official requests fail; no invented departure or arrival times.
- The selected journey uses a stronger coloured line and white outline, while the background network is dimmed. On-map labels show line names and the summary bar shows the selected services. Published GTFS geometries are preferred where available; dashed lines are schematic.

### V14 deployment and verification
Deploy the complete project using Git integration or Netlify CLI with the build command enabled. The included data/manifest.json is empty because the live GTFS downloads could not be reached in the development environment; build preparation must fetch the actual timetable datasets on Netlify. Check the build log for `Prepared rapid`, `Prepared bus`, `Prepared feeder`, and `Prepared ktmb`. If those messages are absent, the timetable data may not be available. The embedded Rapid KL route-only backup is independent of the build and can work on static hosting provided the map/geocoding services load. Opening index.html directly does not deploy Netlify Functions. No Supabase.

Tests: `node tests/backup.test.js`, `node tests/schedule.test.js`, `node tests/network.test.js`. Chromium UI tests using a simulated map and API responses passed at 1440×800, 390×844 and 375×667: flat default, previous automatic buildings state (V14 before manual-only patch), route-only transfer with failed timetables, dim background network, viewport containment, expand/collapse map, selectable on-map driving duration labels. These are simulated integration tests, not live map-tile or provider verification. Live Maluri-to-LifeCare address routing, exact track geometry, live schedule availability and actual Netlify deployment are unverified.

## V14.1 — manual-only 3D buildings
3D starts off on each page load. Only the 3D buildings button changes its visibility; changing mode, searching, and clearing routes do not change that choice. Route fitting preserves the current camera pitch. Tilt view is separate. All other V14 features and live-service limitations remain.

## V15 — Nawira data and map-first interface

The supplied Nawira open-data export was generated on 25 November 2026 at 02:00 MYT. V15 includes independent, attributed JSON derivatives in `data/nawira/`: 70 class-1 fixed plaza records, 92 directional entry/exit fares, 471 toll booth points, 33,098 speed-limit segments, 65 mapped cameras, 16,704 transit stops, 426 route descriptions, 6,852 historical bus-wait records and nearby facilities. See `data/nawira/SOURCE-README.txt` for original provenance and ODbL 1.0 / CC BY 4.0 terms. Derived datasets are distributed with this package under the corresponding original licences. Rebuild from a new export with `python scripts/import-nawira.py /path/to/nawira-export.zip`; the current script's snapshot date is specific to the supplied November 25 export and must be updated before importing a newer snapshot.

- Automatic toll estimates for Class 1 only: compare route geometry to toll coordinates and known travel direction, group nearby duplicate fixed plaza records, and price unambiguous directional entry/exit pairs. Geometric matching is approximate: parallel lanes, interchanges and missing records can cause false positives or omissions. Detected rates are not independently verified; displayed sums cover matched plazas only. Missing or ambiguous rates remain unknown, and a successful avoid-toll request with no detected conflict is labelled an estimated zero, not a guarantee. No automatic PLUS fare coverage in the Nawira snapshot. Manual LLM-derived entry/exit calculator remains separate. Build optionally caches LLM-derived datasets from https://mohdsyahid.github.io/kadar-tol-malaysia/; the ZIP does not include fetched LLM data and the build download is unverified. Verify against LLM or the highway operator. No direct undocumented LLM API integration.
- Historical traffic context uses published city/hour quiet-road ratios, not live road speeds or automatic recalculation of the OSRM journey duration. Optional TomTom ETA remains available. Road-specific historical times are not integrated into the routing engine. Public holiday state selection is approximate. Bus waiting estimates are a separate route reference, not added to GTFS scheduled journeys. Stops and route descriptions do not replace the GTFS timetable.
- Nearby transit stops, petrol, clinics, parking, EV, R&R and exits use bundled coordinates; the original other POI searches remain. Optional speed limits and mapped camera markers are informational, not validated live guidance. Always follow posted signs. No location history is added by these datasets.
- Route cards prioritize duration, distance, toll estimate and traffic source; map labels include time and toll. Secondary traffic and toll tools are collapsed by default. Mobile map is larger by default, with a tap-to-expand journey sheet and existing full-map control. The new layout draws on general navigation-first patterns and Nawira's publicly described features; the Nawira live UI could not be accessed for a visual comparison. The original Marauder’s Map parchment, manual-only 3D, weather, rail network and timetable planner are retained.
- No Nawira API key is included. API authentication and endpoints were not verified; the app uses the supplied static export, not live API calls. Rotate any previously shared key before future use. No Supabase required. Build and Netlify Functions still required for online provider fallbacks. No successful live GTFS, LLM or Nawira API calls verified here.

Tests: `node tests/nawira.test.js`, `node tests/backup.test.js`, `node tests/network.test.js`, `node tests/schedule.test.js`. Synthetic data and route tests passed. Chromium tests with simulated map/routing services and actual bundled Nawira JSON passed for route labels, route selection, manual-only 3D, and mobile sheet resizing at 1440×800, 390×844 and 375×667. These are not live map or actual road journey tests.

## V16 — historical road travel and PLUS matching

### Historical road estimates
- `data/nawira/history/` includes 28,869 road records (55 spatial tiles) selected from the supplied Nawira 25 Nov 2026 export: at least five weighted readings and 12 known quarter-hour slots. The road geometry and four daily 15-minute profiles are bundled; ratios are quantized to increments of 0.04; missing or out-of-range readings are not filled. Attribution: Nawira, © OpenStreetMap contributors; ODbL 1.0, as in SOURCE-README.txt. Rebuild with `python scripts/import-history.py /path/to/export.zip` (update snapshot date if importing a newer export).
- Driving route samples are compared with nearby, similarly directed road geometries. Ambiguous parallel matches with dissimilar ratios are skipped. The historical scenario weights the ratio by matched route distance and uses the standard routing ETA as a quiet-road proxy; uncovered distance retains baseline. At least 50% matched distance is required to display a scenario. Distance weighting is not a segment-time calculation; the scenario is approximate and may over/underestimate real travel. It is displayed separately from the main route ETA, and never applied on top of TomTom traffic-adjusted routes. It uses the selected departure's 15-minute bin for the whole trip, and federal holidays rather than state-specific holiday rules for road matching. No claim of live traffic.

### PLUS automatic fare matching (conditional)
- `scripts/prepare-llm.js` downloads the independent LLM-derived public fare dataset, then `scripts/prepare-plus.js` attempts to pair exact normalized names from OpenStreetMap PLUS-operated named toll booths with unambiguous plaza IDs in the PLUS fare table. It requires a directional Class 1 fare and exactly two distinct on-route plaza matches. Nearby or ambiguous hits, missing rates and overlapping existing Nawira matches are not silently resolved. Toll geometry is approximate, not a guarantee of crossing a plaza or a complete fare. Verify against LLM or PLUS. No reverse fare inferred. OSM data is ODbL 1.0; preserve attribution and source notices.
- The official LLM GIS toll-plaza layer (https://gis02.llm.gov.my/llmsmpt/rest/services/GIS_LLM/PLAZA_TOL/MapServer/0) and PLUS GIS layer (https://eland.plus.com.my/server/rest/services/GDMS_V5/TMC_V3/MapServer/4) were identified as potential verification sources; their data/redistribution terms and live queries have not been verified. They are not downloaded or redistributed by this package.
- The independent rate snapshot and OSM queries were not reachable in development, so **no PLUS fare or named-plaza snapshot is bundled**. The Netlify build attempts to create `data/llm/plus-matched.json`; check for `PLUS matched:` in the build log. If unsuccessful, automatic PLUS coverage remains unavailable and the app reports that fact. Existing Nawira toll matching and manual calculator remain. This is not a direct LLM API connection. No Nawira API key or undocumented API calls included.

### Public transport
- Fastest, least walking, fewest changes and lowest known fare selectors compare the scheduled results already returned by the GTFS planner. They do not generate additional route combinations, and unknown fares are excluded from cheapest selection. Timetables (not live positions), optional ORS walking checks and the existing station-sequence fallback remain. No complete new fare database or verified live timetable access added.
- All previous map features, manual 3D toggle and mobile layout retained. No Supabase. Deploy the full ZIP with Netlify build enabled.

### V16 tests
`node tests/v16.test.js`, plus existing `backup`, `network`, `schedule`, `nawira` tests and inline JS syntax checks passed. V16 tests use synthetic routes and fare records, not actual PLUS journeys. No live services or browser rendering verified for this revision.

## V17 — Lane guidance (no festive-season prediction)
- Select a driving route, then tap **Lane guidance** on the map. Preview mapped lane groups in order with Prev/Next, or use Map to inspect their location. Highlighted lanes are provider-reported compatible/recommended lanes; no lane count or recommendation is guessed.
- OSRM intersections supply `lanes[].indications` and `valid`; TomTom (optional existing `TOMTOM_API_KEY`) requests lane sections and text instructions, using `directions` and `follow`. No extra API key is needed for OSRM lane data. If the selected route lacks mapped lanes, guidance is unavailable. Malaysia coverage varies, and live service responses have not been verified in this environment.
- **Follow GPS** is opt-in, browser location permission and HTTPS required. It is experimental route-progress assistance, not a full navigation or lane-position detection system. It suppresses instructions for poor GPS accuracy, off-route positions and uncertain progress. Start near the selected route origin. No automatic rerouting or background tracking. Close the panel, change routes/modes, or leave the page to stop tracking. Never operate the controls while driving; road signs and markings override this preview.
- V16 features retained, including manual-only 3D buildings, timetable planning, toll estimates and historical traffic. No festive-season prediction added. Tests: `node tests/lanes.test.js` plus existing tests. Browser rendering and live provider data require deployment validation.

## V18 — Voice, automatic rerouting and junction view
- In driving mode, choose a route, open Lane guidance, turn Voice on and select Follow GPS. English speech uses the device's Web Speech synthesis, with a preferred female English voice if installed and volume 80%. GPS prompts occur once per mapped junction/distance stage (500, 200 and 60 m bands); no voice lane claims without provider lane information. Audio availability depends on browser, permissions and installed voices. No background navigation.
- Automatic rerouting is enabled during the explicitly started GPS session, and can be switched off. It requires GPS accuracy of 25 m or better, at least three separated off-route fixes over eight seconds, and a distance greater than 55 m (or twice reported accuracy). A 30-second cooldown limits retries; an unsuccessful request retains the old route. The replacement is requested from the current fix to the original destination with the selected avoid-toll preference preserved. The route is committed only if the active route/session has not changed; the GPS session then resumes. Location is transmitted to the route provider when recalculating. GPS can still confuse parallel roads or stacked junctions; follow road signs, and never operate controls while driving.
- Junction view renders the selected route geometry locally with reported lane arrows, not photorealistic imagery, road widths, or reconstructed surrounding ramps. No actual junction-image dataset has been supplied. Lane-level GPS positioning is not provided. Other V17 features remain, including optional-only 3D and timetable-based transit. No festive-season prediction added.
- Tests: `node tests/navigation.test.js` plus all previous offline tests and inline JavaScript syntax checks. Tests exercise pure helpers and synthetic route data; browser speech, real GPS, reroute integration, live provider responses and mobile visual layout have not been verified for V18.


## V20 notes
- Mobile driving guidance restyled for a clearer phone-first navigation view.
- Added route-direction chevrons on the selected driving route.
- Added floating speed / speed-limit badges and a vertical route-progress bar in navigation mode.
- Speed-limit badge uses a nearest-segment best effort from bundled Nawira limits when available; otherwise it shows a dash.

## V21 — Map-first interface
- Five-screen visual refresh: search, driving choices, navigation, timetable choices, trip details. Timetable options show line chips and a connected journey timeline. The mobile sheet can expand by tapping or swiping its handle.
- Selected route uses thicker zoom-dependent styling and canvas-generated white directional chevrons. Navigation has a compact maneuver banner, larger lane strip, collapsible junction diagram, compact trip summary and More controls.
- GPS-assisted navigation displays a car marker at the accepted GPS fix and can follow the route bearing. Overview pauses camera following; Follow resumes it. Optional tilt and 3D controls remain manual. Position and lane advice are not surveyed lane-level navigation.
- GPS speed is displayed only when the device supplies a valid speed; preview never substitutes average route speed. Unverified speed-limit values are not shown in the navigation HUD; the existing mapped speed-limit overlay remains accessible from driving settings. The neutral progress indicator represents trip progress, not traffic conditions.
- Actual provider turn instructions supplement lane events when lane data is missing; no lanes are inferred. Junction illustrations remain schematic. Public transport data and toll limitations remain unchanged.
- Verification: offline test suites and isolated navigation layout tests (390×844, 360×640, 1280×800) using simulated map and route data. Live road GPS, map rendering, network services, and all five screens on physical phones are not verified.

## V23 — adaptive layout, historical route colours and mapped sign previews
- Responsive layout uses viewport width and coarse pointer + portrait orientation for touch tablets up to 1024 CSS pixels. Wide/landscape devices use the side panel; CSS reacts without reload. No device ID or user-agent tracking.
- In Navigation > 3D roads > More > Historical colours, matched Nawira route intervals are coloured by the selected departure time's historical ratio. Grey means unknown. This is not live congestion. Historical colours can be calculated separately for routes with live traffic ETA; they do not modify that ETA.
- Destination/ref text is rendered as a schematic green sign only for directionally matched one-way OSM road segments. This is not a surveyed overhead sign or verified exit instruction.
- No surveyed lane geometry, precise lane position or new API key. Offline tests only; real driving and device layout require verification.

V23 validation: 11 offline Node test suites, inline JavaScript syntax checks, and Chromium CSS-only viewport tests (390×844 and 360×640 phones, 820×1180 touch tablet, 1180×820 landscape tablet, 1366×768 desktop). CSS tests use static sample UI content, not live maps or GPS.

## V24 — experimental imported HD lane geometry

V24 adds **Navigation → More → HD lane data**. It accepts a local GeoJSON file, displays its lane polygon boundaries on the map at zoom 15.5 and above, and tests a moving GPS fix against the imported polygons. The file remains in the browser's memory and is cleared on reload; do not put restricted commercial data into a public Netlify deployment. No survey data is bundled. This is a custom import contract, not a direct HERE, Mapbox or MyRTKnet integration. The polygon overlay is a 2D footprint on the map; surveyed vertical road surfaces and connectivity are not yet rendered. The existing V23 approximate road rendering is unchanged.

### Import contract
- GeoJSON `FeatureCollection` in WGS84 longitude/latitude. Root `metadata`: `source`, `license`, `surveyDate` (YYYY-MM-DD), `horizontalAccuracyM` (positive, at most 1 metre; declared, not independently verified).
- Each feature: a closed `Polygon` without holes, unique string `properties.id`, string `properties.road`, optional string `properties.label`, numeric `properties.bearing` (travel direction in degrees clockwise from north, 0–<360). Split curves into sections where a representative bearing is appropriate. Include all adjacent and vertically overlapping lanes to reduce false matches. A licensed exporter must convert its own dataset to this contract and independently validate the geometry, datum, topology, survey date and accuracy. Incomplete coverage can produce incorrect matches.
- Import limit: 25 MB, 10,000 polygons, 500,000 vertices. The importer validates basic structure, not surveying quality or polygon topology.
- Lane matching is experimental: fresh browser fixes reporting <=1 m horizontal accuracy, speed >=2 m/s, compatible heading, uncertainty margin fully inside one polygon, no competing or overlapping polygon, and three distinct readings over at least 1 second. The reported uncertainty is not a guarantee; the app never asserts an exact lane or uses these matches to generate lane-change instructions. Expired or ambiguous readings show unknown. This is not a driving safety system.
- For higher precision, investigate a compatible RTK receiver and JUPEM MyRTKnet corrections; whether the receiver's fixes reach the browser depends on its operating-system integration. No direct NTRIP client or native GNSS integration is included. Do not enter RTK credentials in the public website.
- Data sources to investigate: https://www.here.com/platform/hd-live-map and https://www.jupem.gov.my/en/carian/papar/post/78 . Confirm Malaysian lane-level coverage, web display/processing rights, access and costs with the provider. A traffic or ordinary routing API key is not sufficient.

Test: `node tests/hd-lanes.test.js` (synthetic fixture only). No live receiver, Malaysian HD data or road test was available.

## V27 — provider-independent navigation polish
- GrabMaps remains optional and is not connected (early access unavailable). No Grab credentials needed.
- Mapbox token: set `MAPBOX_ACCESS_TOKEN` in Netlify Functions environment and redeploy. Never commit a token. Mapbox Directions remains preferred with configured fallbacks.
- Navigation > 3D roads > More > Provider traffic: displays returned Mapbox congestion annotations only when they align with the full route geometry. It is a snapshot at route calculation, not a streaming traffic feed. Historical colours remain a separate mode.
- Traffic light dashboard shows approximate remaining mapped signal groups, not signal state or countdown. No countdown data available.
- `scripts/prepare-rail-geometry.js` attempts an OSM passenger-route relation snapshot at build time for known Rapid KL routes. It rejects disconnected member chains and checks all bundled station positions in travel order. Only complete matching routes are saved; network availability and OSM completeness determine coverage. GTFS official shapes remain preferred. OSM data © OpenStreetMap contributors (ODbL), https://www.openstreetmap.org/copyright.
- Selected journey omits unmatched train/bus geometry and unavailable pedestrian paths rather than presenting displacement as a navigable route. The independent network overview can still show explicitly schematic lines. Actual walking distances update when returned by Mapbox/ORS; initial route selection is still estimated and a missed scheduled connection is flagged, not silently rescheduled.
- Local OSM download attempt failed (network/DNS unavailable); no fresh OSM snapshot is bundled. Live API, phone and actual journey tests are still required. No surveyed HD lane data or signal phase/timing data supplied.

## V29 — Supplied Rapid KL and KTM fares
- Adds 377 source fare lookup rows (including shared branch and station aliases) from `rapid_kl_mrt_lrt_monorail_brt_exact_fare_tables.md` and `ktmb_komuter_latest_fare_tables.md`; retains the V28 Shah Alam matrix.
- Hub-based LRT/MRT/KTM tables are not complete origin-destination matrices. Reverse hub prices assume symmetry and are labelled estimates. No subtraction, interpolation or invented missing fares.
- Monorail and BRT matrices provide cashless fares only; exact cash and concession amounts are not derived from generic discounts.
- KTM Komuter uses standard cashless or concession fares, not an assumed Touch 'n Go discount. ETS, Intercity and Shuttle fares are excluded from the Komuter planner.
- Paid-area connections are grouped using the supplied guide; explicitly listed matching cross-line examples are used only for cashless. Separate tickets are shown separately. Unknown transfer rules or missing prices prevent a complete total and cheapest-fare ranking.
- The fare selector changes all displayed candidate fares and the lowest-available-fare ranking. Ordinary bus fares are not covered by the supplied tables.
- Sources are user-supplied and not independently verified; confirm fares with operators before travel. Existing Mapbox environment variable remains unchanged.
- All 15 offline test files and inline JavaScript syntax checks passed. Live routing and browser rendering for V29 have not been verified.

## V31 — voice navigation and rerouting
- Start navigation now opens guidance and starts foreground GPS tracking from a user click. Route preview remains available separately. Voice defaults on where the browser supports speech synthesis; English, preferred female voice if installed, 80% volume. Voice and reroute switches are visible in the primary control row; optional 3D roads are in More.
- Voice prompts at approximately 500, 200 and 60 m where GPS updates allow, with provider turn and lane information. No lane is invented when the provider lacks lane data.
- Rerouting requires at least three distinct accurate off-route fixes over eight seconds, with 30-second request cooldown. A replacement respects the selected avoid-tolls policy, retains the GPS watch and restarts progress tracking; failure retains the previous route. Stale fixes and poor GPS accuracy pause guidance. Two distinct near-destination fixes end guidance.
- Foreground browser navigation only; GPS permissions, device speech voices, HTTPS and working routing services required. Lock-screen/background operation and actual road accuracy are not guaranteed. Tests use mocked routes, GPS and speech, not a road test. Existing fare data retained; newly supplied Excel matrix is not integrated in this navigation-focused release.

## V32 — destination opening hours
- Opening-hours lookup uses the exact Photon/OpenStreetMap element ID returned by the destination search, not a nearby shop or inferred business. Netlify `place-hours` queries its OSM record and caches briefly. No extra API key. Data attribution: OpenStreetMap contributors (ODbL), https://www.openstreetmap.org/copyright.
- Route cards display listed hours, current/arrival status, and a 30-minute closing-soon warning. Driving warnings update with selected route/GPS ETA; timetable journeys use scheduled arrival in MYT. Unknown arrival uses current status only. A compact in-app warning is visible in navigation; no background push or audible shop notifications.
- Supports simple weekly hours, split shifts, overnight periods and 24/7. Complex public-holiday, seasonal, overlapping and exception rules report unknown rather than assuming open. Even simple listed hours may differ during holidays or temporary closures. Missing OSM IDs, non-Malaysia records or failed requests report unavailable. Check the shop directly before travelling. Use Refresh hours to retry.
- Existing routing and Mapbox token setup unchanged. Live OSM API availability and actual phone navigation remain unverified.

## V35 — optional AMap display preview and route guidance

- From the existing map controls choose **Map provider**. Opens an independent AMap test page, not a replacement navigation renderer. The original MapLibre map is still the default; route overlays, GPS and navigation stay there. The preview starts flat with building blocks requested off; 3D perspective is manual. The Singapore JS endpoint and `showOversea: true` follow https://mapsplatform.opnavi.com/api/maps-javascript-api/add-a-map . No AMap script is loaded until the user explicitly confirms overseas authorization, permitted use and cost, then enters test credentials. No credentials are saved in the project or local storage. The documented browser security-code method makes the code visible to the browser, so use restricted, rotated test credentials only; production proxy/security configuration and full renderer switching are pending written AMap authorization. Do not commit keys. No API requests were made to AMap during development.
- Existing AMap routing stays disabled unless server environment variables opt in. AMap's terms restrict competitive/recreated services and use of its content; obtain explicit written permission covering the intended app and cross-provider display before enabling either service (https://mapsplatform.opnavi.com/api/policies/terms). An active key is not evidence of free access.
- Navigation shows a distance-aligned vertical traffic snapshot (green low, amber moderate, red heavy, dark red severe, grey unknown) with a separate GPS progress marker. Mapbox segments require congestion array alignment with route geometry; AMap and unmatched routes show unknown in this bar. It is not live refreshed. Junction enlargement can now show the route bend alone when no lane data exists; no lane arrows invented. Existing provider lanes, voice, rerouting, 3D settings and closing alerts remain.
- `assets/workbook-fares.js` contains ten user-supplied workbook matrices, 8,808 nonzero directional entries (four off-diagonal zero values excluded). The workbook contradicts itself and earlier sources: e.g. Bandar Utama–Johan Setia cashless is RM8.10 in the workbook and RM4.30 in the Rapid Rail poster. Thus the workbook fallback is OFF by default; enable **Use unverified workbook estimates for missing fares** in the transit fare card. Existing poster and guide rates take precedence; workbook results are explicitly labelled estimates. Unknown paid-area cross-line fares remain unavailable; no full integrated cross-line fare matrix was provided. Workbook station names are matched conservatively; ambiguous names remain unknown. These figures have not been verified against operators.
- Tests: all 19 Node offline test files, inline script syntax, existing V30 layout/V31 GPS/V33 hours mock browser regression and new AMap preview mock. No live AMap or GPS road tests. GitHub can hold the extracted files; static hosting alone cannot run the existing Netlify functions. Do not upload secrets.

## V36 — driving reliability and consecutive guidance
- Shows provider-reported exit numbers, road references and sign destinations when supplied. No invented highway signs or lane data. A second actual maneuver within 300 m appears in the blue banner; closely spaced turns (within 120 m) are included in near/soon voice instructions.
- Smart zoom varies with GPS speed and upcoming maneuver distance, with a separate close-up range for optional 3D road mode; disable in More. Smooths route-derived bearing across the ±180° boundary. Does not detect the occupied lane.
- GPS accuracy badge and 15-second fresh-fix watchdog pause guidance on weak/lost GPS. No dead reckoning in tunnels. Fresh readings resume guidance; prior rerouting safeguards remain in place.
- Screen wake lock requested only during active GPS guidance, if browser supports it. Releases on stop/page hide and attempts reacquisition on returning to foreground. Optional toggle under More. Not a background-navigation guarantee.
- Existing AMap integration remains opt-in/disabled by default. No credential or new paid API calls added. Other roadmap items (proactive traffic rerouting, transit guidance, parking, full offline routes, provider dashboard) are not implemented by this release.
- Tests: all existing Node suites and V36 helper suite, existing simulated browser suites and V36 mock GPS/wake-lock test. Actual road, live providers, OS power management and mobile voice still require field tests.

## V37 — Proactive traffic alternatives and road alerts

- Ahead alerts use route-specific Mapbox incident coordinates and the existing Nawira toll estimates. Alerts show the next matched item within 2 km, with optional voice when within 600 m and no imminent turn or speech. Toll crossings are approximate, not confirmed charges; unmapped incident positions are omitted from distance-based warnings. These are route snapshots, not continuous live feeds.
- Optional traffic alternatives: only on a Mapbox traffic-aware route with sufficient coverage, checks begin five minutes after opting in and are capped at six per GPS session, with at least ten minutes of remaining travel. A candidate must appear to save at least 3 min and 10% compared with the earlier route estimate, and differ geometrically. This is NOT a simultaneous live comparison of both routes. Existing toll avoidance is preserved where the provider returns a compatible route; other toll costs may differ. The driver must confirm while safely stopped (GPS speed must be known and <=3 km/h); stale offers are rejected. A failed check does not replace the original route. The check never falls back to another provider.
- To enable on Netlify, set `TRAFFIC_CHECK_ENABLED=true` (Functions scope) and configure existing `MAPBOX_ACCESS_TOKEN`. Leave unset for zero extra proactive traffic checks. After deployment, enable Traffic checks under More during a GPS session and accept the cost notice. API requests may count against allowances or incur charges; the per-session cap is client-side, not a project-wide quota or billing guarantee. AMap remains disabled by default. No extra API credentials required.
- Tests: all 21 Node offline suites, inline JS syntax, simulated V36 GPS and V37 road alert / route confirmation tests. Actual Mapbox traffic coverage, physical driving, pricing and mobile rendering of the new alerts have not been validated. GitHub source package only; not deployed or pushed to a repository.

## V38 — Active public transport guide

- Select a scheduled transit journey and press **Start step-by-step journey**. The guide overlays the map and separates walking, boarding, riding and transferring into passenger-confirmed steps. Use Back or End as needed. The station-only fallback offers the guide only if the timetable request fails, without countdowns.
- Published and frequency-estimated boarding/arrival countdowns use the timetable's Malaysia wall-clock epoch, independent of the device timezone. A past departure is a warning to verify/replan, not proof of a missed vehicle. A two-minute scheduled arrival reminder is not a live vehicle position.
- Voice guidance uses the device's speech synthesis (English, preferred female voice if available, 80% volume). GPS reminders are off initially. If enabled, two fresh, accurate fixes near the planned alighting stop can trigger a proximity reminder. Stop coordinates come from the selected trip's stop sequence or the bundled station fallback. Nearby tracks/stops, weak GPS, underground reception, and timetable delays can affect reminders. Verify signs and announcements; the guide never automatically advances, boards, or alights. Background/locked-screen operation is not guaranteed.
- **Replan here** requires an accurate recent GPS fix; it uses the current location as the origin, retains the destination, and searches with the current Malaysia time. Otherwise edit the origin and search again. Replanning is passenger-initiated, and uses the existing timetable and walking providers. No new API or mandatory subscription. Existing driving route warnings and AMap opt-in settings are unchanged.
- Tests: all 22 Node test files passed; V38 isolated browser guide test and V37 simulated driving regression passed. JavaScript syntax and ZIP integrity checked. No live GTFS, actual phone location/voice, full integrated map browser, or physical journey verification performed in this release. Last-train availability, live vehicle positions, platform/exit data, automatic wrong-direction detection and turn-by-turn walking instructions are not implemented by this guide.

## V45 — offline journey library and mandatory platform comparison
- Public transport > **Offline journeys**: prepare the offline viewer while online (HTTPS or localhost), then select a route and press **Save to offline journey library**. Open saved journeys and bookmark that page before travelling. The service worker precaches only the local viewer HTML and three local JS assets; no provider map tiles, routing responses, API tokens or GPS histories are cached. Save up to 12 itineraries in local browser storage, open/delete them individually. The viewer shows the saved platform, direction, next stops, arrival platform and manual journey steps. It works as a reference, not live timetable or route guidance; saved services may have changed. Browser storage can be evicted, so retain the existing text export as a backup. No full offline street map, GPS turn-by-turn or offline rerouting engine is included. Use on a trusted device.
- Published boarding platform/bay now requires a nonblank matching label plus direction confirmation on every boarding step. A differing label requires explicit operator-confirmed change. When no published platform exists, direction confirmation is still required, but no platform is fabricated. Applies to online and saved journeys; no automatic physical platform identification or live platform feed is available. The checkpoint is a passenger confirmation, not a guarantee or a physical safety system.
- Optional shared routing ceiling across Netlify function instances: set `ROUTING_SHARED_BUDGET_ENABLED=true`, positive integer `ROUTING_SHARED_DAILY_LIMIT`, `ROUTING_REDIS_REST_URL` (HTTPS Redis REST command endpoint supporting EVAL), `ROUTING_REDIS_REST_TOKEN`, and unique `ROUTING_BUDGET_NAMESPACE` in Functions environment. Do not commit the token. Leave disabled to preserve existing setup. Atomic Redis script counts external routing attempts, with UTC day rollover and 48-hour expiry. When enabled, missing config, Redis errors and exhausted allowance deny further server routing attempts with HTTP 429; the driving client does not fall back to public OSRM on that response. Redis service availability, security and costs must be checked before enabling. Does not cover direct browser services, map tiles, GTFS downloads, other endpoints, or provider-side charges; this is not a project-wide billing cap. Configure actual provider quotas separately. No mandatory new credentials.
- Tests: 29 offline Node test files passed, V42 simulated phone regression and V45 isolated saved-journey viewer with mock local storage passed, inline JS syntax verified. Real service-worker reload test `python tests/v45-browser.py` blocked by browser environment policy on localhost (run on an authorized local development machine); Netlify HTTPS, offline cache behavior, Redis service, physical GPS and live operator coverage not yet verified. Existing V44 features retained; no live platform changes, new fare matrix, AMap authorization, traffic signal countdown or parking occupancy data supplied.

## V46 — Alighting alerts and offline route diagrams

Based on V45. The passenger must start step-by-step guidance and enable GPS reminders. During a confirmed ride, two fresh, accurate fixes near an unambiguous penultimate stop produce a prepare-to-alight alert; two fixes near the destination produce a stronger alighting reminder. Timetable reminders are separately labelled and never assert actual arrival. GPS proximity is not proof of a train stopping; passengers must verify signage and explicitly confirm alighting. The next published connecting platform is shown when available. Voice and supported-device vibration are attempted. Optional device alerts require notification permission and an active service worker; they are local notifications from the running page, not server Web Push. The notification click returns to the app if possible. No guaranteed closed-browser/locked-screen tracking. Optional Screen Wake Lock requests foreground screen retention and can be released by the OS; no guarantee. Weak/ambiguous/stale fixes do not trigger location alerts. No automatic journey advancement from GPS.

Saved journeys now include bounded, local-only route diagrams (mapped geometry when available, otherwise clearly labelled schematic connections), saved walking instructions and published indoor transfer instructions. The existing library key is retained for compatibility; older saved journeys can be re-saved to obtain diagrams. No map tile caching or offline routing graph. Saved coordinates may reveal travel locations; delete journeys on shared devices. Cache version bumped to v46.

Tests: 30 Node test files, isolated V42 phone regression, V46 arrival phone simulation and V46 offline viewer diagram test. Physical trips, actual device notifications, service-worker offline reload and provider coverage are not verified. Actual AMap navigation/lane data, live operator parking/signal/platform/rail updates, complete integrated fares and full offline rerouting remain dependent on external data/authorization or a local routing engine. GitHub not modified.

## V47 — Plain-language arrival and station reference guidance (29 Nov 2026)
- Replaces passenger-facing “alight” wording with “get off”; preserves internal schema names (`alightingPlatform`, etc.) for compatibility.
- Adds a persistent next-step station card before arrival, after passenger confirmation and on the connecting boarding screen. Separate station-reference guidance from live/GTFS data. Uses train line + direction, not a direction alone, to look up usual platforms at the three MRT stations.
- Bukit Bintang MRT: Exit D for Lot 10/Pavilion and Monorail link; street-level transfer requires tapping out and in. Other documented exits A/C/E/F are available as named-landmark references (not a complete directory). Merdeka: internal Entrance C link to Plaza Rakyat LRT without leaving paid area. TRX: usual platform 1/3 on B5 for Kajang/Putrajaya Sentral; 2/4 on B7 for Kwasa Damansara, distinguished by line. B2 mall link and exits A/B when destination names match. Static station guides are advisory; operator signs and staff override references. A difference from GTFS is called out; no invented live assignment.
- Final walks prefer matching named GTFS entrance coordinates when available and close to the station. If no matching coordinates exist, the landmark exit reference is separate from the mapped walk; replan from actual exit if needed. Exact indoor turns, accessibility and closures remain unverified; existing GTFS pathway instructions retained.
- Offline viewer preserves destination name and uses the same station-reference logic. Cache version V47 synchronized in worker and preparation script. Existing saved journeys remain readable. No new API keys or dependencies. No direct GitHub modification.
- References (accessed 29 Nov 2026): https://www.mrt.com.my/stations/Bukit_Bintang_Station.htm ; https://en.wikipedia.org/wiki/Bukit_Bintang_MRT_station ; https://www.mrt.com.my/stations/Merdeka_Station.htm ; https://www.mrt.com.my/stations/Tun_Razak_Exchange_Station.htm ; https://www.mymrt.com.my/projects/kajang-line/stations/tun-razak-exchange/ ; https://www.klia2.info/rail/mrt-ssp/tun-razak-exchange-mrt-station/ ; https://www.klia2.info/rail/mrt-sbk/bukit-bintang-mrt-station/ ; https://www.klia2.info/rail/mrt-sbk/merdeka-mrt-station/ . MRT Corp confirms the interchange layout; detailed static platform and exit references come from public station guides, not live operator feeds.
- Tests: 31 Node test files, simulated phone arrival/transfer cards, simulated storage offline viewer. Physical station verification, deployed offline cache reload and live Netlify testing remain pending. Other V46 external-data tasks unchanged.

## V48 — Extended Klang Valley station & platform reference guidance (29 Nov 2026)

- Base: `marauders_map_v47_netlify.zip`. Existing features and files preserved. New interchange references for Pasar Seni, Masjid Jamek, Muzium Negara / KL Sentral, Maluri, Titiwangsa, Chan Sow Lin and Ampang Park, including reverse transfers and Ampang / Sri Petaling branch guidance at Chan Sow Lin. The prior Bukit Bintang, Merdeka / Plaza Rakyat and TRX references are retained.
- Paid-area guidance explicitly distinguishes internal connections from separate fare-gate transfers at Ampang Park and KL Sentral / Muzium Negara. References appear while approaching the station, during transfer and before boarding. All station reference URLs are embedded in `assets/transit-guide.js`; they are secondary public station descriptions, not a live operator feed. Follow current signs and staff if arrangements change.
- Added usual platform/floor references for documented direction pairs at Pasar Seni, Muzium Negara, Maluri, Titiwangsa, Chan Sow Lin MRT and Ampang Park. No fixed Monorail terminal or undocumented branch platform is guessed. Published GTFS labels take priority; conflicts are displayed. When GTFS has no number, a documented usual platform is labelled as such and used in the sign comparison checkpoint. Direction must also be confirmed. An operator-confirmed different platform can be acknowledged explicitly.
- Destination exit matching expanded for the MRT stations above, using specific landmark names and documented access signs. Ambiguous or unknown destinations retain sign-based fallback. A matching mapped GTFS access point is preferred for the outside walking route; no coordinates or surveyed indoor paths are invented. Masjid Jamek and KL Sentral have general exit guidance where exact exit numbers are not established. MRT-specific numbered exits are not applied to passengers arriving on an unrelated line.
- Offline viewer uses the same reference logic and sign comparison. Offline worker and preparation cache version advanced together to V48. Existing saved journeys remain readable.
- Tests: `node --test tests/*.test.js` (32 test files); `python tests/v48-browser.py` (isolated Chromium 360px viewport, simulated local storage); regression tests `v47-browser.py`, `v46-browser.py`, `v46-viewer-browser.py`. No live service, full app deployed browser test, physical station validation, or real offline reload performed. Platform changes, full offline map routing and AMap authorization remain external dependencies. No new keys, dependencies or direct GitHub updates.

## V49 — Eight additional Klang Valley interchange groups
- Base: V48 Netlify ZIP. Adds Hang Tuah, Abdullah Hukum, Bandar Tasik Selatan, Kwasa Damansara, Sungai Buloh, Subang Jaya, Putra Heights and Kajang. The station-reference set now covers 18 groups. Passenger wording, arrival alerts, walking navigation and all earlier station data retained.
- Internal paid-area transfers: Hang Tuah LRT/Monorail (different levels), Kwasa Damansara MRT/MRT (check actual arrival level; two island levels), Putra Heights LRT/LRT (usual central island 1A/1B). Separate operator gates: Abdullah Hukum, Bandar Tasik Selatan, Sungai Buloh, Subang Jaya and Kajang. Instructions work in both transfer directions and appear on approach, during transfer and at boarding. At Bandar Tasik Selatan, KLIA Transit is the airport service, not KLIA Ekspres.
- Documented usual boarding labels for Hang Tuah, Kwasa Damansara, Sungai Buloh MRT, Subang Jaya LRT, Putra Heights and Kajang MRT; terminal arrival assignments are not inferred from departure references. GTFS published labels override static references; passenger confirms direction and platform. No fixed KTM platform guesses. Exact station matching for new groups prevents conflating Kajang with Stadium Kajang/Kajang 2. Sources are linked in `assets/transit-guide.js` (MRT Corp and static public station guides, checked 29 Nov 2026).
- Named destination guidance for Mid Valley/The Gardens via KL Eco City, TBS bus terminal bridge, Subang Parade/SS16, Kwasa Damansara main entrance, Sungai Buloh street bridge, Putra Heights street access, Hang Tuah street access, and documented Kajang Exit A/B. Named links are advisory, not surveyed walking coordinates. Use actual signs and continue mapped walking from the actual exit. Offline viewer shares the same logic; offline cache updated to v49.
- Tests: `node --test tests/*.test.js` (33 files), `python tests/v49-browser.py` (360px Chromium, simulated local storage), and V48, V47, V46, V46 viewer browser regressions. No live train feed/field station verification, actual offline reload, full deployed app or Netlify testing. No new dependencies or mandatory credentials, no direct GitHub modification. Full offline map/rerouting, live platform changes and AMap authorization remain pending.

## V50 — Expanded interchange and BRT guidance

- Builds on V49; retains the existing route planner, navigation, arrival reminders, platform confirmation and saved journeys. Adds eight bidirectional reference groups: Sungai Besi, Kampung Batu, Sri Damansara Timur/Kepong Sentral, Putrajaya Sentral/Putrajaya & Cyberjaya, Dang Wangi/Bukit Nanas, Sultan Ismail/Medan Tuanku, USJ 7, and Setia Jaya/Sunway-Setia Jaya. BRT service names work for both bus and rail-classified GTFS legs. This does not add a new live BRT feed.
- All seven Sunway BRT stop references now have boarding or destination-access guidance. Specific exit references include Quill City Mall (Medan Tuanku E), Jalan Suasa at Sungai Besi A, Kampung Batu A, Taman Midah A/B, Taman Connaught C and the Cheras Sentral mall side. Sungai Besi MRT's documented Putrajaya-bound platform 1 is a static fallback, not a live assignment. Unknown platforms are not guessed.
- Generic guidance for unlisted rail stations uses published platform, direction and level when provided; otherwise asks users to follow signs. Known GTFS accessible access points are named, but no step-free continuity or lift availability is guaranteed. No new indoor positioning or routing graph is introduced. Station reference URLs are in assets/transit-guide.js. Station lookup aliases are exact for the new locations.
- Offline worker cache version updated. Automated tests: all 34 Node test files; V49 and V50 simulated mobile/offline viewer scripts. These tests are not proof of live feed coverage, actual offline reload, or real station/road navigation. No new API credentials needed. Unverified platform numbers, physical accessibility, complete individual station exit coverage and live changes remain pending.

## V51 — Network-wide railway station directory and journey guidance
- Master: V50 ZIP; no GitHub or deployment changes. New `stations.html` is linked from the transit planner and saved-journey viewer. Search/filter by station and line; direction/next-stop order, documented usual platforms/floors, documented exits and reference links are shown. The offline worker caches this directory when offline preparation succeeds.
- 349 directory entries: 187 existing Rapid KL line-stop records (Ampang 18, Sri Petaling 29, Kelana Jaya 37, Kajang 29, Putrajaya 36, Monorail 11, Sunway BRT 7, Shah Alam 20); 156 existing KTM records from `data/nawira/transit-stops.json`; 6 KLIA Transit station references. These are not 349 unique physical stations or a claim that every listed stop is currently in service. Shah Alam is explicitly status-unverified and KTM station records do not establish any particular train's stopping pattern. KLIA Transit directory does not introduce an ERL timetable/routing feed. KLIA Ekspres is not treated as an all-stops Transit service.
- All station entries can use the existing trip-specific platform, direction, get-off alert and walking navigation. The station guide prefers the selected trip's actual next stop, otherwise labels a matching bundled direction/adjacent stop as a usual reference. Exact platform numbers are never generated from station order. No fixed platform is added where evidence is missing. A reference listing alone never creates a trip or confirms live operation. Unknown station names still receive generic journey guidance when present in a trip.
- Added eight documented exit reference groups: Cochrane, Bandar Utama, Surian, Mutiara Damansara, Hospital Kuala Lumpur, Raja Uda, Conlay and KLCC LRT. Existing 26 detailed interchange groups retained. Additional published entrance/exit coordinates are used if available (proximity, not guaranteed shortest walking route); mapped exits are not substituted for a different documented exit number. Saved journeys now retain bounded access-point names/coordinates, access role and published level; data stays local. No new indoor positioning, live lift availability or full offline street routing.
- Source notes: bundled Rapid KL GTFS-derived station sequences and KTM snapshot as documented in previous versions; official GTFS API https://developer.data.gov.my/realtime-api/gtfs-static ; MRT Corp station directories https://www.mymrt.com.my/projects/kajang-line/stations/ and https://www.mymrt.com.my/projects/putrajaya-line/stations/ ; KLIA Transit https://www.kliaekspres.com/products-fares/klia-transit/ . New landmark-level sources: https://www.mrt.com.my/stations/Jalan_Cochrane_Station.htm ; https://mrt.com.my/stations/Bandar_Utama_Station.htm ; https://en.wikipedia.org/wiki/Surian_MRT_station ; https://www.mrt.com.my/stations/Mutiara_Damansara_Station.htm ; https://www.klia2.info/rail/mrt-ssp/hospital-kuala-lumpur-mrt-station-putrajaya-line/ ; https://mrt.com.my/ssp/Raja_Uda_Station.htm ; https://www.mrt.com.my/ssp/Conlay_Station.htm ; https://www.suriaklcc.com.my/getting-to-suria-klcc/ . Static public references; check local signs. Full exact platform/exit/indoor data for all stations is not available in the supplied project. Live coverage, station layouts, service changes, and physical navigation are unverified.
- Fixed prior offline preparation cache-version mismatch; cache now includes the new directory and scripts. Test commands: `node --test tests/*.test.js` (35 files), `python tests/v51-browser.py` and `python tests/v50-browser.py` (simulated Chromium, 360px wide). Updated V48's previous null expectation to require generic LRT guidance without incorrectly borrowing an MRT exit. Tests do not establish actual offline service-worker reload, live feeds or Netlify deployment.

## V52 — Passenger recovery, fares and navigation refinements

- No new live train timing or vehicle tracking. Existing published timetable planning and labelled estimates remain.
- Missed-stop warning uses the next eight eligible downstream stops of the actual scheduled trip, two distinct accurate GPS fixes and ambiguity checks. It does not advance a journey or prove the passenger is aboard. Confirm announcements and replan from a safe station. No GPS-only detection when underground or browser suspension prevents fixes.
- Service disruption controls link to operator updates and allow passengers to exclude selected route names and request a fresh journey. Both browser and Netlify planners exclude those routes; unfiltered backup routes are suppressed while exclusions are active. No automatic operator alert feed connected.
- Fare calculator retains conservative paid-area ticket grouping, adds published GTFS route-level flat fares where unambiguous (payment mode unspecified; marked estimates), and the official KLIA Transit standard adult fare matrix, including a standalone station-directory fare calculator. Unknown integrated fares are not assumed zero. KLIA Transit is not yet an added timetable routing feed. Official fare source: https://www.kliaekspres.com/products-fares/klia-transit/ (checked 2026-11-30); no generic concession assumption or online discount included.
- Station facilities: selected MRT station references list documented lifts and toilets, with additional facilities at Bukit Bintang. Official MRT Corp station-page links included. Current availability not verified. Other stations remain unknown. No guessed carriage positioning: passenger can save checked personal references for a specific line, destination, direction and exit/transfer instruction locally, and retrieve them on future matching journeys. No authoritative carriage-position dataset bundled.
- Walking: north-referenced mapped-path bearing with accurate GPS, plus an explicit off-route replanning button. No unsupported phone-orientation or step-free claims.
- Driving: speed-aware advance voice-warning distance; all previous driving, lane, toll and junction features retained. No new AMap authorization or live signal data.
- Offline station directory caches the additional facility and fare scripts. Saved itinerary functionality retained; full offline maps/rerouting and physical offline reloading remain unverified.
- Tests: 36 Node test files passed; V46, V51 and V52 simulated mobile browser scripts passed. Live operator feeds, actual road/train trips, deployed Netlify, and real background/underground GPS remain unverified.

## V53 — Driving maneuver, junction, rerouting and speed-limit upgrade

- Driving displays the next two distinct provider maneuvers after the active instruction, within 1.5 km of the active turn. The existing close-turn voice cue remains, and distances between maneuvers are distinguished from distance to the active turn.
- Automatically show a schematic junction approach when the driver enters a speed-adjusted 150–450 m window, including on mobile. Direction arrows and a junction marker show the route shape when reported lanes are unavailable. Actual lane arrows still depend on the route provider; no lane count is inferred. The junction display can be turned off.
- GPS route matching prefers a bounded recent-progress corridor at self-crossings and detects possible reverse travel when a reliable device heading disagrees. Rerouting still requires sustained off-route readings (3 samples over at least 8 seconds), online access and existing request-budget approval. Failed requests back off to 60 and then 120 seconds; a safely stopped driver with fresh GPS may explicitly retry after 15 seconds. Existing toll/exclusion settings and previous-route fallback remain. Heading/GPS cannot reliably distinguish parallel roads or all stacked interchanges.
- The driving speed dashboard now loads the bundled Nawira/OpenStreetMap mapped speed-limit reference (source description in data/nawira/SOURCE-README.txt). A local spatial index checks heading alignment and three nearby route samples; conflicting nearby limits, weak GPS, off-route travel and unknown coverage suppress the limit. Two sustained overspeed readings trigger visual warnings and optional voice with cooldown. Lower mapped limits can be previewed within 350 m (sampled approximate distance, not exact sign location). Turn instructions take priority near maneuvers. Speed warnings can be disabled in More. These are static mapped values, not live legal limit verification, sign recognition, or enforcement; obey posted signs.
- No new mandatory API, no live train countdown, and no changes to the fare, station, transit or walking implementations. Offline viewer cache names advanced together; this does not add full offline driving or rerouting.
- Tests: 37 Node test files, V36 and V53 simulated driving browser scripts and V52 simulated transit/station browser script. Live road trips, actual phone GPS accuracy, deployed Netlify and actual provider lane coverage remain unverified.

## V54 — Combined driving, walking and passenger navigation improvements
- Base: V53 ZIP. No fuel-cost estimation, no live train countdown or live train tracking. Existing route ranking, route exclusions, toll lookup, optional traffic-aware alternatives, destination closing warnings, station directory, carriage references, offline passenger library and AMap feature flags retained.
- Driving: route cards identify shortest returned distance and lowest toll estimate only when every returned toll estimate is complete. Roundabout exit numbers are read from actual provider maneuvers and illustrated with a roundabout symbol; no invented exit numbers. Existing exit signage, junction diagrams, GPS recovery and rerouting remain active. Explicit road closure labels are distinguished in existing provider incident warnings. No guaranteed closure avoidance or road-level/elevation detection.
- Destination: optional OSM parking access and drop-off searches around the destination, excluding explicitly private/no-access and explicitly exit-only parking points. A parking entrance tag can describe an exit too; access, direction, ownership and stopping permission are NOT established. User confirms candidate before rerouting. Standalone walking can use mapped entrances belonging to a selected OSM building way. Sources: https://wiki.openstreetmap.org/wiki/Tag:amenity%3Dparking_entrance .
- Walking: optional ORS wheelchair route profile (existing ORS_API_KEY required, no normal-foot or Mapbox fallback for wheelchair mode). Mapped accessibility not a guarantee of actual step-free access. Source: https://giscience.github.io/openrouteservice/api-reference/endpoints/directions/routing-options . Added optional permission-based compass direction relative to phone, turn-step vibration on supported devices, and fixed a missing argument in previous walking heading UI. Existing manual walking recovery remains; no automatic walking reroute or shelter/lighting optimization.
- Transit: GPS-observed station progress and remaining planned stops, based on two distinct accurate fixes near a unique scheduled stop; observation does not establish that the passenger is on the train. Underground GPS may be unavailable. Existing missed-stop, transfer-risk, fare and disruption controls retained. No new comprehensive facility, carriage, door-side, or integrated fare dataset supplied; no fabricated entries. 
- Offline viewer cache version advanced together; no full offline maps, offline road-routing engine, native app, or guaranteed background notifications. AMap integration remains dependent on authorization. No new mandatory credentials and no GitHub changes. 
- Tests: `node --test tests/*.test.js` (38 files); `python tests/v54-browser.py`, `python tests/v53-browser.py`, `python tests/v52-browser.py` (isolated mobile browser simulations). JS syntax checks for all JS files and inline index scripts. Mocked ORS profile request only; physical compass, vibrations, actual operator feeds, OSM online coverage, live APIs, Netlify and field navigation unverified.

# V65 — Consolidated smart journey tools

Base: exact V64 Netlify ZIP. Open Smart journey tools under the origin/destination fields. Parking memory supports manual coordinates or a fresh accurate GPS fix, floor/zone, bay/pillar, optional locally compressed photo and a selected expiry reminder. Parking data is local to the browser; reminders are foreground-only, and underground positioning is not available. Find my car calls the existing walking/wheelchair route flow. Park & Ride finds bundled mapped parking within 450 m straight-line distance of nearby rail stops (not a verified official park-and-ride directory), previews a driving route and a scheduled transit journey starting from the car park with a 10-minute parking allowance, then loads a drive leg and offers a separate, passenger-confirmed fresh transit search after parking. Parking fees, availability, indoor walking access and actual station choice are not guaranteed. Drive exclusions and selected toll avoidance apply to the calculated leg. No automatic mode switching.

Search tools: browser speech recognition (English, Malay, Mandarin when supported; may use a network speech service), explicit coordinate links, saved origin/destination pairs, opt-in local successful route history, and return journey search. Offline reference search adds bundled transit stops, parking, clinics, EV chargers and rest areas with coordinates and optional GPS straight-line distances; prepare the offline viewer while online. Existing saved walking/transit diagrams and 999 link retained. No street-address database, downloadable street tiles or offline rerouting engine. The service worker caches the additional reference data; cache version synchronized with preparation code. Low-data toggle pauses automatic weather requests only. Map dimming uses fixed device-local 19:00–07:00 hours, not solar calculations or a separate dark basemap. Destination forecast uses existing Open-Meteo service (destination/current hour only; not a flood warning); commercial use subject to provider terms. Existing driving smart zoom and GPS quality checks retained; off-route messages distinguish possible reverse direction and mapped distance; arrival note checks gap from selected destination. Other map layers, accessibility, fare tools and destination entrance checks retained. No new mandatory API keys. Full indoor directories, authoritative station parking charges, live disruption feeds, map-wide offline routing, native background navigation, contact address integration, sunrise/sunset themes and additional map layers are still pending. No live train countdown, fuel estimator, or emergency facility lookups. GitHub unchanged.

Verification: 47 Node test files, V65 mocked mobile UI flows, V64 simulated 999 links, inline and new JS syntax and ZIP integrity. No actual phone calls, physical GPS or travel, live provider calls, full map browser integration or Netlify deployment verified.

# V66 — Offline navigation and reliability upgrade

Base: exact V65 ZIP. All original paths retained. Driving and standalone walking/wheelchair results now include **Save route for offline GPS**. Stores up to six routes, up to 12,000 original vertices per route (rounded to six decimals), and up to 500 mapped instructions; refuses oversized or invalid geometry rather than silently replacing it with a straight line. The offline GPS viewer displays a north-up route diagram, GPS marker, remaining geometry distance, next saved maneuver and endpoint gap warning. Stale/inaccurate or ambiguous matches suppress progress and instructions; off-route users are asked to reconnect, not directed across unknown paths. This is saved-path tracking, not a downloadable street map or offline street rerouting. No indoor GPS claim. Wheelchair route designation retained; physical access not verified. Stored locally, no automatic export or synchronization.

Offline rail planner calculates new station-to-station route suggestions locally using the bundled 31 Aug 2026 station sequences, exact selected endpoint stations and explicit line exclusions. Shah Alam line excluded in this offline planner pending confirmed operation; KTM and regular buses not included. No timetable, fare, real track geometry or accessible transfer guarantee. Transfers are schematic and must be checked against signs. Main online routing otherwise retains prior behavior. PWA manifest and local app icons added; prepare the offline viewer online to register service worker and cache all offline pages. Root navigation falls back to cached offline GPS library on network failure. Existing offline place and transit references and 999-only shortcut retained. App installation depends on browser support; no native APK, background GPS or guaranteed lock-screen notifications. Night dimming now estimates solar elevation for selected destination or Kuala Lumpur reference without a new location request; it remains a display filter. Parking reminders distinguish five-minute warning and expiry while the page is running. No live train countdown, fuel-cost estimator or additional mandatory API. No GitHub changes.

Verification: 48 Node test files and V64, V65, V66 simulated mobile browser scripts passed; all JavaScript and inline index scripts checked. Historical cache-version assertions in V64/V65 tests updated to recognize current cache version; all other existing assertions retained. `tests/v66-offline-integration.py` is an optional real localhost service-worker test; environment blocked localhost navigation (ERR_BLOCKED_BY_ADMINISTRATOR), so actual offline reload remains unverified. Deploy to HTTPS, prepare offline, save a short route, switch on airplane mode (enable GPS if available), reopen offline viewer and test rail exclusions. Actual device GPS, navigation, phone dialer, installability, provider services and Netlify deployment unverified. Full street-map downloads and regional offline graph routing require licensed map data and a local routing engine. Native background navigation requires native app permissions and lifecycle. Detailed indoor directories, live operator disruptions/lift status, authoritative integrated fares and AMap advanced lane imagery still need reliable external data or authorization.

# V69 — User-selected map downloads and two-finger zoom

- Offline neighbourhood maps are opt-in only. Open the offline map page, select an area using the online MapLibre preview, drag with one finger and pinch with two fingers. The selection frame is approximately square, with supported width 500–2000 m. Confirm the area and press Download area separately. Online preview tiles are not saved as an offline map. Manual coordinates and accessible +/- controls remain optional alternatives. GPS centre selection requires permission. The preview needs network access to the existing MapLibre/OpenFreeMap services.
- Existing saved vector areas remain compatible. Downloaded SVG maps now support two-pointer pinch/pan and Ctrl+wheel zoom; single-pointer drag retained. Download progress shows received JSON bytes where streaming is available, with an indeterminate progress bar, cancellation and a 30-second network timeout. Updates retain the old area if validation/download/storage fails. Five areas, 24 MB total JSON, 8 MB maximum response remain; actual browser storage usage differs. No automatic downloads or bulk map tiles, no guaranteed Wi-Fi detection. Bundled station/place references are unchanged, not preloaded street map packages.
- Offline worker cache v69 includes new gesture and picker scripts; prepare the offline viewer online after upgrading. Existing emergency 999, accessibility, online driving and public transport, offline pedestrian preview, app icons and saved routes retained. No new API credentials. Full offline driving/wheelchair routing, native navigation and large-region download infrastructure remain outstanding.
- Validation: 51 Node test files; mocked V68 and V69 phone browser tests (selection state, explicit download, synthetic two-pointer pinch, refresh and cancellation). Actual MapLibre touch interaction on devices, live Overpass downloads, offline service-worker reload and Netlify deployment unverified.

# V70 — Local multimodal path previews and offline recovery

- Builds on V69. No preloaded offline street maps or automatic map downloads. Pinch/drag selection retained; maximum square side is now 4 km (500 m minimum). Existing 8 MB response, 4,000 feature, 100,000 point, five-area and 24 MB library caps remain. Dense areas may need smaller selections. Refresh existing areas manually to obtain additional routing metadata; old walking graphs still work.
- Local graph previews: normal walking, strict wheelchair, cycling, motorcycle and car. All use actual connected OSM node IDs inside one downloaded area. No invented endpoint connectors. Motor vehicles use a conservative subset of streets, respect mapped one-way and access restrictions and exclude all roads participating in returned turn restriction relations, restricted dimensions/weight/toll tags, conditional ways, motorways and service roads. This is not a full turn-aware engine; no legal-turn, suitability or road safety guarantee. Cycling uses mapped cycleways or explicitly designated bicycle access. Wheelchair preview requires wheelchair=yes, numeric mapped incline and width, known compatible surface and smoothness, and excludes mapped crossings/kerbs/barriers; user selects width, slope and smoothness. Sparse data may return no path. The preview settings are independent of online ORS accessibility preferences. No ordinary walking fallback for wheelchair mode. References: https://wiki.openstreetmap.org/wiki/Relations/Turn_Restrictions and https://wiki.openstreetmap.org/wiki/Wheelchair_routing.
- Optional automatic path recalculation for walking/wheelchair within the current downloaded region: Show GPS, then enable recovery checkbox. Three distinct recent accurate off-path fixes, accuracy <=15 m, distance >35 m, 30 second request cooldown. Preserve destination and profile restrictions; retain old path if no compatible alternative. Motorised and bicycle previews require manual recalculation. Saved path export to existing GPS library available for walking, wheelchair and car; no turn instructions generated. Existing library capacity checked before adding.
- Connection-loss handoff notice links to downloaded areas and saved routes, without automatically navigating away or downloading a map. Service worker cache version updated. No new paid API, native app or background GPS, no live train countdown/fuel estimator, 999-only emergency scope retained.
- Tested 52 Node test files, V69 and V70 simulated mobile browser tests, inline JS syntax. Historical version-specific cache/size tests updated for new release. Live Overpass queries, real GPS recovery, physical navigation and actual service-worker reload/deployment unverified. Full offline turn-aware driving, nationwide/multi-region routing, online motorcycle/cycling, KTM offline route sequences, native background GPS and lock-screen instructions remain pending.

## V83
See `V83_RELEASE_NOTES.md` for route recovery, motorway/toll policy retention, native timetable adapter, regression tests and deployment limits. Run `node --test tests/*.test.js`. The published timetable adapter is `/.netlify/functions/native-transit`; it does not provide live train location or pedestrian directions. The web regression workflow does not deploy the site.


## V85 release
See `V85_RELEASE_NOTES.md` for implemented changes, exact test scope and outstanding deployment/data requirements.

## V86 release
See `V86_RELEASE_NOTES.md` for UI fixes and test scope.

## V90 release
See `V90_RELEASE_NOTES.md` for fixes, deployment gate and verification limits.


## V91 — Pre-deployment resilience
See [V91 release notes](V91_RELEASE_NOTES.md) for local test commands, verified fixes and remaining limitations.

## RC11
See RELEASE_RC11.md for the seamless regional reference viewer and in-place update instructions.

## RC12 custom offline areas
Use Settings → Offline & saved maps → Download offline map. Choose an area up to 100 km per side, then check coverage and estimated data size. Existing published and saved map sections are combined into a local custom package; overlap is not double counted in the footprint calculation. No live Overpass queries are made in this mode. Missing coverage is explicitly shown; downloading available sections only requires consent. Existing local sections are reused without a network request after integrity verification, but stored separately to make deletion independent. Older neighborhood downloads remain available separately. See RELEASE_RC12.md for publisher generation and upgrade instructions.

## RC13 — user-selected offline grid
See [RELEASE_RC13.md](RELEASE_RC13.md) for the grid architecture, user-selected rectangle workflow, upgrade and developer-only publisher instructions. Nationwide data has not been generated or hosted in this release.

## RC14 — custom map names
See [RELEASE_RC14.md](RELEASE_RC14.md).

### RC15 developer preview with on-demand map preparation
Run `python3 scripts/preview-grid.py` instead of the basic HTTP server, with the existing source PBF in Downloads (or pass `--source` with its path). See RELEASE_RC15.md for limits and validation status. Never expose this preview server publicly.

### RC16 offline preparation recovery
Offline map selection no longer waits for service-worker preparation. Use Prepare offline viewer on the offline maps page to verify cache installation before disconnecting. See RELEASE_RC16.md.

## RC18 — One-action custom offline download
See [RELEASE_RC18.md](RELEASE_RC18.md).

## 1.0 RC19
See [RELEASE_RC19.md](RELEASE_RC19.md) for detailed offline maps, optional 3D and update instructions.

## 1.0 RC20
See [RELEASE_RC20.md](RELEASE_RC20.md) for offline rotation, compass, tilt and update instructions.

## 1.0 RC21
See [RELEASE_RC21.md](RELEASE_RC21.md) for automatic downloaded-map fallback, verification and update instructions.

## RC22

Regional offline driving route preview: see [RELEASE_RC22.md](RELEASE_RC22.md).

## RC23

Stationary regional offline route rehearsal with multilingual text and optional on-device speech: see [RELEASE_RC23.md](RELEASE_RC23.md).

## RC24 consolidated release
See [RELEASE_RC24.md](RELEASE_RC24.md) for regional GPS reference monitoring, stationary replacement previews, highway/toll preference, compressed map storage, integrity repair, update checks and hosting audit. The cumulative updater accepts RC18–RC23 and preserves generated map data. Canvas rendering and stationary route previews are not a validated live navigation system.

## RC25 optional local vector preview
See [RELEASE_RC25.md](RELEASE_RC25.md) for the one-time MapLibre installation, vector cache preparation, and coverage audit. The standard offline map does not require this optional renderer.

## RC26 consolidated testing package
Read [RELEASE_RC26.md](RELEASE_RC26.md). The included `Install-RC26.command` updates an existing RC18–RC25 application without replacing downloaded source map data. The saved-map upgrade and update actions now automatically prepare missing detailed grid coverage through the local preview service, then verify the replacement. `scripts/local-readiness.py` provides a non-destructive readiness check.

## RC27
See [RELEASE_RC27.md](RELEASE_RC27.md) for the cumulative local setup and offline cache resilience release.

## RC28
See [RELEASE_RC28.md](RELEASE_RC28.md) for local-first renderer, detailed upgrade recovery and real-data acceptance workflow.

## 1.0 RC29
See [RELEASE_RC29.md](RELEASE_RC29.md) for the full-screen offline interface and installation.

## 1.0 RC30
See [RELEASE_RC30.md](RELEASE_RC30.md) for homepage fallback, contextual button help and installation.

## 1.0 RC31
See [RELEASE_RC31.md](RELEASE_RC31.md) for progressive basic-first startup and installation.

## 1.0 RC32 development candidate
See [RELEASE_RC32.md](RELEASE_RC32.md) for the merged RC31 repairs, nearby search fixes and consolidated test command. This is a development candidate; install only when ready for combined acceptance testing.

## 1.0 RC33 development checkpoint
See [RELEASE_RC33.md](RELEASE_RC33.md) for offline route section selection, GPS matching, vector rendering optimisation and QA status. Amap is deferred; install only during the combined acceptance test.

## 1.0 RC34 development checkpoint
See [RELEASE_RC34.md](RELEASE_RC34.md) for conservative lane guidance, documented station exit search and walking GPS reliability. Amap remains deferred.

## 1.0 RC35 development checkpoint
See [RELEASE_RC35.md](RELEASE_RC35.md) for local-first offline repair and cancellable map verification. Amap remains deferred.

## 1.0 RC36 development checkpoint
See [RELEASE_RC36.md](RELEASE_RC36.md) for walking GPS ambiguity protection and documented station information filters. Amap remains deferred.

## 1.0 RC37 development checkpoint
See [RELEASE_RC37.md](RELEASE_RC37.md) for published indoor transfer guidance, saved journey transfer references, GPS ordering and offline map recovery/performance improvements. Amap remains deferred.

## 1.0 RC38 development checkpoint
See [RELEASE_RC38.md](RELEASE_RC38.md) for offline GPS session protection, saved journey time correction and offline vector selection reliability. Amap remains deferred.

## 1.0 RC39 development checkpoint
See [RELEASE_RC39.md](RELEASE_RC39.md) for homepage downloaded-map access, manual browsing recovery protection, deferred fallback during live guidance and saved-route selection fixes. Amap remains deferred.

## 1.0 RC40 development checkpoint
See [RELEASE_RC40.md](RELEASE_RC40.md) for integrated local vector browsing, selected-route overlay, fallback and cleanup.

## 1.0 RC41 development checkpoint
See [RELEASE_RC41.md](RELEASE_RC41.md) for shared offline search, route previews, GPS and renderer switching.

## 1.0 RC42 development checkpoint
See [RELEASE_RC42.md](RELEASE_RC42.md) for stationary replacement safeguards and mapped-bend rehearsal diagrams.

## 1.0 RC43 development checkpoint
See [RELEASE_RC43.md](RELEASE_RC43.md) for atomic GPS route replacement, opt-in map following and conservative mapped-distance progress.

## 1.0 RC44 development checkpoint
See [RELEASE_RC44.md](RELEASE_RC44.md) for capture-time GPS expiry, sustained deviation checks and shared route progress controls.

## 1.0 RC45 development checkpoint
See [RELEASE_RC45.md](RELEASE_RC45.md) for combined downloaded-map views and road-preparation reuse.

## 1.0 RC46 development checkpoint
See [RELEASE_RC46.md](RELEASE_RC46.md) for bounded diagonal corridors and improved offline route rehearsal.

## 1.0 RC47 development checkpoint
See [RELEASE_RC47.md](RELEASE_RC47.md) for bounded alternate corridor recovery.

## 1.0 RC48 development checkpoint
See [RELEASE_RC48.md](RELEASE_RC48.md) for offline maneuver review and exact saved cue alignment.

## 1.0 RC49 development checkpoint
See [RELEASE_RC49.md](RELEASE_RC49.md) for online GPS ordering, recovery and whole-journey timing improvements.

## 1.0 RC50 development checkpoint
See [RELEASE_RC50.md](RELEASE_RC50.md) for multilingual driving maneuver prompts and recovery announcements.
# 1.0 RC51 — Offline GPS recovery and continuous indoor transfer review

- Shared downloaded-map GPS recovery: after an established reliable position is lost, require two recent plausible readings at least one second apart before resuming route progress or map following. Weak readings, coverage loss, geolocation errors and expiry suspend comparison and cancel a pending stopped replacement; retain the selected route. Approximate positions with accuracy worse than 25 m are not displayed during uncertain tracking. Initial acquisition accepts the first reliable fix. No live turn-by-turn or moving rerouting is introduced.
- Published indoor pathway reviews retain the manually reviewed step across arrival, transfer and boarding for the same journey and documented connection. Station details automatically expand when entering a walking/transfer or boarding stage with a published indoor pathway, but timer updates respect manual collapse. Separate transfers and new sessions keep independent review state. Existing wheelchair pathway safeguards remain. No new physical pathway or platform data is added; confirm signs, accessibility and boarding in person.
- RC50 multilingual driving, online recovery, local map libraries, last-train assessment and stationary offline route replacement retained. Amap, GitHub and Netlify unchanged.
- Validation: full Node regression suite, browser simulation of GPS expiration and two-fix recovery, indoor transfer review retention and automatic expansion, stationary GPS replacement cancellation, shared vector map following with simulated engine and online GPS recovery passed. Staged public preflight passed. No actual road, railway, device GPS, WebGL or indoor positioning validation performed.
- Cumulative installer accepts RC18–RC51 and preserves data/ and browser origin. Close old tabs before installing; prepare offline cache v140 while connected. No installation required yet for continuing development.

## 1.0 RC52 development checkpoint
See [RELEASE_RC52.md](RELEASE_RC52.md) for bounded junction geometry, local-only saved-route speech and safer route preservation.

## 1.0 RC53 development checkpoint
See [RELEASE_RC53.md](RELEASE_RC53.md) for multilingual offline guidance, endpoint confirmation and recovery preview safeguards.

## 1.0 RC54 development checkpoint
See [RELEASE_RC54.md](RELEASE_RC54.md) for platform conflict warnings, first-stop guidance and endpoint speech priority.

## 1.0 RC55

See [RELEASE_RC55.md](RELEASE_RC55.md) for stationary offline recovery, destination gap guidance and mobile layout.

## 1.0 RC56

See [RELEASE_RC56.md](RELEASE_RC56.md) for local destination parking and entrance references and online handoff safeguards.

## RC57
See [RELEASE_RC57.md](RELEASE_RC57.md) for the downloaded parking-to-destination walking route preview and explicit handoff.

## RC58
See [RELEASE_RC58.md](RELEASE_RC58.md) for linked driving and walking legs, stationary arrival shortcut, and walking-specific guidance thresholds.

## RC59
Offline shell repair, current-controller verification and isolated real-origin acceptance runner. See RELEASE_RC59.md.


## RC60
See [RELEASE_RC60.md](RELEASE_RC60.md) for unified vector readiness and isolated acceptance instructions.

## RC61 — Parked vehicle memory

See [RELEASE_RC61.md](RELEASE_RC61.md) for the new device-local parking and return walking route feature.

## RC62 — Pre-departure parking journey comparison

See [RELEASE_RC62.md](RELEASE_RC62.md). Cumulative installer: `Install-RC62.command`.

## RC63
See [RELEASE_RC63.md](RELEASE_RC63.md) for the parking, intermediate stop, experimental recovery and handoff improvements.

## RC64 — compact parking planner and offline map redesign
See [RELEASE_RC64.md](RELEASE_RC64.md).

## RC65
See [RELEASE_RC65.md](RELEASE_RC65.md) for map-first UI and rendering changes.

## RC66
See [release notes](RELEASE_RC66.md) for offline cartography and installation details.


## RC67 — geographic detail foundation
See [RELEASE_RC67.md](RELEASE_RC67.md) for updated offline cartography, optional attributed contour import and coverage limitations.

## RC68 — terrain and architectural detail
See [RELEASE_RC68.md](RELEASE_RC68.md) for local DEM and landmark-part formats, limitations and installation.

## RC69
See [RELEASE_RC69.md](RELEASE_RC69.md) for combined terrain preview, material patterns and local GeoTIFF conversion.

## RC70
See [RELEASE_RC70.md](RELEASE_RC70.md) for the optional terrain map layer, roof geometry and detailed coverage audit.

## RC71
See [RC71 release notes](RELEASE_RC71.md) for terrain shading, vector search repair and multi-tile elevation preparation.

## RC72
See [RC72 release notes](RELEASE_RC72.md) for the bounded real-elevation preparation tool and terrain GPS reference.

## RC73
See [RELEASE_RC73.md](RELEASE_RC73.md) for elevation colouring, the expanded local test audit, and remaining real-source acceptance requirements.

## RC74
See [RELEASE_RC74.md](RELEASE_RC74.md) for optional finer terrain preparation and test limits.

## RC75
See [RELEASE_RC75.md](RELEASE_RC75.md) for mapped pyramidal roofs and viewport-aware terrain previews.


# Marauder’s Map 1.0 RC76 — Additional mapped roof forms

The standard Canvas offline 3D map and combined terrain reference preview now share a roof mesh builder for gabled, hipped, pyramidal and domed roofs. Only valid measured total building and roof heights are used. Gabled and hipped roofs require approximately rectangular convex footprints, use the longer axis unless a mapped `roof:orientation=across` is supplied, and fall back to flat roofs if an explicit `roof:direction` is supplied (arbitrary directional ridges are not implemented). Domes require near-circular convex footprints with 8–64 vertices and use a bounded six-band radial mesh. Material colours and procedural patterns continue to work. These are tag-derived approximate forms, not surveyed 3D models. Unknown heights, unsupported geometry and ambiguous direction tags retain flat fallback. Imported attributed architectural parts now accept the three additional roof shape tags, with the same height validation and geometric fallback. The optional MapLibre viewer still uses flat extrusions. Existing stored maps remain readable; new data tags require a republished and downloaded section if absent. Standard 2D remains the default. GPS and route coordinates are unchanged.

Validation: 316 Node tests, two architectural import fixtures, targeted desktop/mobile browser fixture with synthetic additional roof forms, public build (12 pages, 66 cached resources, 197 references). Actual Malaysian data, glTF assets, licensed photographic textures, MapLibre runtime, real offline reload, continuous live 3D guidance and automatic moving offline route replacement remain incomplete or unverified. No deployment changes, external dependency downloads, or real-world tests performed in RC76.

Installation is optional: extract the package and use Install-RC76.command. Existing data is preserved; optional source setup can be skipped with --no-source-setup --no-vector.

## RC77 — Compact offline tools and local textures
See [RELEASE_RC77.md](RELEASE_RC77.md).

## RC78
See [RELEASE_RC78.md](RELEASE_RC78.md) for persistent local textures and terrain course.

## RC107
See [RELEASE_RC107.md](RELEASE_RC107.md) for mobile search, downloaded-map autocomplete and fresh GPS changes.

## RC108
See [RELEASE_RC108.md](RELEASE_RC108.md) for reroute GPS validation, traffic-alternative commit and bounded offline search.

## RC110
See [RELEASE_RC110.md](RELEASE_RC110.md) for automatic connection recovery and interrupted driving destination recovery.

## RC125
See [RELEASE_RC125.md](RELEASE_RC125.md) and [AMAP_SETUP_RC125.md](AMAP_SETUP_RC125.md) for private AMap authorization testing.

## RC126
See [RELEASE_RC126.md](RELEASE_RC126.md) and [AMAP_SETUP_RC126.md](AMAP_SETUP_RC126.md) for the optional AMap 3D navigation and private loopback test.

## RC127
See [RELEASE_RC127.md](RELEASE_RC127.md) and [AMAP_SETUP_RC127.md](AMAP_SETUP_RC127.md) for automatic AMap driving display during an approved private preview session.
