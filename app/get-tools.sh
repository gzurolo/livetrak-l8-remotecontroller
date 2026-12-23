#!/bin/bash
# Downloads the build tools into .tools, in the versions the app was built with.
# Usage: ./get-tools.sh [mac|android|emulator]   Without an argument: everything to build both apps, no emulator.
set -euo pipefail
cd "$(dirname "$0")"
WHAT="${1:-all}"
case "$WHAT" in all|mac|android|emulator) ;; *) echo "Usage: $0 [mac|android|emulator]"; exit 1;; esac
mkdir -p .tools/download
source ./env.sh
L="$PWD/.tools/download"
fetch() { # address, file, SHA-256
  curl -fL --progress-bar -o "$L/$2" "$1"
  echo "$3  $L/$2" | shasum -a 256 -c - >/dev/null || { echo "Checksum of $2 is wrong."; exit 1; }
}
if [ ! -x "$CARGO_HOME/bin/cargo" ]; then
  U=https://static.rust-lang.org/rustup/dist/aarch64-apple-darwin/rustup-init
  fetch "$U" rustup-init "$(curl -fsSL "$U.sha256" | cut -d' ' -f1)"
  chmod +x "$L/rustup-init"
  "$L/rustup-init" -y --no-modify-path --profile minimal --default-toolchain 1.100.1
fi
if [ "$WHAT" != mac ]; then
  rustup target add aarch64-linux-android armv7-linux-androideabi x86_64-linux-android
  if [ ! -x "$JAVA_HOME/bin/java" ]; then
    fetch "https://api.adoptium.net/v3/binary/version/jdk-21.0.13.1%2B2/mac/aarch64/jdk/hotspot/normal/eclipse" jdk.tgz 48067f2b7c958ed104a9d8a5749be7d25220b0a356b4d2d1bcfaab3e16ad0b14
    mkdir -p .tools/jdk; tar xzf "$L/jdk.tgz" -C .tools/jdk --strip-components 1
  fi
  if [ ! -x "$ANDROID_HOME/cmdline-tools/latest/bin/sdkmanager" ]; then
    fetch https://dl.google.com/android/repository/commandlinetools-mac-15641748_latest.zip clt.zip a2253766e128f6d4ff594d23857b67f52028a7e8773b2634dcc3d3e60d13b290
    mkdir -p "$ANDROID_HOME/cmdline-tools"; unzip -q "$L/clt.zip" -d "$ANDROID_HOME/cmdline-tools"
    mv "$ANDROID_HOME/cmdline-tools/cmdline-tools" "$ANDROID_HOME/cmdline-tools/latest"
  fi
  # Asks you to accept the Android SDK licence the first time.
  sdkmanager platform-tools "platforms;android-36" "build-tools;36.0.0" "ndk;28.2.13676358"
  # If the folder is open in Finder while unpacking, a .DS_Store makes the NDK land one level too deep.
  N="$ANDROID_HOME/ndk/28.2.13676358"
  if [ ! -f "$N/source.properties" ] && [ -f "$N/android-ndk-r28c/source.properties" ]; then
    rm -f "$N/android-ndk-r28c/.DS_Store"
    mv "$N/android-ndk-r28c"/* "$N/"
  fi
  for d in ndk/28.2.13676358/source.properties platforms/android-36/android.jar build-tools/36.0.0/apksigner platform-tools/adb; do
    [ -f "$ANDROID_HOME/$d" ] || { echo "Incomplete download: $d is missing. Close Finder windows, delete .tools/android and start again."; exit 1; }
  done
  if [ "$WHAT" = emulator ]; then
    sdkmanager emulator "system-images;android-28;default;arm64-v8a" "system-images;android-36;default;arm64-v8a"
  fi
fi
rm -f "$L/rustup-init" "$L/jdk.tgz" "$L/clt.zip"
echo "Done. Next: ./build.sh"
