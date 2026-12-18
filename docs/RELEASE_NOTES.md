# ProjectInfinity-X 4.2 / Android 17 — December 18 boot fix

The Vanilla and MindTheGapps ARM64 A/B images both completed boot on a physical `dew` with MediaTek MT6769, the Android 15 HyperOS `OS3.0.301.0.WBNEUXM` vendor, and a 6.6.118 Android 15 kernel. Both reported `sys.boot_completed=1` and SELinux enforcing over ADB. The running GApps image registered Play Store, Google Play services, Google Services Framework, and Setup Wizard. [Hardware results and recordings](https://github.com/0xra0/ProjectInfinity-X-GSI/blob/v4.2-android17-20261218/docs/DEVICE_TESTING.md)

The rebuild includes Doze-off's MicroTrust boot-order patch. It sets the stock device identity during `early-fs`, before vendor init starts `teei_daemon`, and removes the late daemon restart. Both variants report Android 17 / API 37, build ID `CP2A.260605.016`, and the December 1, 2026 security patch property. [Boot-order patch](https://github.com/0xra0/ProjectInfinity-X-GSI/blob/v4.2-android17-20261218/gsi/patches-17/release-builds/platform_device_phh_treble/0003-securize-set-the-device-props-on-early-fs.patch)

## Images

| Variant | XZ download | Extracted raw `.img` |
| --- | ---: | ---: |
| Vanilla | 1,349,195,140 bytes | 3,124,002,816 bytes |
| MindTheGapps | 1,659,307,424 bytes | 3,845,738,496 bytes |

Download one `.img.xz` and verify it with `SHA256SUMS`. Extract it with `unxz -k IMAGE.img.xz` and verify the raw image with `SHA256SUMS-images`. Both files contain the original verified ext4 system image after decompression. Follow the device-specific fastbootd procedure and flash the extracted `.img` to `system`. [Installation guide](https://github.com/0xra0/ProjectInfinity-X-GSI/blob/v4.2-android17-20261218/docs/INSTALLATION.md)

## Proof on `dew`

<p>
  <img src="https://raw.githubusercontent.com/0xra0/ProjectInfinity-X-GSI/v4.2-android17-20261218/docs/proof/about-infinity.png" width="200" alt="Project Infinity X 4.2 About screen">
  <img src="https://raw.githubusercontent.com/0xra0/ProjectInfinity-X-GSI/v4.2-android17-20261218/docs/proof/infinity-suite.png" width="200" alt="Infinity Suite on the booted device">
  <img src="https://raw.githubusercontent.com/0xra0/ProjectInfinity-X-GSI/v4.2-android17-20261218/docs/proof/android-17.png" width="200" alt="Android 17 Easter egg">
</p>

- [Vanilla Settings and Infinity customizations](https://github.com/0xra0/ProjectInfinity-X-GSI/releases/download/v4.2-android17-20261218/vanilla-settings-and-customizations.mp4)
- [Vanilla browser and app installation](https://github.com/0xra0/ProjectInfinity-X-GSI/releases/download/v4.2-android17-20261218/vanilla-browser-and-app-install.mp4)
- [GApps About device, Play Store, and System UI](https://github.com/0xra0/ProjectInfinity-X-GSI/releases/download/v4.2-android17-20261218/gapps-play-store-and-system-ui.mp4)

The recordings show the system and Play Store UI running. Google account sign-in, Play Integrity, and other hardware combinations remain unverified. GApps logs contained recurring graphics mapper errors, Google configuration retries, and vendor charging diagnostics. [ADB evidence and diagnostic notes](https://github.com/0xra0/ProjectInfinity-X-GSI/blob/v4.2-android17-20261218/docs/DEVICE_TESTING.md)

This unofficial release supersedes the November 13 experimental images.
