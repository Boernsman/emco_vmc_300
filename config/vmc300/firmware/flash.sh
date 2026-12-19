#!/bin/sh
# Flash the 7i77 bitfile into the Mesa 7i92T and verify. Usage: ./flash.sh <bitfile.bin> [ip]
set -e
BIT="$1"; IP="${2:-10.10.10.10}"
[ -f "$BIT" ] || { echo "usage: $0 <7i92t 7i77 bitfile> [ip]"; exit 1; }
command -v mesaflash >/dev/null || { echo "mesaflash not installed"; exit 1; }
echo "mesaflash $(mesaflash --version 2>&1 | head -1)  (need >= 3.5)"
mesaflash --device 7i92t --addr "$IP" --readhmid | head -20
printf "Write %s to 7i92T at %s? [y/N] " "$BIT" "$IP"; read a; [ "$a" = y ] || exit 1
mesaflash --device 7i92t --addr "$IP" --write "$BIT"
mesaflash --device 7i92t --addr "$IP" --reload
sleep 2
mesaflash --device 7i92t --addr "$IP" --readhmid
