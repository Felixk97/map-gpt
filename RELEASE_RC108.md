# Marauder’s Map Malaysia — 1.0 RC108

- Driving reroutes track fresh GPS observations while a replacement is being calculated. Before committing, the latest valid raw fix must be within 35 m of a plausible initial portion of the proposed path, and no more than 10 seconds old. Invalid, lost or weak GPS, changed session, offline status and blocked journey state prevent a replacement. The previous route is retained if validation fails. This geometric check is not proof of road access or direction.
- Optional traffic alternative acceptance now revalidates stationary GPS and preserves the driving preference. Fixed undefined preference/ranking variables in the traffic commit handler. No provider configuration changes.
- Downloaded-map autocomplete skips stalled storage reads (300 ms per section, within the existing 1.2-second scan budget) and responds to cancellation without waiting for the read to finish. Underlying browser storage reads may still complete later; their results are ignored.
- Existing map data format and cache resource list unchanged; shell cache generation v197. GitHub, Netlify, Amap, 3D buildings and terrain remain unchanged.

Verification: 410/410 Node regression tests, including seven RC108 tests; five focused Chromium simulations for offline autocomplete, main autocomplete, GPS/mobile layout, regional route recovery, and driving layout. Traffic commit and reroute guards are tested with controlled data, not live providers or a real GPS journey.

Install when ready: `bash Install-RC108.command --no-source-setup --no-vector --start`.
