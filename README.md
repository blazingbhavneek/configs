# configs

Personal Linux rice — Hyprland + a switchable Quickshell-based desktop shell
(caelestia / DankMaterialShell / noctalia) + Ghostty + GTK/GNOME + VS Code
(+ WezTerm). Live `~/.config` files are **symlinks into this repo**, so editing a
config *is* editing the repo.

## Layout

```
hypr/hyprland.lua                 # Hyprland (Lua config; there is no hyprland.conf)
shells/shell-switch.sh            # switch between caelestia/dms/noctalia
shells/bar-toggle.sh              # SUPER+B, works across all three shells
shells/theme-set                  # apply a color palette to whichever shell is running
shells/themes/theme-apply.py
ghostty/{config,themes/oxocarbon.conf}
gtk-3.0/settings.ini
gtk-4.0/settings.ini
xsettingsd/xsettingsd.conf
nwg-look/config
code/{settings.json,keybindings.json}      # VS Code
code-oss/{settings.json,extensions.txt}    # Code - OSS
gnome/dconf.ini                            # GNOME settings (dconf dump)
wezterm/wezterm.lua
install.sh                                 # symlink everything on a new machine
```

## New machine

```bash
git clone https://github.com/blazingbhavneek/configs.git ~/configs
cd ~/configs && ./install.sh
```

`install.sh` symlinks every config into place (backing up any existing real file
to `*.pre-configs.bak`), loads `gnome/dconf.ini`, and installs the VS Code
extensions.

## Day-to-day

Edit configs normally — they're symlinked, so changes land in the repo:

```bash
git -C ~/configs add -A && git -C ~/configs commit -m "tweak waybar" && git -C ~/configs push
```

Re-export state that isn't a plain file, after changing it:

```bash
dconf dump /org/gnome/ > ~/configs/gnome/dconf.ini
code-oss --list-extensions > ~/configs/code-oss/extensions.txt
```

## Not tracked (install separately)

- **Apps:** hyprland, ghostty, nwg-look
- **Shell (pick one):** DankMaterialShell (`dnf install DankMaterialShell` on
  Fedora), caelestia-shell + caelestia-cli (AUR on Arch), noctalia
  (`shells/build-noctalia.sh`, source build — script assumes pacman, adapt for
  non-Arch). Default is DMS; switch anytime with `shell-switch <name>`.
- **`adw-gtk3`** theme — `gtk-4.0/gtk.css`, `gtk-dark.css`, and `assets` are
  symlinks into `/usr/share/themes/adw-gtk3-dark` and regenerate on install
  (run nwg-look → Apply). GTK theme name: `adw-gtk3-dark`.
- **Theme:** Ghostty / VS Code / GNOME all use **oxocarbon**.
- **usage:** `shell-switch <caelestia|dms|noctalia>` picks a shell,
  `theme-set <name> [--amoled]` recolors whichever is running,
  SUPER+B toggles the bar, SUPER+R opens the launcher.
