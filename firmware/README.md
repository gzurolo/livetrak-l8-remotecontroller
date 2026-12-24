# Firmware

How to back up your mixer, build and flash is described in the [main README](../README.md#installation). This page is for people who want to look inside.

## What the build tool does

[`l8patch.py`](l8patch.py) needs only Python 3. It takes the flash dump of your own mixer and:

1. checks that the whole dump matches the one tested version (SHA-256, no override)
2. takes the main program out of it and applies [`patch-1.50.json`](patch-1.50.json)
3. checks that both results are exactly the files that were tested, and only then writes them

The patch contains 10,176 bytes of our own code and data with the addresses where they go, the new targets of five jumps, five table entries and the version number. It contains nothing copied from the original program. The code sits in routines of the original program that are never called, and in padding. The boot part is never changed and never written.

## Files

| File | Content |
|---|---|
| `src/h.s` | USB commands, their execution in the main task, scene upload, timing |
| `src/komp.py` | generates `komp.s`: compressor and overload protection |
| `src/plan.py`, `src/schleife.json`, `src/peq.py` | schedule the inner loop and generate `peq.s`: free EQ points |
| `src/neu.s` | EQ frequencies, Low Cut, loading scenes |
| `src/acht.s` | version 1.48: free EQ points, knee, names |
| `src/feld.s` | version 1.50: packed added values in the scenes, their commands, compressor values |
| `src/symbols.ld` | addresses in the original program that our code calls, names are ours |
| `src/make_patch.py` | turns the built code into `patch-1.50.json` |
| `tests/` | simulator and tests |

Labels are German. The most frequent ones: `platz` slot, `kanal` channel, `wert` value, `lesen` read, `senden` send, `ablehnen` reject, `fertig` done, `naechster` next, `sprung` jump table, `grenzen` limits, `ablage` buffer, `szene` scene, `leerlauf` idle, `haken` hook, `bruecke` bridge, `schutz` protection, `ksetz` set compressor, `punkt` point, `guete` Q, `worte` extra values.

## Building the patch from source

You need GNU Binutils with the target `tic6x-elf`. Version 2.45 was used:

```bash
./configure --target=tic6x-elf --disable-nls --disable-gdb && make
```

Then, with the prefix of your tools:

```bash
TIC6X=/opt/tic6x/bin/tic6x-elf- ./src/build.sh
```

This needs no file from Zoom and writes the same `patch-1.50.json` again. If you change the code, `l8patch.py` will refuse the result because it only accepts the tested file. That is intended. Whoever changes the checks should know how to recover a mixer.

## Tests

The simulator runs the original code from your own dump together with ours and compares registers, memory and audio samples with a reference calculation in Python.

```bash
python3 tests/test_l8patch.py DUMPFLASH.BIN
```

```bash
TIC6X=/opt/tic6x/bin/tic6x-elf- python3 tests/prepare.py DUMPFLASH.BIN
```

```bash
TIC6X=/opt/tic6x/bin/tic6x-elf- ./tests/run.sh
```

The full run takes about 10 to 20 minutes. `tests/work` then contains Zoom's program, so never publish that folder.

The tests show that the code calculates what it should. They don't show how it sounds, how the hardware behaves over hours, or that storing in flash memory always works.

## USB commands

The mixer accepts two vendor requests to the device on endpoint 0:

| | bmRequestType | bRequest | wValue | wIndex | wLength |
|---|---|---|---|---|---|
| Read memory | C0 | 4C | low half of the address | block number | 1 to 63 |
| Command | C0 | 4D | extra << 8 \| value | command << 8 \| slot | 12 |

Block numbers 0 to 3F are the memory from C0400000 in steps of 64 KB, 41 is C0810000. The answer to a command holds three numbers: accepted, executed, `L8R2`. Slots 0 to 5 are channels 1 to 6, slots 6/7 channel 7 left and right, 8/9 channel 8.

| Command | Meaning | Slot | Extra | Value |
|---|---|---|---|---|
| 0 | mute | 0-9, 10 EFX, 11 master | | 0-1 |
| 1 | fader | 0-9 | mix 0-3 | 0-127 |
| 2 | master fader | | | 0-127 |
| 3 | effect return | | mix 0-3 | 0-127 |
| 4 | effect send | 0-9 | | 0-60 |
| 5 | pan | 0-9 | | 0-96 |
| 6 | EQ gain | 0-9 | 0 high, 1 mid, 2 low | 0-60, 30 = 0 dB |
| 7 | Low Cut | 0-9 | | 0-1 |
| 9 | key | key code | 5 = tap | |
| 10 | rotary knob | 0-5 | | 64 = no turn |
| 11 | effect type | | | 0-7 |
| 12 | effect value | control 0-1 | high bits | low 7 bits |
| 13 | load internal scene | | | 0-6 |
| 14, 15 | upload scene words, apply | number | high bits | low 7 bits |
| 20 | byte of the names | number 0-127 | high 4 bits | low 4 bits |
| 23 | EQ gain in 0.1 dB | channel + 8 × (0 high, 1 mid, 2 low) | high bits | low 7 bits, 0-300 together, 150 = 0 dB |
| 24 | field of the added values | channel 0-7 + 8 × field | high bits | low 7 bits |

Commands 16 to 19, 21 and 22 belonged to earlier versions and do nothing any more. Command 6 deletes the tenths of its band.

Fields for command 24:

| Field | Meaning | Value |
|---|---|---|
| 0 | compressor ratio | tenths, 10-200, 201 = limiter |
| 1 | makeup | 0.1 dB, 0-120 |
| 2 | attack | 0.1 ms, 5-1000 |
| 3 | threshold | 0-50 for 0 to −50 dB |
| 4 | release | ms, 30-2000 |
| 5 | knee | dB + 1, 0 = standard |
| 6 | compressor on | 0-1 |
| 7, 8, 9, 10 | frequency of Low Cut, low, mid, high | Hz, 20-20479, 0 = standard |
| 11 | Q of mid | step 1-80, 0 = standard |
| 12, 16, 20 | frequency of free points 1 to 3 | Hz |
| 13, 17, 21 | point on | 0-1 |
| 14, 18, 22 | gain of the point | 0.1 dB, 0-300, 150 = 0 dB |
| 15, 19, 23 | Q of the point | step 1-80 |
| 24 | gain target, only a note for the website | tenths of a degree in bits 0-11, bit 12 Hi-Z or −26 dB, bit 13 present |

Q steps are 0.2 × 2^((n−1)/12).

## Where the added values are stored

A scene in the mixer has 1,380 bytes. The original firmware uses 868 and fills the other 512 with zeros. Our values go there: 48 bytes for each of the 8 channels and a mark of 4 bytes at the end, 124 bytes are free. If the mark is missing, the whole area counts as empty. The exact layout is at the top of [`src/feld.s`](src/feld.s).

The original firmware clears these 512 bytes at every start and whenever a project is loaded. From version 1.50 on, two of its calls go to our own check instead, which keeps values that carry the mark. Before that, the added values in the internal scenes were lost.
