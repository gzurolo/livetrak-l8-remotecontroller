# App

A small app that opens the website of the remote in its own window, without a browser around it. The page always comes from the Mac, so a new version of the website needs no new app.

It is optional. Everything works in the browser as well. It is meant for tablets in landscape with about 8 inches or more. Phones are not recommended, the interface isn't made for small screens.

## Android

Needs Android 7 or newer and **Android System WebView 103** or newer. Tried in the emulator with Android 9 and 16 and on one tablet.

1. Copy the APK to the device and open it in the Files app.
2. The first time, Android asks whether this source may install apps. Allow it and go back. Play Protect may warn because the app is not from the store.
3. On the Mac, start the remote and click **Connect tablet**. In the app, scan the QR code or type in the address and code.

The app remembers both and connects by itself next time. If the Mac has a new address, the app looks for it in the same Wi-Fi. It only opens addresses in your own network. The camera is only used for the QR code.

## Mac

A finished Mac app is not included, because it is not notarised by Apple and macOS would block it. The browser does the same job. If you build it yourself, it starts on your own Mac.

## Building

You need a Mac with Apple chip, Node.js and Apple's command line tools. Run these in this folder:

```bash
./get-tools.sh
```

```bash
./build.sh
```

The first script downloads Rust, Java and the Android tools into `.tools` (about 2 GB, several GB on disk) and asks you to accept Google's licence for the Android SDK. The second builds both apps into `dist`. Add `mac` or `android` to either to do only one of them. For the Mac app alone, only Rust is needed.

You can delete `.tools`, `node_modules` and `src-tauri/target` at any time. Don't run `tauri android init` again, it can overwrite the changes in `src-tauri/gen/android`.

### Your own signing key for Android

The key of the published APK is not in this repository, so your build is a different app to Android. Uninstall the other one first. Create a key once:

```bash
mkdir -p signing && source ./env.sh && keytool -genkeypair -keystore signing/release.jks -alias l8 -keyalg RSA -keysize 4096 -validity 10000 -dname "CN=L-8 Remote"
```

Then write `signing/keystore.properties`:

```
storeFile=release.jks
password=your password
keyAlias=l8
```

Keep a copy of the folder `signing` and never publish it.

## Structure

- `ui`: start page of the app, English and German
- `src-tauri/src/adresse.rs`: which addresses are allowed
- `src-tauri/src/netz.rs`: recognising the Mac and finding it again
- `src-tauri/src/rueckfrage.rs`: confirmation dialogs on the Mac
- `src-tauri/gen/android/app/src/main/java`: full screen, back button, QR scanner
- `test/fake-server.mjs`: small server for testing the app without a mixer
