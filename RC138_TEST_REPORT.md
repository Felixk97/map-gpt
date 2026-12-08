# RC138 self-test report
Baseline: RC137 combined source ZIP.

| Test | Result |
|---|---|
| Web Node regression suite | 504/504 passed |
| Java route input checks | 10/10 passed |
| Java destination handoff and diagnostic checks | 25/25 passed |
| Java offline-selection / consent policy checks | 26/26 passed |
| Python signing/configuration and source-wiring checks | 7/7 passed |
| Public staging and preflight | passed (12 pages, 71 cached resources, 222 references) |

Java checks compile only independent logic classes, not Android activities. Python checks inspect configuration/source; they do not exercise Android UI or SDK behavior. No native SDK compile, APK signing, device/browser interaction, provider API request, map package download, or native offline rendering was performed. Web sources and bundled data are unchanged. The native SDK implementation is a trial, not a verified integrated offline renderer. See ANDROID_SETUP_RC138.md for limitations and next tests.
