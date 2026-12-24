# Firmware

How to back up your mixer, build and flash is described in the [main README](../README.md#installation). This page is for people who want to look inside.

## What the build tool does

[`l8patch.py`](l8patch.py) needs only Python 3. It takes the flash dump of your own mixer and:

1. checks that the whole dump matches the one tested version (SHA-256, no override)
2. takes the main program out of it and applies [`patch-1.49.json`](patch-1.49.json)
3. checks that both results are exactly the files that were tested, and only then writes them

The patch contains 11,392 bytes of our own code and data with the addresses where they go, the new targets of three jumps, five table entries and the version number. It contains nothing copied from the original program. The code sits in routines of the original program that are never called, and in padding. The boot part is never changed and never written.

## Files

| File | Content |
|---|---|
| `src/h.s` | USB commands, their execution in the main task, scene upload, timing |
| `src/komp.py` | generates `komp.s`: compressor and overload protection |
| `src/plan.py`, `src/schleife.json`, `src/peq.py` | schedule the inner loop and generate `peq.s`: free EQ points |
| `src/neu.s` | EQ frequencies, Low Cut, compressor values in scenes |
| `src/acht.s` | version 1.48: free EQ points, knee, names |
| `src/fein.s` | version 1.49: fine values for EQ and compressor |
| `src/symbols.ld` | addresses in the original program that our code calls, names are ours |
| `src/make_patch.py` | turns the built code into `patch-1.49.json` |
| `tests/` | simulator and tests |

Labels are German. The most frequent ones: `platz` slot, `kanal` channel, `wert` value, `lesen` read, `senden` send, `ablehnen` reject, `fertig` done, `naechster` next, `sprung` jump table, `grenzen` limits, `ablage` buffer, `szene` scene, `leerlauf` idle, `haken` hook, `bruecke` bridge, `schutz` protection, `kstelle` set compressor, `punkt` point, `guete` Q, `worte` extra values.

## Building the patch from source

You need GNU Binutils with the target `tic6x-elf`. Version 2.45 was used:

```bash
./configure --target=tic6x-elf --disable-nls --disable-gdb && make
```

Then, with the prefix of your tools:

```bash
TIC6X=/opt/tic6x/bin/tic6x-elf- ./src/build.sh
```

This needs no file from Zoom and writes the same `patch-1.49.json` again. If you change the code, `l8patch.py` will refuse the result because it only accepts the tested file. That is intended. Whoever changes the checks should know how to recover a mixer.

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
| 16 | compressor | channel 0-7 | 0 on, 1 threshold, 2 ratio, 3 makeup, 4 attack, 5 release | step |
| 18 | EQ frequency | channel 0-7 | 0 Low Cut, 1 low, 2 mid, 3 high, 4 Q of mid | step, 0 = standard |
| 19 | free EQ point | channel 0-7 | 4 × point + (0 on, 1 frequency, 2 gain, 3 Q) | step |
| 20 | byte of the names | number 0-127 | high 4 bits | low 4 bits |
| 21 | knee | channel 0-7 | | 0-12 dB |
| 22 | EQ frequency in Hz | channel + 8 × (0 Low Cut, 1 low, 2 mid, 3 high, 4-6 free point) | high bits | low 7 bits, 20-20479 together |
| 23 | EQ gain in 0.1 dB | channel + 8 × (0 high, 1 mid, 2 low, 3-5 free point) | high bits | low 7 bits, 0-300 together, 150 = 0 dB |
| 24 | compressor, fine | channel + 8 × (2 ratio, 3 makeup, 4 attack, 5 release) | step | fine value |

Frequency steps are 20 Hz × 2^((n−1)/12), Q steps 0.2 × 2^((n−1)/12). The coarse commands 6, 16, 18 and 19 delete the fine value that belongs to them.
