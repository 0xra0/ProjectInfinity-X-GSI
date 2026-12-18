# Build ProjectInfinity-X 4.2 / Android 17 GSI

The December 18 source kit restores the Git revisions used for the boot-tested Vanilla and MindTheGapps images. The kit contains Git bundles for the 44 changed Android projects, `projects.json`, and the bundle installer. The pinned baseline manifest and this build guide are in the repository. The bundles carry the applied changes and manual ports, including product registration, the MicroTrust boot fix, and the exact TrebleApp prebuilt used by the build. Android source projects and vendor prebuilts are downloaded from their upstream repositories during sync. [Download the build kit](https://github.com/0xra0/ProjectInfinity-X-GSI/releases/download/v4.2-android17-20261218/ProjectInfinity-X-4.2-Android17-20261218-build-kit.tar.xz) · [Build-kit checksum](https://github.com/0xra0/ProjectInfinity-X-GSI/releases/download/v4.2-android17-20261218/BUILD-KIT-SHA256SUMS)

## 1. Prepare the host

Use a 64-bit Linux host, Git, Git LFS, Repo, Python 3.9 or newer, GNU core utilities, and the AOSP build dependencies. Install `xz`, `tar`, and `e2fsprogs` for packaging and image checks. Plan for hundreds of gigabytes of free storage for the source and build outputs. The December builds used eight build jobs on a host with 46 GiB RAM and swap. Soong can consume substantial memory during graph generation even at this job count. [AOSP host requirements](https://source.android.com/docs/setup/start/requirements) · [Repo setup](https://source.android.com/docs/setup/download)

## 2. Verify the kit and sync the pinned source

Download the kit and `BUILD-KIT-SHA256SUMS` into the current directory. Choose a new directory for this Android checkout.

```sh
sha256sum -c BUILD-KIT-SHA256SUMS
tar -xJf ProjectInfinity-X-4.2-Android17-20261218-build-kit.tar.xz
kit="$PWD/ProjectInfinity-X-4.2-Android17-20261218-build-kit"

git lfs install
mkdir infinity-android17
cd infinity-android17
repo init --git-lfs \
  -u https://github.com/0xra0/ProjectInfinity-X-GSI.git \
  -b main -m manifests/december18-base.xml \
  -g 'default,-mips,-darwin,-notdefault'
repo sync -c --no-clone-bundle --no-tags --optimized-fetch -j4
```

This manifest pins the original upstream starting revisions, including MindTheGapps `cinnamonbun`. The three pinned Infinity Pixel vendor repositories also come directly from upstream GitLab. This checkout uses direct MindTheGapps inheritance for the GApps product, with Infinity's Pixel GMS inheritance disabled for both products. A clean sync depends on upstream Git and Git LFS availability. [Pinned baseline](../manifests/december18-base.xml)

The pinned baseline manifest used by this guide is `manifests/december18-base.xml` in the repository. The manifests under `metadata/` record the finished source revisions used to build the published images, including the local commits carried in the bundles.

## 3. Restore the release commits

Run this from the Android checkout, with `kit` still set from the previous step.

```sh
python3 "$kit/apply-release-bundles.py" . --check
python3 "$kit/apply-release-bundles.py" .
repo manifest -r -o december18-working-source.xml
```

The installer checks the expected Git base revisions, working-tree cleanliness, and bundle hashes before fetching the local commits. It then checks out the release commits. Those commits already include the product makefiles, the TrebleApp APK under `vendor/hardware_overlay/TrebleApp/`, and the MicroTrust fix. A later `repo sync` can reset projects to the pinned baseline. Reapply the kit before building if that happens.

The bundle contents and representative clean-project imports were verified. The published binaries were built in the original checkout and tested on `dew`. A complete fresh sync and build from this kit remain untested, and local timestamps and host metadata can change the binary hashes.

## 4. Build Vanilla and GApps

Run in Bash from the Android checkout. Start with Vanilla. Save its image before building GApps because both products use the same output path.

```sh
unset WITH_GAPPS
export SOONG_NINJA=ninja
export GOTMPDIR="$PWD/out/host-go-tmp"
mkdir -p "$GOTMPDIR"

source build/envsetup.sh
lunch infinity_tdgsi_arm64 cp2a userdebug &&
  test "$TARGET_PRODUCT" = infinity_tdgsi_arm64 &&
  m systemimage -j8 &&
  cp out/target/product/tdgsi_arm64_ab/system.img system-vanilla.img
```

For MindTheGapps, run in the same sourced shell.

```sh
lunch infinity_tdgsi_arm64_gapps cp2a userdebug &&
  test "$TARGET_PRODUCT" = infinity_tdgsi_arm64_gapps &&
  m systemimage -j8 &&
  cp out/target/product/tdgsi_arm64_ab/system.img system-gapps.img
```

Adjust `-j8` for the host. Keep `WITH_GAPPS` unset because the GApps product already inherits MindTheGapps directly. Use the product name and image contents to identify the variant. The console filename banner can say `VANILLA` for the MindTheGapps product.

## 5. Check and package the images

For the two built variants, check the ext4 filesystem and the embedded AVB hashtree. In the AVB example, the host tool resolves the descriptor's partition name against a file called `system.img`.

```sh
for variant in vanilla gapps; do
  e2fsck -fn "system-$variant.img" || break
  mkdir -p "out/verify-$variant"
  ln -sfn "$PWD/system-$variant.img" "out/verify-$variant/system.img"
  out/host/linux-x86/bin/avbtool verify_image \
    --image "out/verify-$variant/system.img" || break
done

sha256sum system-vanilla.img system-gapps.img > SHA256SUMS-images
xz -1 -T3 -k system-vanilla.img system-gapps.img
xz -t system-vanilla.img.xz system-gapps.img.xz
sha256sum system-vanilla.img.xz system-gapps.img.xz > SHA256SUMS
```

These checks cover the generated image. The supported installation procedure and physical test evidence are documented separately. [Installation](INSTALLATION.md) · [Hardware validation](DEVICE_TESTING.md)

## Porting to another source revision

The kit targets the pinned December source. For a newer Android tree, use the patch inputs and source overlays as references. Check the per-patch triage, adapt the product configuration, and retain the real AVF packages. The standalone [product installer](../tools/install-products.sh) registers the two targets in a ported checkout. Build or install the TrebleApp prebuilt at the path selected by its Android makefile if your port does not already supply it. [Patch triage](patch-triage.md) · [Source overlay inventory](../source-overlays/INVENTORY.json)

Use GNU `diff` on the build host because Soong uses its `-u` and `-F` flags. If a source repo is missing objects, verify its pinned revision can still be fetched from upstream. A source tree created with Repo's `--reference` option may depend on the original reference tree's object store.
