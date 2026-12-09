# RC171 Night 4 — keep the active route through a disconnect
Cumulative private RC171 source. No new compiled APK.

On the staged Android home, changing driving time or requesting a new drive, walk, cycle or rail plan cannot clear the current route and stop GPS when internet is unavailable. Manual transit replan likewise waits for reconnection instead of calling the hidden offline engine. Existing cached map, route and auto-reconnection behavior remain; manual offline controls stay hidden.

Verified using staged real Chromium, synthetic map data and GPS. The test exercised menu clicks and direct handlers, existing driving/transit sessions and reconnect. No live provider or physical Android test. Requests already started before the connection dropped are not addressed by this change.
