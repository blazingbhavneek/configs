#!/usr/bin/env bash
# Symlink these configs into place on a new machine, then restore GNOME
# settings and VS Code extensions. Run from the repo root: ./install.sh
set -euo pipefail
REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# repo-relative path  =>  live path
declare -A MAP=(
  ["hypr/hyprland.lua"]="$HOME/.config/hypr/hyprland.lua"
  ["rofi/config.rasi"]="$HOME/.config/rofi/config.rasi"
  ["ghostty/config"]="$HOME/.config/ghostty/config"
  ["ghostty/themes/oxocarbon.conf"]="$HOME/.config/ghostty/themes/oxocarbon.conf"
  ["gtk-3.0/settings.ini"]="$HOME/.config/gtk-3.0/settings.ini"
  ["gtk-4.0/settings.ini"]="$HOME/.config/gtk-4.0/settings.ini"
  ["xsettingsd/xsettingsd.conf"]="$HOME/.config/xsettingsd/xsettingsd.conf"
  ["nwg-look/config"]="$HOME/.config/nwg-look/config"
  ["caelestia/shell.json"]="$HOME/.config/caelestia/shell.json"
  ["code-oss/settings.json"]="$HOME/.config/Code - OSS/User/settings.json"
  ["code/settings.json"]="$HOME/.config/Code/User/settings.json"
  ["code/keybindings.json"]="$HOME/.config/Code/User/keybindings.json"
)

for rel in "${!MAP[@]}"; do
  live="${MAP[$rel]}"
  mkdir -p "$(dirname "$live")"
  [[ -e "$live" && ! -L "$live" ]] && mv "$live" "$live.pre-configs.bak"
  ln -sfn "$REPO/$rel" "$live"
  echo "  linked ~/${live#$HOME/}"
done

echo ">> Linking shell helpers to ~/.local/bin"
mkdir -p "$HOME/.local/bin"
ln -sfn "$REPO/shells/shell-switch.sh" "$HOME/.local/bin/shell-switch"
ln -sfn "$REPO/shells/bar-toggle.sh"   "$HOME/.local/bin/bar-toggle"
ln -sfn "$REPO/shells/theme-set"       "$HOME/.local/bin/theme-set"
echo "  ok"

echo ">> Restoring GNOME settings"
dconf load /org/gnome/ < "$REPO/gnome/dconf.ini" && echo "  ok" || echo "  (skipped)"

echo ">> Installing VS Code extensions"
if command -v code-oss >/dev/null; then
  while read -r e; do [[ -n "$e" ]] && code-oss --install-extension "$e"; done < "$REPO/code-oss/extensions.txt"
fi

cat <<'EOF'

Done. Install these separately (not tracked here):
  apps:   hyprland rofi ghostty nwg-look blueman
  shells: caelestia-shell caelestia-cli (AUR), dms-shell (extra), noctalia (source build)
  theme:  adw-gtk3   (recreates gtk-4.0/gtk.css + assets; theme name adw-gtk3-dark)
          then run nwg-look and click Apply.
  usage:  shell-switch <caelestia|dms|noctalia>   # pick a shell
          theme-set <oxocarbon|catppuccin-mocha|tokyonight|dracula|monokai|nord|gruvbox> [--amoled]
          SUPER+B toggles the active shell's bar
EOF
