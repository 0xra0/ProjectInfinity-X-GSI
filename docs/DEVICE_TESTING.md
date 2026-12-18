# December 18 boot validation on `dew`

Vanilla and MindTheGapps both completed boot to Android 17 on the same physical device. ADB reported `sys.boot_completed=1`, SELinux enforcing, and running MicroTrust, vold, zygote, and SurfaceFlinger for both variants. The running GApps build also registered Play Store, Google Play services, Google Services Framework, and Google Setup Wizard. [Vanilla ADB evidence](proof/vanilla-adb.txt) · [GApps ADB evidence](proof/gapps-adb.txt)

| Test detail | Observed value |
| --- | --- |
| Device codename | `dew` |
| SoC | MediaTek MT6769 |
| Stock vendor | HyperOS `OS3.0.301.0.WBNEUXM`, Android 15 |
| Kernel | `6.6.118-android15-8` |
| Active slot | `_a` |
| GSI | Unofficial ProjectInfinity-X 4.2, Android 17 / API 37, ARM64 A/B |
| GSI security patch property | `2026-12-01` |

The failing local GApps image mounted its system partition, loaded SELinux, and reached second-stage init. Recovery logs then showed the late restart of `teei_daemon`. The correction moves stock device identity setup to `early-fs`, before the vendor starts MicroTrust on `fs`. Both variants share the correction. [Boot-order patch](../gsi/patches-17/release-builds/platform_device_phh_treble/0003-securize-set-the-device-props-on-early-fs.patch)

## Recordings

- [Vanilla Settings and Infinity customizations](https://github.com/0xra0/ProjectInfinity-X-GSI/releases/download/v4.2-android17-20261218/vanilla-settings-and-customizations.mp4) · 3:16, with the local network addresses removed
- [Vanilla browser and app installation](https://github.com/0xra0/ProjectInfinity-X-GSI/releases/download/v4.2-android17-20261218/vanilla-browser-and-app-install.mp4) · 1:48
- [GApps About device, Play Store, and System UI](https://github.com/0xra0/ProjectInfinity-X-GSI/releases/download/v4.2-android17-20261218/gapps-play-store-and-system-ui.mp4) · 0:42

## Vanilla screenshots

<p>
  <img src="proof/about-infinity.png" width="220" alt="Project Infinity X 4.2 About screen">
  <img src="proof/android-17.png" width="220" alt="Android 17 Easter egg">
  <img src="proof/infinity-suite.png" width="220" alt="Infinity Suite customization screen">
</p>

Additional screenshots are available for [Settings](proof/settings.png), [home screen](proof/home-screen.png), [lock screen](proof/lock-screen.png), and [app drawer](proof/app-drawer.png).

## Remaining observations

The GApps logs showed bursts of SurfaceFlinger mapper metadata error 7, vendor charger register dumps, and Google Play services configuration retries. The captured logs showed no crashes or ANRs. The Play Store recording shows the app reaching its sign-in screen. Calls, mobile data on LTE/4G, Wi-Fi, Bluetooth, cameras, fingerprint, FaceControl, display refresh rate, charging, and suspend worked in testing. 5G was not tested because the test location has no 5G support. Google account sign-in, Play Integrity, and other devices remain unverified.
