# RC127 — automatic AMap 3D driving display

Adds `--amap-3d` to the explicitly approved local `--amap-test` preview. Enter three test credentials privately in Terminal once per server run. Same-origin loopback browser pages obtain session display configuration without a separate Settings activation. The existing eligible-route and fresh-GPS checks still gate actual SDK loading. Standard map is retained for unsupported routes and disconnected or failed rendering. Manual standard-view selection remains available. No production proxy or full Explore/transit basemap migration is included.

See AMAP_SETUP_RC127.md. No credentials included, no live AMap requests made. Local endpoint checks and mocked browser simulation passed; live local browser connection and Malaysian rendering require device testing.
