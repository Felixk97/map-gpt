# 1.0 RC44 — Fresh GPS progress and sustained deviation checks

- The shared GPS progress card is outside the route-planning details on both homepage and offline-area viewer; follow and progress remain accessible while planning is collapsed.
- GPS markers, route comparison and stopped replacement eligibility expire ten seconds after capture, not ten/fifteen seconds after delayed delivery. Poor initial GPS readings no longer centre the map. A reliable fresh reading restores progress.
- Route deviation requires at least three readings spanning two seconds. Mapped-end proximity requires at least two readings spanning one second. Burst samples alone cannot establish either condition. Older readings cannot reset fresher evidence. Degenerate routes below one metre cannot report progress; progress does not round up to 100% prematurely.
- Cache generation v133. All RC43 files retained. Cumulative installer supports RC18–RC44 and preserves existing data, local source files, and installed map engine.

Validation: all 215 Node regression tests, three targeted browser fixtures (GPS cancellation and follow, shared vector controls with simulated engine, new timestamp expiry and collapsed planner), staged public preflight, fresh installation and repeat installation with data-preservation markers passed. No physical GPS, actual WebGL, live navigation or field testing performed. Amap, GitHub and Netlify unchanged. Route progress remains reference-only; automatic recalculation while moving is not enabled.
