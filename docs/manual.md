# User manual

For custom firmware 1.50 and the website in this repository. Installation is described in the [README](../README.md#installation).

- [What the L-8 can do by itself, and what is new](#what-the-l-8-can-do-by-itself-and-what-is-new)
- [What happens when they are off](#what-happens-when-they-are-off)
- [Starting and connecting](#starting-and-connecting)
- [Faders and mixes](#faders-and-mixes)
- [Sound view](#sound-view)
- [EQ](#eq)
- [Compressor](#compressor)
- [Scenes](#scenes)
- [Gain targets, Hi-Z and −26 dB](#gain-targets-hi-z-and-26-db)
- [Headphone knobs A to C](#headphone-knobs-a-to-c)
- [Channel names and hidden channels](#channel-names-and-hidden-channels)
- [Initialize](#initialize)
- [Effect](#effect)
- [Display](#display)
- [What only works at the mixer](#what-only-works-at-the-mixer)
- [Not supported yet](#not-supported-yet)
- [Problems](#problems)

## What the L-8 can do by itself, and what is new

| Function | Original L-8 | Added here |
|---|---|---|
| Faders and mutes for MASTER and MIX A to C | yes | remote control |
| Low Cut | 75 Hz | remote control, adjustable from 40 to 600 Hz |
| EQ High, Mid, Low | fixed frequencies | remote control, adjustable frequencies, adjustable Q for Mid |
| Free EQ points | no | three per channel |
| Compressor | no | one per channel |
| Pan, effect send, effect type and its two controls | yes | remote control |
| Scenes | 7 in the mixer | up to 500 more on the Mac; the new settings are stored in both |
| REC/PLAY per track | yes | remote control |
| Recorder, tempo, menus | yes | through the picture of the display |
| Level meters | LEDs | live levels with peak and clip marks |
| Spectrum behind the EQ | no | yes, calculated on the Mac |
| Channel names, colours, hidden channels | no | yes |
| Undo and redo | no | the last 100 changes on each device |
| Bypass for comparing | no | for EQ and compressor |
| Gain targets | no | a note of where the GAIN knobs should be, saved with the scenes |

The mixer still works by hand as before. Changes at the mixer appear on the website.

## What happens when they are off

The compressor and the free EQ points were made together with Claude and are **not tested enough to rule out sound problems**. You can simply leave them out. Here is exactly what that means, taken from the firmware code:

- **All off on every channel:** the firmware asks once per audio block whether anything is active, and then continues with the original code. It doesn't read or change a single sample. The question takes about 21 processor cycles, roughly 0.004 % of the time available, so practically nothing but not literally zero.
- **Off on one channel, on for another:** the audio of the channel that is off stays bit for bit unchanged.
- **Switching off:** the effect fades out so that nothing clicks. This takes about one to one and a half seconds. After that the channel is untouched again.
- **All on:** the simulator shows about 3 % processor load for eight compressors and about 2 % for all 24 EQ points.
- **At 96 kHz** both are always inactive.

Three more things to know:

- **They are not always off after switching on.** A mixer that never used them starts with both off. From then on, the settings are stored with the mixer's scenes and projects, so loading such a scene or project, also when the mixer starts, can switch them on again. Scenes from before version 1.50 load with both off.
- **The adjustable EQ frequencies work differently.** They are not an extra stage, they change the settings of the L-8's own EQ and Low Cut. At their standard values, the filters are calculated exactly as in the original firmware.
- **A few small additions always run.** The firmware measures its processor load. If the audio processing takes too long several times in a row, it switches all compressors and free EQ points off. This does not touch the audio.

These statements come from the code and from simulator tests that compare every sample. They were not measured at the outputs of a mixer.

## Starting and connecting

> [!NOTE]
> **Use a tablet in landscape or a computer, not a phone.** The interface is made for larger screens, about 8 inches and up. On a phone the controls are too small and crowded, so it isn't recommended.

This describes the Mac. For the experimental Linux version, never tried with a real mixer, see [remote/linux](../remote/linux/README.md).

1. Connect the mixer to the Mac by USB and switch it on.
2. Double-click `Start L-8 Remote.command` in the folder `remote`. The page opens on the Mac.
3. For a tablet, click **Connect tablet** on the Mac and scan the QR code. The device must be in the same Wi-Fi. You can also type in the address and the six-digit code shown in the Terminal window.

While that window is open, the Mac stays awake. Close it to stop.

- The QR code contains the access code, so don't pass it on. For a new code, delete `remote/zugangscode.txt` and start again.
- The page starts in English. The flag at the top right switches to German. Each device remembers its choice.
- Switch off automatic screen lock on the tablet. The browser can't always keep the screen on.

## Faders and mixes

![Faders](images/mixer.png)

- **Move:** put your finger on a fader or knob and drag up or down. A tap alone never changes a value.
- **MASTER, MIX A, MIX B, MIX C** choose which mix the channel faders and EFX show.
- **REC/PLAY** above each channel steps through the same states as on the mixer. Red is record, green is playback, grey is off. Be careful live: on playback, the channel's input is switched off.
- **Undo and redo:** the arrows at the top right, on the Mac also Cmd+Z and Shift+Cmd+Z. One movement is one step, and so is a loaded scene. A value that was changed at the mixer or on another device in the meantime stays as it is. REC, PLAY, the display keys and saving or deleting scenes can't be undone.
- **Physical faders have no motors.** After a change on the website, the real fader takes over once it reaches the new position.

**Levels.** The bars use the same measurements as the LEDs on the mixer, after EQ, compressor and fader. Read them against the scale next to the slot: 0 is full scale, and the bar never goes above it. EFX and MASTER have two bars for left and right, and their number is the louder side. The numbers printed to the left of the LEDs on the mixer belong to the fader, not to the LEDs. The LED just above the printed −5 means −12 dB, the one next to the 0 means −6 dB and the one next to +10 means 0 dB. The number and the white line hold the peak for 1.5 seconds. The mixer only measures the mix that is selected on it. For another mix the page calculates the level from the fader positions, marked with "≈".

**CLIP IN** means the input was overloaded, so turn GAIN down at the mixer. **CLIP** means full scale was reached after the fader or at the master. Tap a mark to clear it.

## Sound view

![Sound view](images/sound.png)

**Show sound** changes the channels from faders to EQ, compressor, effect, pan and Low Cut. **Back to faders** goes back. EFX is above PAN because the signal for the effect is taken before PAN, so PAN does not change what the effect gets.

Double-tap a knob to reset it. Bright knobs with a coloured ring have been changed, pale ones are at their standard value.

A muted channel shows a red bar with the mute symbol instead of its level.

## EQ

![EQ view](images/eq.png)

Tap the small curve at the top of a channel.

- Drag the points: sideways for the frequency, up and down for the gain. **LC** is the Low Cut and only moves sideways. Double-tap a point to reset the whole band.
- The knobs below show the same values, plus the Q of Mid. A high Q is narrow, a low one wide. **Std.** is the original behaviour, where Mid gets narrower the more you boost or cut.
- Tap the number below a knob to type a value. This also works in the compressor view. Gains go in steps of 0.1 dB and frequencies in steps of 1 Hz. The Q only has fixed steps, so the page picks the nearest one and tells you which. For Mid, High and the free points, numbers below 20 count as kHz.
- If you turn an EQ knob at the mixer, that band goes back to the mixer's own steps of 0.5 dB.
- **Free points** shows the three additional points. Each has its own frequency (20 Hz to 19 kHz), gain (±15 dB), Q and switch.
- **Bypass** sets the EQ to 0 dB and switches Low Cut off for comparing. Your values come back with the next tap. Switch bypass off before you save a scene at the mixer or stop the remote.
- **Reset EQ** returns the frequencies and gains to standard and switches the free points off. Low Cut stays on or off as it is.

| Band | Range | Standard |
|---|---|---|
| Low Cut | 40 to 600 Hz | 75 Hz |
| Low | 40 to 640 Hz | 100 Hz |
| Mid | 100 Hz to 10 kHz | 2.5 kHz |
| High | 2 to 16 kHz | 10 kHz |

**Spectrum.** The dashed line shows the input. The filled area shows the signal after Low Cut and EQ, calculated by the Mac from the input and the curve, without the compressor. For this, choose **MIXER > AUDIO I/F > PC/Mac** at the mixer. macOS asks once for microphone access for the Terminal. Nothing is recorded. There is no spectrum at 96 kHz. The experimental Linux version needs a different setting, see [remote/linux](../remote/linux/README.md#live-spectrum).

## Compressor

![Compressor view](images/compressor.png)

The **COMP** knob in the sound view sets everything at once. Fully down is off. Turning it up lowers the threshold to −24 dB and adds up to 12 dB of makeup gain, at a ratio of 4:1. The yellow bar shows the gain reduction.

Tap the bar (**Details**) for the single settings:

| Setting | Range | What it does |
|---|---|---|
| Threshold | 0 to −50 dB | above this level the signal is turned down |
| Ratio | 1:1 to 20:1, then limiter | how strongly it is turned down |
| Knee | 0 to 12 dB, standard 6 | how softly the compressor starts at the threshold |
| Attack | 0.5 to 100 ms | how fast it reacts |
| Release | 30 ms to 2 s | how fast it lets go |
| Makeup | 0 to 12 dB | raises the channel again. **This makes it louder, so be careful with speakers.** |

With the knobs, attack moves in steps of 0.5 ms and release in fixed steps. Typed values are finer: 0.1 ms for attack, 1 ms for release, 0.1 for the ratio and 0.1 dB for makeup. Threshold and knee go in whole dB.

"manual" at the COMP knob means a single setting was changed. Turning COMP sets all of them again.

The compressor sits after the EQ. It affects the outputs, the headphones and the master recording, but not the recordings of the single tracks.

## Scenes

![Scenes](images/scenes.png)

**Menu > Scenes**

- **On the Mac:** enter a name and tap **Save**. Tapping a name loads the scene at once. **Back to the state before loading** undoes that. The button with the three dots overwrites, renames, moves or deletes. The scenes are stored in `remote/szenen.json`, so back that file up now and then.
- **In the L-8:** the seven internal scenes can be loaded from the page. Save them at the mixer or through the display. They also keep compressor, EQ frequencies, free points, names, colours and [gain targets](#gain-targets-hi-z-and-26-db). Up to version 1.49 these added values were lost when the mixer was switched off or a project was loaded. Scenes stored with those versions load without them. This is still new, so keep important scenes on the Mac too.

Loading a scene can change levels suddenly. The page doesn't ask first.

## Gain targets, Hi-Z and −26 dB

**Menu > Gain**

**Why it works this way:** GAIN on channels 1 to 6 is an analogue knob, and Hi-Z (channels 1 and 2) and −26 dB (channels 3 to 6) are switches at the input. The L-8 can't read or move them, so neither can the website. After loading a scene they could be anywhere, and the mix would sound wrong. That is why you can write down here where they should be.

**How to use it:**

1. Set GAIN, Hi-Z and −26 dB at the mixer as usual.
2. Drag the knobs on the page to the same position. The eleven marks are the same as on the mixer. Tap Hi-Z or −26 dB if the switch is pressed. This only changes the scale that is shown. The value below each knob is the gain in dB. It was measured on one L-8 and is approximate.
3. Save a scene, on the Mac or in the L-8. The targets are saved with it.
4. When you load that scene later, from the page or at the mixer, the page lists what to set at the mixer. Set it and tap each entry to tick it off. If you load a scene at the mixer whose targets are the same as the present ones, no list appears.

The targets are only a note. Moving them changes nothing in the sound. They are saved in scenes on the Mac and, from version 1.50 on, also in the mixer's own scenes.

## Headphone knobs A to C

The button with the headphones shows the position of **MONITOR OUT A, B and C**, from 0 to 10.

**Why it is display only:** the firmware can read these three knobs, but they are physical knobs without a motor. A value set from the website would no longer match the knob.

**What it is for:** you can see from a distance whether someone's headphones are turned down or right up. To change it, turn the knob at the mixer. What a musician hears can also be changed remotely with the faders of MIX A, B or C.

I found no way to read the headphone knob for **MASTER**, so it is missing. The MONITOR OUT switches are not shown either.

## Channel names and hidden channels

**Menu > Channels**

The colour field next to each name offers eight colours and **No colour**. A coloured channel gets a stripe at the top and its name is shown on that colour, so you find it faster. A yellow dot next to a name in the fader view means that the compressor is on.

Names can have up to 14 characters. Hidden channels disappear from the page on all devices, and the others get wider. They keep running in the mixer. If a hidden channel receives a signal, a warning appears. **Show** brings it back, **That's intended** hides the warning on this device.

In the mixer's own scenes there is room for 15 bytes per name, and accented letters count twice.

## Initialize

**Menu > Initialize** puts the mixer back to a clean start. The page asks first.

- All channels are muted, and their faders go to 0 dB in MASTER and MIX A to C.
- EQ, compressor, effect send, pan, Low Cut, names, colours, hidden channels and gain targets are reset.
- MASTER and the effect stay as they are.

The arrow for undo brings the previous state back.

## Effect

![Effect](images/effect.png)

Choose one of the eight effect types and set its two controls. **EFX** on a channel sets how much signal goes into the effect, the blue **EFX** fader how loud it comes back.

## Display

![Display](images/display.png)

A live picture of the mixer's display with its mode keys, function keys and the menu knob. (The picture above comes from the simulator.) It reaches most of what has no control of its own on the page:

- recorder: play, stop, record, overdub, markers, tempo
- saving internal scenes, resetting the mixer, copying and pasting a mix
- settings of the SOUND PADs, metronome, projects, SD card and system

Not every menu was tried.

- **Avoid CARD READER.** In that mode the mixer only works as a card reader for the computer. According to Zoom's manual, nothing else works until you end it, so the website will probably lose the connection and you have to end it at the mixer. Nothing breaks, but it would be annoying during a show.
- **Changing AUDIO I/F** may interrupt the USB connection for a moment. This is untested.

The bottom line shows the processor load.

## What only works at the mixer

| Control | Why | Instead |
|---|---|---|
| GAIN, Hi-Z, −26 dB | analogue, the mixer can't read them | [gain targets](#gain-targets-hi-z-and-26-db) |
| MONITOR OUT A to C | physical knobs, can only be read | [display](#headphone-knobs-a-to-c), and the faders of MIX A to C |
| MASTER headphone knob | no way found to read it | none |
| 48 V phantom power | left out on purpose, it isn't needed remotely | whoever needs it presses the button at the mixer |
| Position of the physical faders | no motors | they take over once moved to the new value |
| Power switch, inserting the SD card | physical | none |

## Not supported yet

- playing the SOUND PADs 1 to 6
- choosing the input of channels 7 and 8 (LINE, USB, SOUND PAD)
- holding rewind or fast-forward to search
- dedicated pages for the recorder, projects, markers and metronome

These may follow if enough people ask for them. Please open an issue.

## Problems

| Problem | What to do |
|---|---|
| "L-8 not found" | Is the mixer on and connected by USB? Try another cable or port. |
| Connected, but no reaction | Is version 1.50 installed? `FLASH CHECK` must show `Cksm 88D0`. |
| The tablet can't connect | Same Wi-Fi? Guest networks often block devices from each other. Did you allow `node` in the macOS firewall? |
| No spectrum | Set AUDIO I/F to PC/Mac, allow the microphone for the Terminal, don't use 96 kHz. |
| Compressors and free points switched off by themselves | The overload protection stepped in. Use fewer of them and switch them on again. |
| Crackling or strange sound | Switch compressors and free points off. If it stays, go back to the [original firmware](../README.md#going-back-to-the-original), and please open an issue. |
