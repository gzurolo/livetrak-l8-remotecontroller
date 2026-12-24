#!/bin/bash
# Builds our own code and writes ../patch-1.49.json. No file from Zoom is needed for this.
# Needs GNU Binutils 2.45 for the target tic6x-elf (see ../README.md).
# TIC6X = prefix of the tools, for example TIC6X=/opt/tic6x/bin/tic6x-elf-
set -euo pipefail
cd "$(dirname "$0")"
T="${TIC6X:-tic6x-elf-}"; AS="${TIC6X_AS:-${T}as}"; LD="${TIC6X_LD:-${T}ld}"; OBJCOPY="${TIC6X_OBJCOPY:-${T}objcopy}"; OBJDUMP="${TIC6X_OBJDUMP:-${T}objdump}"
mkdir -p build
python3 komp.py        # writes komp.s (compressor)
python3 peq.py         # writes peq.s (free EQ points)
"$AS" -march=c674x -mlittle-endian h.s -o build/h.o
"$LD" -T h.ld -T symbols.ld -e _start build/h.o -o build/h.elf
"$OBJDUMP" -d build/h.elf > build/h.dis
"$OBJDUMP" -t build/h.elf > build/h.sym
for s in text tab lc taste efx sprung wort anw mess haken bruecke kstell kstell2 schutz kwert kdaten komp kein kzeit neu text2 peq psetz pzwei pdrei pvier pdaten prec fein fein2 fein4 feind; do
  "$OBJCOPY" -O binary -j .$s build/h.elf build/$s.bin
done
python3 make_patch.py
