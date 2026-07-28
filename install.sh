#!/usr/bin/env bash
# Symlink these configs into place on a new machine, then restore GNOME
# settings and VS Code extensions. Run from the repo root: ./install.sh
set -euo pipefail
REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# repo-relative path  =>  live path
declare -A MAP=(
  ["hypr/hyprland.lua"]="$HOME/.config/hypr/hyprland.lua"
  ["waybar/config.jsonc"]="$HOME/.config/waybar/config.jsonc"
  ["waybar/modules.json"]="$HOME/.config/waybar/modules.json"
  ["waybar/style.css"]="$HOME/.config/waybar/style.css"
  ["rofi/config.rasi"]="$HOME/.config/rofi/config.rasi"
  ["ghostty/config"]="$HOME/.config/ghostty/config"
  ["ghostty/themes/oxocarbon.conf"]="$HOME/.config/ghostty/themes/oxocarbon.conf"
  ["gtk-3.0/settings.ini"]="$HOME/.config/gtk-3.0/settings.ini"
  ["gtk-4.0/settings.ini"]="$HOME/.config/gtk-4.0/settings.ini"
  ["xsettingsd/xsettingsd.conf"]="$HOME/.config/xsettingsd/xsettingsd.conf"
  ["nwg-look/config"]="$HOME/.config/nwg-look/config"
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

echo ">> Restoring GNOME settings"
dconf load /org/gnome/ < "$REPO/gnome/dconf.ini" && echo "  ok" || echo "  (skipped)"

echo ">> Installing VS Code extensions"
if command -v code-oss >/dev/null; then
  while read -r e; do [[ -n "$e" ]] && code-oss --install-extension "$e"; done < "$REPO/code-oss/extensions.txt"
fi

cat <<'EOF'

Done. Install these separately (not tracked here):
  apps:  hyprland waybar rofi ghostty nwg-look
  theme: adw-gtk3   (recreates gtk-4.0/gtk.css + assets; theme name adw-gtk3-dark)
         then run nwg-look and click Apply.
EOF
