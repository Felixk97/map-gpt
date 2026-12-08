# RC147 — Keep the offline map workspace offline

Opening the Android offline workspace with a destination no longer opens an online map picker. The app stays on its saved-area selector and uses verified downloaded coverage when possible. Online map selection is confined to explicit Download maps mode after Android validates internet access; losing that connection closes the online picker without deleting downloaded data.

The web release and bundled map data are unchanged. MapLibre remains pinned; run the existing installer before creating the Android build. No live Amap or Android device test is included.
