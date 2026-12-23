#!/bin/zsh -il
# Double-click starts the remote and keeps the Mac awake while this window is open.
cd "${0:A:h}" || exit 1
command -v node >/dev/null || { echo "Node.js was not found. Install it from https://nodejs.org"; read -k1; exit 1; }
command -v clang >/dev/null && xcode-select -p >/dev/null 2>&1 || { echo "Apple's command line tools are missing. Run: xcode-select --install"; read -k1; exit 1; }
[[ -x l8usb && l8usb -nt l8usb.c ]] || clang -O2 -o l8usb l8usb.c -framework IOKit -framework CoreFoundation || { read -k1; exit 1; }
[[ -x l8ton && l8ton -nt l8ton.m ]] || clang -O2 -fobjc-arc -o l8ton l8ton.m -framework AVFoundation -framework CoreAudio -framework Accelerate -framework Foundation || echo "The spectrum in the EQ view will not work, everything else will."
(sleep 1.5; open "http://localhost:8088") &
exec caffeinate -i node server.mjs
