# APK audit — 1.3.8

## Sample
User-supplied modified APK, 25,875,771 bytes, 965 ZIP entries. Provenance and modifications are unverified. No original binaries or assets are committed.

## Manifest
- Package: com.mediocre.grannysmith
- Version code: 10308
- minSdk: 9; targetSdk: 26; compileSdk: 29
- OpenGL ES 2.0
- Main game activity: com.mediocre.grannysmith.Main
- Launcher activity: com.d.a (investigate provenance and behavior)
- Google Play Games metadata present

## Native libraries
| ABI | ELF machine | PT_LOAD alignment |
|---|---|---|
| arm64-v8a | AArch64 (183) | 64 KiB, 64 KiB |
| armeabi-v7a | ARM (40) | 4 KiB, 4 KiB |

Both libraries are compressed in ZIP. ARM64 segment alignment is promising for 16 KiB devices but does not establish runtime compatibility. Dependencies: log, android, EGL, GLESv2, stdc++, OpenSLES, m, c, dl.

## Next steps
1. Compare against an unmodified legally obtained APK.
2. Inspect launcher and JNI lifecycle, native imports and page-size assumptions.
3. Capture adb logcat on affected Android devices before making changes.
4. Apply minimal manifest and lifecycle fixes based on evidence; validate packaging and signing locally.
5. Test rendering, input, audio and gameplay on Android 14–16 and 16 KiB ARM64 devices.

No runtime tests or compatibility fixes have been verified yet.
