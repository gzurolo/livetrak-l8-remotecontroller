#!/bin/bash
# Builds the apps into dist/. Usage: ./build.sh [mac|android]
set -euo pipefail
cd "$(dirname "$0")"
source ./env.sh
unset CI
V=$(node -p 'require("./src-tauri/tauri.conf.json").version')
mkdir -p dist
[ -d node_modules ] || npm ci
(cd src-tauri && cargo test --lib)
if [ "${1:-mac}" = mac ]; then
  npx tauri build --bundles app
  rm -rf dist/L-8.app dist/L-8.app.zip
  ditto src-tauri/target/release/bundle/macos/L-8.app dist/L-8.app
  ditto -c -k --keepParent dist/L-8.app dist/L-8.app.zip
fi
if [ "${1:-android}" = android ]; then
  [ -f signing/keystore.properties ] || { echo "The signing key in signing/ is missing, see README.md."; exit 1; }
  npx tauri android build --apk --target aarch64 armv7 x86_64
  cp src-tauri/gen/android/app/build/outputs/apk/universal/release/app-universal-release.apk "dist/L-8-$V.apk"
  "$ANDROID_HOME/build-tools/36.0.0/apksigner" verify "dist/L-8-$V.apk"
fi
ls -la dist
