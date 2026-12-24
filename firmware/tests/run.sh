#!/bin/bash
# Runs all simulator tests one after the other. Takes a while.
set -euo pipefail
cd "$(dirname "$0")"
[ -f work/listing.pkl ] || { echo "Run prepare.py first."; exit 1; }
for t in "${@:-t1 usb cmp t3 t5 ktest ptest t7 t8 t9 t10}"; do for n in $t; do echo "== $n"; python3 "$n.py" > "work/$n.log" 2>&1 || { tail -20 "work/$n.log"; exit 1; }; tail -2 "work/$n.log"; done; done
