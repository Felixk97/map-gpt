# RC144 — A saved-map fallback after online planning fails

RC144 keeps the app-local routing entry visible after an online planner setup failure or an unsuccessful route calculation observed before navigation started. It reuses an explicitly supplied destination only when it falls in supported local bounds. Otherwise it opens the saved area selector. The button never starts GPS, transfers a live SDK trip, or assumes a destination picked inside Amap. If a native route later succeeds, the failed-attempt state clears.

The Android launcher reads its version from the installed package. The public web release remains RC135.

See RC143 and RC142 for build prerequisites. Android compilation, physical navigation and Amap Malaysian availability still require verification. Do not rely on unverified guidance while driving.
