# RC118 — Additional device checks

Install only when ready for consolidated testing: `bash Install-RC118.command --no-source-setup --no-vector --start`. Preserve browser origin/port; omit `--no-vector` if the local engine has never been installed and you are online.

1. Confirm RC118 on the main and offline map headers. Open a detailed downloaded area, expand Map layers, and note the Economy/Balanced/Standard renderer status. Check street labels, map zoom, buildings and terrain individually and together.
2. On Android, compare map responsiveness and heat with RC117 in the same area. Browser-reported resources are heuristic; no battery or frame-rate benefit is guaranteed.
3. In the expanded elevation controls, choose Storage details. Confirm the valid elevation size is separate from the browser-wide site usage and estimated quota. If the estimate is unavailable, verify the fallback wording.
4. With a disposable downloaded area, turn 3D terrain off and delete elevation explicitly; verify the street/building map remains. Identical tile coverages can share the elevation cache. Download elevation again while online if required. Do not delete personal data solely for testing.
5. If enhanced rendering fails, confirm the integrated viewer returns to standard Canvas, camera and controls are restored, and enhanced rendering may be retried manually. Standalone viewer should offer retry and its standard viewer link. Do not deliberately induce graphics loss during navigation.
6. Repeat earlier RC114–RC117 checks, including offline search, network switching, true terrain and building rendering, and safe GPS testing. Record actual device/browser, screenshots and PASS/FAIL. No field tests while operating a moving vehicle.
