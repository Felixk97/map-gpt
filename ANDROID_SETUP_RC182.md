# RC182 — Rider navigation session resilience

Baseline: marauders-map-rc181-Dec12-day-14-source(1).zip. Public website version remains RC135; Android identity updated to RC182.

- Bound cycling and motorcycle replans to 15 seconds; abort stalled requests, preserve the current route and allow a manual retry. Ignore responses from cancelled or replaced requests even when the provider ignores abort.
- Reset rerouting cooldown when a guidance session stops or restarts. Reject online results if connectivity is lost before acceptance.
- Prevent overlapping or queued mobility speech, acknowledge only successfully submitted utterances, cancel owned speech on GPS degradation, route replacement, stop, voice disable or Android background suspension.
- Expire GPS evidence according to fix timestamp rather than callback arrival; cancel pending request timers on stop, loss of signal and Android background or connection changes.
- Add focused Chromium session tests and include the new and previous stale-origin checks in the packaged CI workflow. No remote workflow changes or builds were made.

Verification: 594/594 Node tests, 18/18 local Android self-test stages, public preflight (12 pages, 71 cache files, 222 references), new session regression in source and staged Android, previous staged stale-origin regression. All passed. Full renderer bundle unavailable locally; APK compilation, emulator, real phone, live route services and battery effects remain unverified. No GitHub or production upload.
