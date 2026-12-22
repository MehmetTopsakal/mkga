#!/bin/bash
set -eu
cd "$(dirname "$0")/mkga/assets"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
includes=()
for dir in /usr/include/KF5/*/; do includes+=("-I$dir"); done
/usr/lib/qt5/bin/moc "${includes[@]}" part.cpp -o "$tmp/part.moc"
g++ -std=c++17 -shared -fPIC "${includes[@]}" -I"$tmp" part.cpp \
  $(pkg-config --cflags --libs Qt5Widgets Qt5Network) \
  -lKF5TextEditor -lKF5Parts -lKF5CoreAddons -lKF5XmlGui -o "$tmp/katepart.so"
install -m755 "$tmp/katepart.so" katepart.so
