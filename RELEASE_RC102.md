# Marauder’s Map 1.0 RC102

## Parking and accessibility
- Parked-car summary above the form with saved name, floor/bay, timer and return/delete actions; GPS reference and optional parking fields are expandable.
- Save from fresh GPS or manual coordinates; inaccurate/denied GPS opens optional details for manual input. Form resets after successful storage; saved record remains on-device.
- Stable saved-record controls during 30-second timer refresh, clear reminder status, confirmation before replacement/deletion, rollback when deletion cannot be persisted. Walking/wheelchair return remains available, indoor floor and bay guidance is manual.
- Wheelchair route restrictions now sit in an expandable two-column group (one column on narrow screens); localized English, Malay and Chinese heading; preference values retained on collapse and language switch.
- Existing route functions, local data and storage keys retained. No live parking occupancy, new indoor maps or 3D/terrain changes.

## Verification
- Node regression suite: 389 passed, 0 failed.
- Focused browser checks: legacy parking/travel tools, language switching and RC102 parking/accessibility simulation passed.
- Legacy full-page RC5 settings fixture fails at the initial visibility assertion on both RC101 and RC102; not counted as passed. Actual map and GPS field testing pending.
