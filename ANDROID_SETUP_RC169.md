# RC169 — SDK readiness and verified debug downloads

Development starts from the GitHub-verified RC168 commit b417620. Android version RC169; web shell remains RC135.

- Reject the dummy Android key before any native routing or SDK consent/location request. Keep local maps available. Release signing rejects the dummy key as well.
- Check the installed SDK's public static Malaysia selector signature before requesting permission; invoke only after privacy consent. Unsupported or failing selectors must not launch native routing. This is not proof of Malaysian coverage.
- Pure Java compatibility fixtures cover missing methods, invalid signatures, refusal and exceptions. Existing compile and APK integrity checks retained.
- After a successful full build and APK verification, GitHub Actions publishes a debug-only APK, SHA-256 checksum and usage warning as a 14-day artifact. No production key or keystore is used. Debug signing is not stable across runners; installation may require uninstalling an older debug APK, which can remove its local data. Never uninstall a production app merely to install a test build.
- Production signing, physical WebView persistence, offline 3D rendering and real Malaysian navigation remain unverified.

Run python3 android/self-test.py; CI performs actual compile and APK verification. Only merge after a successful build.
