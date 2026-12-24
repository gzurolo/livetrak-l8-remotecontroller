# LiveTrak L-8 Remote Controller

Unofficial custom firmware and a browser-based remote control for the Zoom LiveTrak L-8. Move the faders, EQ and effects from a tablet or computer, and add things the mixer never had: a compressor on every channel, three free EQ points per channel, adjustable EQ frequencies and as good as unlimited scenes.

![Demo: a tablet controls the mixer, then faders, EQ and compressor on the website](docs/demo.gif)

[Short video with sound](docs/demo.mp4)



*Pictures and video show a simulated mixer with made-up channels. The mixer, the tablet and the desk in the video are computer animation, not a recording. The sound in the video is simulated too and was not recorded from an L-8: EQ and compressor follow the same formulas as this project, the reverb is only an imitation. Music and voice are computer-generated.*

> [!CAUTION]
> **Use at your own risk.** Flashing custom firmware can make your mixer permanently unusable and probably costs you the warranty. Nobody involved in this project is liable for damaged mixers, lost recordings, damaged speakers or hearing. If you can't afford to lose the mixer, don't flash it.

> [!IMPORTANT]
> **Only for mixers with main firmware 1.30** (BOOT 1.10, PANEL 1.00, SOUND 1.00). The build tool checks this and refuses everything else.

This project is not made, approved or supported by Zoom. "Zoom" and "LiveTrak" are names of their owner and are only used here to say which mixer this is for.

> [!NOTE]
> **Use a tablet in landscape or a computer, not a phone.** The interface is made for larger screens, about 8 inches and up. On a phone the controls are too small and crowded, so it isn't recommended.

### TL;DR: Want to try it right away? [Start with what you need](#what-you-need)

## How far it is tested

Please read this before you decide.

