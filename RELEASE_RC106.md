# Marauder’s Map Malaysia — 1.0 RC106

## Address and place search
- Start the online lookup and bundled-data lookup concurrently. Publish available bundled matches while the online request is pending, rather than hiding them until the provider finishes.
- Bound bundled lookup to 1.5 seconds and the online request (including parsing) to 8 seconds. Abort the online request when the search is dismissed, replaced or timed out. Late responses cannot reopen a dismissed menu or overwrite the new query.
- Escape, Tab, outside click, changing search field, switching mode and clearing the input dismiss pending autocomplete. Arrow keys and Enter select results using accessible combobox/listbox semantics.
- Reject invalid coordinates and remove exact-name/near-identical-coordinate duplicate results. Retain local matches if online search fails. Do not reuse a stored selection for changed address text.
- Update installer, visible release and offline shell cache generation to v195. Historical data and previous releases retained. No changes to providers, deployment, 3D or terrain.

## Verification
See accompanying test scripts. The autocomplete browser test uses controlled responses; live search provider performance, full device rendering and actual station/road guidance remain unverified.

## Installation
Extract separately. Run `bash Install-RC106.command --no-source-setup --no-vector --start` when ready to test. Use the same target and browser origin as previous releases to preserve local downloads.
