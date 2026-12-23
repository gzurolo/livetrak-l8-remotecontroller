#!/bin/sh
# EXPERIMENTAL, never tried on a real mixer. Starts the remote on Linux. Stop it with Ctrl+C.
cd "$(dirname "$0")" || exit 1
command -v node >/dev/null || { echo "Node.js was not found. Install it from https://nodejs.org or with your package manager."; exit 1; }
if [ ! -x l8usb-linux ] || [ -n "$(find l8usb-linux.c -newer l8usb-linux)" ]; then
  command -v cc >/dev/null || { echo "No C compiler found. On Debian or Ubuntu: sudo apt install build-essential"; exit 1; }
  cc -O2 -Wall -o l8usb-linux l8usb-linux.c || exit 1
fi
# The spectrum in the EQ view needs the ALSA headers. Without them everything else still works.
if [ ! -x l8ton-linux ] || [ -n "$(find l8ton-linux.c -newer l8ton-linux)" ]; then
  rm -f l8ton-linux
  cc -O2 -Wall -o l8ton-linux l8ton-linux.c -lasound -lm 2>build-spectrum.log && rm -f build-spectrum.log ||
    echo "No live spectrum: l8ton-linux.c could not be compiled, see build-spectrum.log. On Debian or Ubuntu: sudo apt install libasound2-dev"
fi
# Relative paths on purpose: the server splits these at spaces
export L8_HELFER=./l8usb-linux L8_TON=./l8ton-linux
if [ -n "$DISPLAY$WAYLAND_DISPLAY" ] && command -v xdg-open >/dev/null; then
  (sleep 2; xdg-open "http://localhost:${L8_PORT:-8088}" >/dev/null 2>&1) &
fi
# Keep the computer from going idle, where systemd offers that
if systemd-inhibit --what=idle true >/dev/null 2>&1; then
  exec systemd-inhibit --what=idle --who="L-8 remote" --why="Remote control is running" node ../server.mjs
fi
exec node ../server.mjs
