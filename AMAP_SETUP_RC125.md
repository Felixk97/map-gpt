# AMap Malaysia — RC125 setup and acceptance

## 1. Which credentials
- Web Service API key, with overseas Routes API permission (required for driving route integration). Ask AMap to confirm Malaysia, trial credits, QPS, quota and billing terms; overseas authorization is separate from key creation.
- JavaScript API key and its security configuration, with overseas dynamic map authorization (only for the independent map preview). Do not use this as the server routing credential.
- Native Navigation SDK access (Android/iOS) is separate. Ask about detailed lane geometry and junction imagery; RC125 does not implement this native SDK.

Official docs: https://mapsplatform.opnavi.com/api/web-service/guide/routes and https://mapsplatform.opnavi.com/api/ .

## 2. Private MacBook test
After installing RC125, open Terminal:

    cd ~/MaraudersMap-RC18
    python3 scripts/check-amap.py

Confirm the single request and paste your Web Service key at the hidden prompt. The key is passed only in the child process environment and the HTTPS request to AMap; it is not written to disk or printed by this script. Use a trusted device. The sample uses public Kuala Lumpur coordinates, not your GPS location. One request may consume credit. Optional second test: `python3 scripts/check-amap.py --avoid-tolls`.

Share only the summary output, not the key. No route does not prove Malaysia is unsupported: permissions, quota, restrictions or connectivity could be responsible. Success proves only this sample, not all Malaysian roads.

## 3. Netlify (later, after permission and quota are confirmed)
Do not put credentials in GitHub, static assets or client-side configuration. In Netlify Functions environment variables, set `AMAP_API_KEY` and `AMAP_ROUTING_ENABLED=true`. Retain the existing deployment protection and shared budget configuration; inspect `netlify/lib/request-budget.js` for supported protection variables. The existing server adapter selects AMap for ordinary driving if enabled; Mapbox/TomTom remain configured fallbacks subject to request limits. Do not remove quotas or enable public paid calls until protection is configured. No deployment has been made. Static MacBook preview does not run Netlify Functions.

In Settings, API management → Check configuration only verifies configuration, not coverage. The independent AMap preview uses separate JS credentials and is not the driving navigation backend. RC125 does not add junction images, individual lane counts, confirmed live traffic coverage, Malaysian toll prices, or AMap walking/transit routing. Existing map and offline functionality are unchanged.
