# RC136 test report
- RC135 Node regression suite: 500/500 passed (fresh execution).
- New standalone Java route validation: 10/10 passed (javac 21, platform-independent code only).
- New Python signing parser and source configuration checks: 5/5 passed.
- Web staging and deployment preflight: passed (12 pages, 71 cache files, 221 references).
- Actual Android Gradle compilation: not run; Android SDK and Gradle unavailable in development environment.
- Actual Amap SDK initialization, key authorization, lane/junction display, voice, 3D rendering, GPS and Android permissions: not run.
- Real APK signing: not run; original signing certificate stays on MacBook.
- No live API calls or deployment.