- **One mixer, one Mac.** Everything was tried on a single L-8 and a single Mac with Apple chip. Nothing was tested on Windows, Linux or Intel Macs. The remote is made for the Mac. There is an [experimental Linux version](#linux-and-windows) that nobody has tried with a mixer yet.
- **Very new.** Version 1.50 is from 24 December 2026, and the first custom version ran on that mixer only a few days earlier. There is no long-term experience.
- **Made together with Claude.** The firmware, website and apps were written with an AI assistant. The firmware code was compared with reference calculations in a simulator, but not reviewed by an independent firmware engineer.
- **Compressor and free EQ points are not tested enough to rule out sound problems.** They are optional. If you leave them off, they don't touch the audio, see [What happens when they are off](docs/manual.md#what-happens-when-they-are-off).
- **The newest parts of the website** were mostly tested against the simulator only.

## Known risks

- A failed or interrupted flash can leave the mixer unable to start. This project never writes the boot part, so the updater should survive, but **recovery from a broken main program has never been tried**. Going back to the original 1.30 was only tested from a working mixer.
- A bug in audio code can cause sudden, very loud noise. Turn speakers off and take headphones off for the first start.
- The seven scenes inside the mixer are **not** part of the backup. Write them down first.
- Don't use it for the first time at a gig.
- Never install Zoom's public update 1.12 on a mixer that has 1.30. It is older and was not tested for this.
- The access code protects the website, but the connection is not encrypted. Use it only in your own network.

## What you need

- A LiveTrak L-8 with firmware 1.30, its power supply, a USB cable and an SD card
- A Mac (or Linux, [experimental](#linux-and-windows)) with [Node.js](https://nodejs.org) (tested with version 22) and Apple's command line tools. This installs them:

```bash
xcode-select --install
```

- A tablet with a screen of about 8 inches or more, used in landscape, in the same Wi-Fi as the Mac and with an up-to-date browser. You can also use the page on the Mac itself.

There is **no ready-made firmware file** here, because it would contain software owned by Zoom. You make a backup of your own mixer, and the build tool combines it with the code from this project on your computer.

Want to look first? The [simulator](#try-it-without-a-mixer) needs no mixer.

## Installation

### 1. Download the project

Use **Code > Download ZIP** and unpack it, or:

```bash
git clone https://github.com/gzurolo/livetrak-l8-remotecontroller.git
```

### 2. Back up your own mixer

This reads the flash memory and writes it to the SD card.

1. Write down or photograph the settings of your seven internal scenes. Copy important projects from the SD card to your computer.
2. Switch the mixer off. Connect the power supply, don't run on batteries. Insert the SD card. If it already holds a file named `DUMPFLASH.BIN`, move that away, it would be overwritten.
3. Hold **only MASTER and MIX A** and switch the mixer on. The display shows `FLASH CHECK` and the versions of the four parts.
4. Press **MIX C**. The display shows `Dump…`. Wait for `Complete!`.
5. Switch off and copy `DUMPFLASH.BIN` to your computer. It must have exactly 8,323,072 bytes.
6. Keep a second copy somewhere safe. **Don't share this file**, it contains software owned by Zoom.

> [!WARNING]
> Never hold **SOUND PAD 1 and MASTER** while switching on. That is the update for the boot part, and nothing in this project needs it.

### 3. Build your firmware

Open Terminal in the project folder. First check whether your mixer matches, this writes nothing:

```bash
python3 firmware/l8patch.py check ~/Downloads/DUMPFLASH.BIN
```

If it does, build the files:

```bash
python3 firmware/l8patch.py build ~/Downloads/DUMPFLASH.BIN
```

The tool asks you to type `at my own risk`. After that you get a folder `l8-firmware-out` with two files:

| File | Purpose |
|---|---|
| `custom-1.50/L8MAIN.BIN` | the custom firmware |
| `original-1.30/L8MAIN.BIN` | the rescue file with your original firmware |

If the tool refuses your dump, stop there. Your mixer has another version, and there is deliberately no way to skip the check.

### 4. Flash it

1. Turn off speakers and amplifiers and take headphones off. Unplug USB. Keep the power supply connected.
2. Copy `custom-1.50/L8MAIN.BIN` to the top level of the SD card. **No other file named `L8….BIN` may be on the card.**
3. Hold **SOUND PAD 1 and MIX A** and switch the mixer on.
4. The display must show `UPDATE SYSTEM` and `1.30 -> 1.50`. If it shows anything else, for example `UPDATE BOOT` or `UPDATE SYSTEMS`, press **PAD 3** to cancel.
5. Press **PAD 2** to start. Wait for `Complete!` and don't switch off before that.
6. Switch off and **delete `L8MAIN.BIN` from the card**.
7. Check the result: hold only MASTER and MIX A while switching on. `FLASH CHECK` must show `Cksm 88D0`. With any other value, don't use the mixer and flash the rescue file.
8. Start normally with the speakers still off, look at the level meters, then bring the master up slowly.

### 5. Start the remote

1. Connect the mixer to the Mac by USB.
2. Double-click **`Start L-8 Remote.command`** in the folder `remote`. If macOS blocks it, open **System Settings > Privacy & Security** and choose **Open Anyway**.
3. The page opens on the Mac. If macOS asks whether `node` may accept incoming connections, allow it, otherwise a tablet can't connect.
4. On the Mac, click **Connect tablet** and scan the QR code with the tablet.

Keep the Terminal window open while you use the remote. Everything else is in the [user manual](docs/manual.md).

### Updating from an earlier version of this project

> [!IMPORTANT]
> Up to version 1.49, the mixer lost the added values in its seven internal scenes whenever it was switched off or a project was loaded: compressor, EQ frequencies, free points, names and colours. Version 1.50 fixes this. It also uses a new format, so **the added values in scenes made with an earlier version can't be read any more**. Faders, mutes, pan, the normal EQ and scenes saved on the Mac are not affected.

1. Load the internal scenes you want to keep while the mixer still has their added values, and save them on the Mac.
2. Stop the remote and download the project again. If you unpack it into a new folder, copy `szenen.json` and `ansicht.json` from the old `remote` folder into the new one, they hold your scenes and channel names. Start the new remote and reload the page on the tablet. An old remote doesn't understand the new format. The new one also works with 1.49.
3. Build the firmware as in step 3 of the installation. Use your **first dump with the original 1.30** for this. The tool refuses a dump from a mixer that already runs custom firmware.
4. Flash it as in step 4. The display then shows your present version in front, for example `1.49 -> 1.50`.

### Going back to the original

Flash `original-1.30/L8MAIN.BIN` in the same way. The display shows `1.50 -> 1.30`, and `FLASH CHECK` shows `Cksm 1F21` afterwards.

## What it looks like

| | |
|---|---|
| ![Faders with live levels](docs/images/mixer.png) Faders and mutes with live levels | ![Sound view](docs/images/sound.png) EQ, compressor, pan and effect for every channel |
| ![EQ view with spectrum](docs/images/eq.png) EQ with free points and live spectrum | ![Compressor view](docs/images/compressor.png) Compressor with curve and gain reduction |
| ![Scenes](docs/images/scenes.png) Scenes saved on the Mac | ![Display](docs/images/display.png) The mixer's own display and keys |

## Not supported yet

Not on the website yet: playing the SOUND PADs, choosing the input of channels 7 and 8, holding rewind or fast-forward to search, and dedicated pages for the recorder, projects, markers and metronome. Most recorder and menu functions can be reached through the **Display** area. The missing parts may be added if enough people ask for them, so please open an issue.

Some things can't be controlled remotely, such as the GAIN knobs. The [manual](docs/manual.md#what-only-works-at-the-mixer) lists them and explains the workarounds.

## Linux and Windows

> [!WARNING]
> **The Linux version is experimental. It compiles, but it has never been tried with a real mixer.** It may not work at all. If you feel like trying it, feel free, at your own risk, and please tell us in an issue how it went.

The server and the website are plain Node.js. Only two small helper programs are written for one system: one talks to the mixer over USB, the other listens for the live spectrum. `remote/linux` holds new versions of both for Linux. The spectrum needs the mixer setting **AUDIO I/F > iOS** there and is just as untested. It is also unknown whether the remote control itself works in that setting. Installation and a test list are in [`remote/linux`](remote/linux/README.md).

There is no Windows version. It is probably harder because of the drivers. Help is welcome.

The firmware build tool only needs Python 3 and was also only tried on the Mac. The tablet can run any system, it only needs a browser.

## Try it without a mixer

The simulator starts the website with a made-up mixer, only on your own computer. It needs Node.js and a normal shell, so it also runs on Linux.

```bash
./remote/simulator/start.sh
```

Then open the address it prints.

## The app

The website works in any current browser, so you don't need an app. For Android there is a small app that opens the same page in full screen and finds the Mac again by itself. The finished APK is attached to the [release](https://github.com/gzurolo/livetrak-l8-remotecontroller/releases). It is not in the Play Store, so Android asks whether you want to allow the installation. It was tried in the emulator with Android 9 and 16 and on one tablet.

**A finished Mac app is not included**, because it is not notarised by Apple. On the Mac, just use the browser. If you want the app anyway, you can build it yourself from the source in [`app`](app/README.md).

## What is in this repository

| Folder | Content |
|---|---|
| [`firmware`](firmware/README.md) | build tool, patch with our own code, assembly source, tests |
| `remote` | server, website and USB helpers for macOS, simulator, [experimental Linux version](remote/linux/README.md) |
| [`app`](app/README.md) | source code of the optional app (Tauri): Android, also as a finished APK under Releases; Mac only to build yourself |
| [`docs`](docs/manual.md) | user manual, pictures, video |

The page is available in English and German. Many names inside the code are German, comments are English.

## Licence

The code of this project is available under the [MIT licence](LICENSE), without any warranty. It does not cover Zoom's firmware, which is not included here. Components by others are listed in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
