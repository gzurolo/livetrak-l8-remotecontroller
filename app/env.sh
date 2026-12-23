# Build environment for this folder only. Use with:  source env.sh
L8APP="$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")" && pwd)"
export CARGO_HOME="$L8APP/.tools/cargo" RUSTUP_HOME="$L8APP/.tools/rustup"
export ANDROID_HOME="$L8APP/.tools/android" GRADLE_USER_HOME="$L8APP/.tools/gradle"
export ANDROID_USER_HOME="$L8APP/.tools/android-user" ANDROID_AVD_HOME="$L8APP/.tools/android-user/avd"
export JAVA_HOME="$L8APP/.tools/jdk/Contents/Home" npm_config_cache="$L8APP/.tools/npm"
NDK_HOME="$ANDROID_HOME/ndk/$(ls "$ANDROID_HOME/ndk" 2>/dev/null | tail -1 || true)"; export NDK_HOME
export PATH="$CARGO_HOME/bin:$JAVA_HOME/bin:$ANDROID_HOME/cmdline-tools/latest/bin:$ANDROID_HOME/platform-tools:$ANDROID_HOME/emulator:$PATH"
# Keep the paths of this computer out of the finished programs
export RUSTFLAGS="--remap-path-prefix=$CARGO_HOME=cargo --remap-path-prefix=$RUSTUP_HOME=rustup --remap-path-prefix=$L8APP=app"
