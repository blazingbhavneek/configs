#!/usr/bin/env bash
# One-shot build+install of noctalia (native C++ Wayland shell, built from source).
# Run once: ~/configs/shells/build-noctalia.sh   (will prompt for sudo)
set -euo pipefail

SRC="$HOME/.local/src/noctalia"

echo ">> Installing build dependencies (sudo)..."
sudo pacman -S --needed --noconfirm \
  meson gcc just wayland wayland-protocols \
  libglvnd freetype2 fontconfig cairo pango harfbuzz \
  libxkbcommon glib2 libsecret libsodium \
  sdbus-cpp libpipewire wireplumber polkit \
  pam curl libwebp libjxl librsvg libqalculate libxml2 \
  md4c tomlplusplus nlohmann-json stb jemalloc git

echo ">> Cloning / updating source..."
if [[ -d "$SRC/.git" ]]; then
    git -C "$SRC" pull --ff-only
else
    mkdir -p "$(dirname "$SRC")"
    git clone https://github.com/noctalia-dev/noctalia "$SRC"
fi

cd "$SRC"
echo ">> Configuring release build..."
just configure release
echo ">> Building (this takes a few minutes)..."
just build release
echo ">> Installing (sudo)..."
sudo just install release

echo
echo "Done. noctalia installed. Try it with:  shell-switch noctalia"
