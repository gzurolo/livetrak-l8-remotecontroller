# Linux port (experimental)

> [!WARNING]
> **Not tested on Linux with a real mixer.** Use it at your own risk. It may not work at all. For the first try, turn speakers and amplifiers off and take headphones off.

This folder lets the remote run on Linux instead of a Mac. The server and the website are the same. Only the two small helpers are new: one talks to the mixer over USB and sends the same requests as the Mac version, with the same limits. The other listens for the live spectrum.

What has been checked so far: the start script, server and website ran in a Linux container with the simulator. The two helpers were only checked with made-up answers and test tones, never with a real mixer.

The mixer still needs the custom firmware from this project, see the [main README](../../README.md).

## What you need

- A Linux computer with [Node.js](https://nodejs.org) (the Mac version was tested with version 22) and a C compiler. On Debian or Ubuntu:

```bash
sudo apt install build-essential
```

- Only for the live spectrum, the ALSA headers. Without them the remote starts anyway:

```bash
sudo apt install libasound2-dev
```

No extra USB library and no special driver are needed.

## Set it up once

Without this rule, only root may talk to the mixer. Please don't run the server as root instead. In this folder:

```bash
sudo cp 70-zoom-l8.rules /etc/udev/rules.d/
```

```bash
sudo udevadm control --reload-rules
```

Then unplug the USB cable and plug it in again. If the computer has no desktop, or you only reach it over SSH, first read the comment in `70-zoom-l8.rules`.

## Start it

```bash
./start-linux.sh
```

The first start compiles the helpers. After that, the terminal shows the addresses for this computer and for the tablet, and the access code. Stop it with Ctrl+C.

## Live spectrum

The spectrum behind the EQ curve needs the sound of the mixer over USB. In its normal setting **PC/Mac**, the L-8 describes its audio part as made for Zoom's own drivers, so Linux most likely can't use it. Choose the class-compliant setting instead:

1. On the mixer: **MIXER > AUDIO I/F > iOS**, then **YES**. The USB connection may drop for a moment. The mixer forgets this setting when it is switched off.
2. Check that Linux sees it. `arecord -l` (package `alsa-utils`) should list a card with `L-8` in its name.
3. Open the EQ view of a channel.

Good to know:

- Whether remote control keeps working in the **iOS** setting has not been tried. If it doesn't, go back to **PC/Mac** and use the remote without the spectrum.
- The helper asks for 48 kHz first, then 44.1 kHz. If the mixer is set to 44.1 kHz, start with `L8_RATE=44100 ./start-linux.sh`. It is not known whether a different rate would change the setting of the mixer, so don't try this during a recording. There is no spectrum at 96 kHz.
- It uses the inputs of the L-8 directly through ALSA. While it is running, other programs probably can't record from the mixer, and if the sound server of the desktop is holding the inputs, there is no spectrum. It only listens while an EQ view with the spectrum is open.
- If the page says **No spectrum**, the reason is in the terminal.
- If the page says that the spectrum program is missing on the Mac, the helper was not compiled. Install the ALSA headers and start again.
- Nothing is recorded or stored.

## What is different from the Mac

- Some texts on the page say "Mac" where they mean the computer the server runs on.
- The computer only stays awake where `systemd-inhibit` is available, and closing a laptop lid can still send it to sleep.

## If something doesn't work

| What you see | What to try |
|---|---|
| "No access to the mixer" | Install the rule above and plug the cable in again |
| Mixer not found | Check that it is on and connected with a data cable. `cat /sys/bus/usb/devices/*/product` should list `L-8` |
| The mixer does not answer | The custom firmware is probably not running on it |
| The tablet can't connect | A firewall may block port 8088. Allow it only in your own network |

## Test list

Reports are welcome, please open an issue with your distribution, the kernel version (`uname -r`) and the points that worked or failed. Never post your access code.

Speakers off and headphones off, then in this order:

1. The helper compiles without errors.
2. The page opens and shows the mixer as connected.
3. Moving a fader on the mixer moves it on the page. Level meters follow a signal.
4. A small fader move on the page, on a quiet channel, shows up on the mixer.
5. Mute, EQ, pan, effect, MIX A to C and the buttons under **Display** work.
6. Saving a scene and loading it again works.
7. Unplugging USB shows "not found", plugging it in again reconnects without a restart.
8. A tablet connects with the QR code.
9. It keeps running for an hour.
10. After switching the mixer to **AUDIO I/F > iOS**, the remote reconnects and still works.
11. `arecord -l` lists the L-8, and `cat /proc/asound/card*/stream0` shows 12 capture channels.
12. The spectrum moves with the sound of the right channel. Try channels 1, 7 and 8, because the channel order comes from the manual.
13. The sample rate shown on the mixer is unchanged after opening the EQ view.
14. The spectrum comes back after closing and opening the EQ view, and after unplugging USB.
