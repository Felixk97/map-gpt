# Marauder’s Map 1.0 RC16

Fixes the RC15 offline preparation timeout blocking access to map selection. Download offline map and Regional map packages open their respective pages directly; offline viewer preparation is independent and available on the offline maps page. Preparation verifies all 52 cache entries and waits for activation, with a 90-second bounded timeout, stage-specific feedback and redundant worker error reporting. Existing offline data databases, published data and the preview-grid service are unchanged. Old service workers may still serve old pages until updated; if needed unregister only the worker in Chrome DevTools, not site data.

Tests: 116/116 Node regression tests passed, including updated workflow assertions; 2 Python preview-server tests passed; public preflight 11 entries, 147 references, 52 cache resources. Real browser installation attempt blocked by Chromium environment policy (ERR_BLOCKED_BY_ADMINISTRATOR); actual service-worker activation and offline reload not verified. No live map extraction or deployment performed.

Use update_rc15_to_rc16.sh in the existing RC15 folder. Stop preview server, run updater, restart `python3 scripts/preview-grid.py` on the same origin 127.0.0.1:8001. Reload home. Select Download offline map directly; prepare viewer before going offline. Do not clear browser site data.
