# Marauder’s Map RC136 — Android companion trial

## Scope
RC136 is a combined development distribution: RC135 web source is retained byte-for-byte, and `android/` contains a new native Android companion project. The browser UI intentionally still reports RC135. This is source, not an APK. No web deployment, live API request, native SDK compilation or device test was performed. Existing browser map downloads are not imported into the APK; use the existing browser/PWA for them.

The Android launcher opens Amap's built-in driving route planner, optionally using entered coordinates. It requests junction images, traffic and internal voice output. Individual lanes, advanced 3D presentation, cameras, traffic and Malaysian route data depend on the actual SDK, account permissions and data coverage. No custom lane or junction callbacks or native offline routing are implemented in this trial. No automatic web-to-native handoff yet. Coordinate alignment needs validation. The SDK route page requires the user to confirm routing and start guidance. The app does not request background location itself. Audit the merged manifest and runtime SDK network behavior before distribution.

## Build prerequisites (later, on MacBook)
- JDK 17 (already installed per your test).
- Gradle 8.9 (official binary distribution: https://gradle.org/releases/ ; use its published checksum), Android SDK platform 35, build-tools 35.0.0. Android Studio SDK Manager is the easiest way to install the SDK; command-line SDK tools are another option. See https://developer.android.com/tools/sdkmanager .
- Original keystore at `~/MaraudersMap-Signing/marauders-release.jks`, alias `maraudersmap`, same SHA1 registered in Amap. Keep a secure backup. Do not create a replacement.
- Amap Android key for `com.maraudersmap.navigation` (rotate the exposed trial key first). Never use the routing key or JavaScript security code here.
- Network access for Gradle and SDK dependency downloads. The Maven dependency is pinned to a published `com.amap.api:navi-3dmap:10.0.800_3dmap10.0.800` candidate. Its overseas compatibility and Android 15 behavior have not been checked. If Amap supplies a different approved artifact version, use `--sdk-version VERSION` (this changes the version only, not the artifact name). Do not distribute until the actual global SDK is confirmed.

## Private release build
Extract the package to a new folder. Keep Android builds outside the web installation directory. From the extracted folder run:

```bash
cd android
python3 build-release.py
```

If Gradle is not on PATH, supply its executable with `--gradle /absolute/path/to/gradle-8.9/bin/gradle`. If SDK is not at the usual Mac location, supply `--sdk /absolute/path/to/sdk`. The script validates the original certificate before building and verifies the resulting APK signature. It prompts privately for the SDK key, keystore password, and key password. It does not write a secrets file. The key is necessarily embedded in the generated APK and may be visible in local build intermediates, so keep the build folder private and never upload the trial APK or build intermediates. Web service secrets are not used. No Gradle wrapper is bundled; install trusted Gradle 8.9 first. No Android Studio installation is necessary today if you are not yet building.

Successful output: `android/app/build/outputs/apk/release/app-release.apk`.

If a build fails, do not paste private build logs. For compiler/dependency diagnostics without the real key, run `gradle --no-daemon :app:assembleDebug` (debug key is deliberately not registered and cannot be used to validate live navigation). If using a different Gradle executable, substitute its path.

## Trial device acceptance (pending)
1. Verify the package ID and signed fingerprint; install only your verified local APK. Open while stationary. Confirm the Android key is accepted.
2. Deny consent or precise GPS permission: native routing must not open. Disconnect internet: show offline warning. Open the existing browser map and check its downloaded areas.
3. With permission and internet, open the native planner. Select a public destination in Kuala Lumpur, or fill the sample and verify its coordinates. Confirm route alternatives and location alignment before starting. Check 3D map, audio, traffic and route display.
4. Use SDK simulation if available; verify individual lane arrows and junction images only where Amap actually supplies them. Never interpret missing data as verified road conditions. Do not test the phone manually while driving; have a passenger observe or test in a simulator.
5. Return from guidance and verify no residual GPS activity. Test permission revocation, connection failure, process restart and screen sizing. A return to the web map is manual; no seamless journey transfer.
6. Before release, review the official SDK license, overseas permissions, SDK privacy disclosures and actual merged Android permissions, production quotas, and supported ABIs/Android versions. The app's trial consent is not a production privacy-compliance certification.

## References
- https://mapsplatform.opnavi.com/api/navigation-sdk-for-android/gettingstarted
- https://mapsplatform.opnavi.com/api/navigation-sdk-for-android/guide/create-project/cocoapods
- https://mapsplatform.opnavi.com/api/navigation-sdk-for-android/guide/create-project/country-code
- https://mapsplatform.opnavi.com/api/navigation-sdk-for-android/guide/create-project/configuration-considerations
- https://mapsplatform.opnavi.com/api/navigation-sdk-for-android/guide/navi-component/basic-functions
- https://a.amap.com/lbs/static/unzip/Android_Navi_Doc/com/amap/api/navi/AmapNaviParams.html
- https://central.sonatype.com/artifact/com.amap.api/navi-3dmap

## Web version
Continue using your separate RC135 web installation and original RC135 installer. Do not run an installer from this combined source after generating APKs: the legacy installer is not designed to copy Android build files. Netlify publication is allowlisted and excludes the Android directory. No actual deployment performed.
