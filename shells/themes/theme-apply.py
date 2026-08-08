#!/usr/bin/env python3
"""Unified color-scheme applier for caelestia, DankMaterialShell and noctalia.

One palette registry -> generates each shell's native theme format and applies
it live to whichever shells are installed/running.

Usage:
    theme-apply.py <theme> [--amoled] [--apply]
    theme-apply.py --list

Themes: oxocarbon, catppuccin-mocha, tokyonight, dracula, monokai, nord, gruvbox
--amoled forces a pure-black (#000000) background with near-black surfaces.
Oxocarbon defaults to amoled already; pass a theme without --amoled for its
normal dark background.
"""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

HOME = Path.home()

# --- palette registry: base colors only, surfaces are derived -----------------
# term = the 16 ANSI terminal colors (0-15)
PALETTES = {
    "oxocarbon": {
        "amoled_default": True,
        "bg": "161616", "fg": "ffffff",
        "primary": "3ddbd9", "secondary": "33b1ff", "tertiary": "ff7eb6",
        "error": "ee5396",
        "term": ["262626","ee5396","42be65","ffe97b","33b1ff","ff7eb6","3ddbd9","dde1e6",
                 "393939","ee5396","42be65","ffe97b","33b1ff","ff7eb6","3ddbd9","ffffff"],
    },
    "catppuccin-mocha": {
        "bg": "1e1e2e", "fg": "cdd6f4",
        "primary": "cba6f7", "secondary": "89b4fa", "tertiary": "f5c2e7",
        "error": "f38ba8",
        "term": ["45475a","f38ba8","a6e3a1","f9e2af","89b4fa","f5c2e7","94e2d5","bac2de",
                 "585b70","f38ba8","a6e3a1","f9e2af","89b4fa","f5c2e7","94e2d5","a6adc8"],
    },
    "tokyonight": {
        "bg": "1a1b26", "fg": "c0caf5",
        "primary": "7aa2f7", "secondary": "bb9af7", "tertiary": "7dcfff",
        "error": "f7768e",
        "term": ["15161e","f7768e","9ece6a","e0af68","7aa2f7","bb9af7","7dcfff","a9b1d6",
                 "414868","f7768e","9ece6a","e0af68","7aa2f7","bb9af7","7dcfff","c0caf5"],
    },
    "dracula": {
        "bg": "282a36", "fg": "f8f8f2",
        "primary": "bd93f9", "secondary": "ff79c6", "tertiary": "8be9fd",
        "error": "ff5555",
        "term": ["21222c","ff5555","50fa7b","f1fa8c","bd93f9","ff79c6","8be9fd","f8f8f2",
                 "6272a4","ff6e6e","69ff94","ffffa5","d6acff","ff92df","a4ffff","ffffff"],
    },
    "monokai": {
        "bg": "272822", "fg": "f8f8f2",
        "primary": "a6e22e", "secondary": "66d9ef", "tertiary": "fd971f",
        "error": "f92672",
        "term": ["272822","f92672","a6e22e","f4bf75","66d9ef","ae81ff","a1efe4","f8f8f2",
                 "75715e","f92672","a6e22e","f4bf75","66d9ef","ae81ff","a1efe4","f9f8f5"],
    },
    "nord": {
        "bg": "2e3440", "fg": "eceff4",
        "primary": "88c0d0", "secondary": "81a1c1", "tertiary": "b48ead",
        "error": "bf616a",
        "term": ["3b4252","bf616a","a3be8c","ebcb8b","81a1c1","b48ead","88c0d0","e5e9f0",
                 "4c566a","bf616a","a3be8c","ebcb8b","81a1c1","b48ead","8fbcbb","eceff4"],
    },
    "gruvbox": {
        "bg": "282828", "fg": "ebdbb2",
        "primary": "fabd2f", "secondary": "83a598", "tertiary": "d3869b",
        "error": "fb4934",
        "term": ["282828","cc241d","98971a","d79921","458588","b16286","689d6a","a89984",
                 "928374","fb4934","b8bb26","fabd2f","83a598","d3869b","8ec07c","ebdbb2"],
    },
}

# ---- color math --------------------------------------------------------------
def h2rgb(h): h=h.lstrip("#"); return tuple(int(h[i:i+2],16) for i in (0,2,4))
def rgb2h(r): return "".join(f"{max(0,min(255,int(round(c)))):02x}" for c in r)
def blend(a, b, t):
    ra, rb = h2rgb(a), h2rgb(b)
    return rgb2h(tuple(ra[i]+(rb[i]-ra[i])*t for i in range(3)))
def lighten(h, t): return blend(h, "ffffff", t)
def darken(h, t):  return blend(h, "000000", t)

def build(theme, amoled):
    p = PALETTES[theme]
    bg = "000000" if amoled else p["bg"]
    fg = p["fg"]
    pr, se, te, er = p["primary"], p["secondary"], p["tertiary"], p["error"]
    term = p["term"]
    if amoled:
        surface = "000000"; sDim="000000"
        cLowest="000000"; cLow="0a0a0a"; cont="0d0d0d"; cHigh="141414"; cHighest="1a1a1a"
        sBright="1a1a1a"; sVar="1a1a1a"; outline="525252"; outlineVar="2a2a2a"
        s0="000000"; s1="0a0a0a"; s2="141414"; mantle="000000"; crust="000000"
    else:
        surface=lighten(bg,0.03); sDim=bg
        cLowest=darken(bg,0.35); cLow=lighten(bg,0.02); cont=lighten(bg,0.045)
        cHigh=lighten(bg,0.075); cHighest=lighten(bg,0.11)
        sBright=lighten(bg,0.13); sVar=lighten(bg,0.11)
        outline=lighten(bg,0.38); outlineVar=lighten(bg,0.16)
        s0=lighten(bg,0.02); s1=lighten(bg,0.045); s2=lighten(bg,0.11)
        mantle=darken(bg,0.2); crust=darken(bg,0.35)
    onAccent = "000000" if amoled else darken(bg,0.15)
    onSurfaceVar = blend(fg, bg, 0.25)
    return dict(bg=bg, fg=fg, primary=pr, secondary=se, tertiary=te, error=er, term=term,
        surface=surface, sDim=sDim, cLowest=cLowest, cLow=cLow, cont=cont, cHigh=cHigh,
        cHighest=cHighest, sBright=sBright, sVar=sVar, outline=outline, outlineVar=outlineVar,
        s0=s0, s1=s1, s2=s2, mantle=mantle, crust=crust, onAccent=onAccent, onSurfaceVar=onSurfaceVar)

# ---- per-shell generators ----------------------------------------------------
def caelestia_colours(c):
    """Full colour dict matching caelestia scheme.json format (upper-case hex, no #)."""
    U = lambda x: x.upper()
    t = [U(x) for x in c["term"]]
    d = {
        "primary_paletteKeyColor": U(c["primary"]), "secondary_paletteKeyColor": U(c["secondary"]),
        "tertiary_paletteKeyColor": U(c["tertiary"]), "neutral_paletteKeyColor": "262626",
        "neutral_variant_paletteKeyColor": "393939",
        "background": U(c["bg"]), "onBackground": U(c["fg"]),
        "surface": U(c["surface"]), "surfaceDim": U(c["sDim"]), "surfaceBright": U(c["sBright"]),
        "surfaceContainerLowest": U(c["cLowest"]), "surfaceContainerLow": U(c["cLow"]),
        "surfaceContainer": U(c["cont"]), "surfaceContainerHigh": U(c["cHigh"]),
        "surfaceContainerHighest": U(c["cHighest"]), "onSurface": U(c["fg"]),
        "surfaceVariant": U(c["sVar"]), "onSurfaceVariant": U(c["onSurfaceVar"]),
        "inverseSurface": U(c["fg"]), "inverseOnSurface": U(c["bg"]),
        "outline": U(c["outline"]), "outlineVariant": U(c["outlineVar"]),
        "shadow": "000000", "scrim": "000000", "surfaceTint": U(c["primary"]),
        "primary": U(c["primary"]), "onPrimary": U(c["onAccent"]),
        "primaryContainer": blend(c["primary"],c["bg"],0.7).upper(), "onPrimaryContainer": U(c["primary"]),
        "inversePrimary": blend(c["primary"],c["bg"],0.7).upper(),
        "secondary": U(c["secondary"]), "onSecondary": U(c["onAccent"]),
        "secondaryContainer": blend(c["secondary"],c["bg"],0.7).upper(), "onSecondaryContainer": U(c["secondary"]),
        "tertiary": U(c["tertiary"]), "onTertiary": U(c["onAccent"]),
        "tertiaryContainer": blend(c["tertiary"],c["bg"],0.7).upper(), "onTertiaryContainer": U(c["tertiary"]),
        "error": U(c["error"]), "onError": U(c["onAccent"]),
        "errorContainer": blend(c["error"],c["bg"],0.7).upper(), "onErrorContainer": U(c["error"]),
        "primaryFixed": U(c["primary"]), "primaryFixedDim": darken(c["primary"],0.15).upper(),
        "onPrimaryFixed": U(c["onAccent"]), "onPrimaryFixedVariant": blend(c["primary"],c["bg"],0.7).upper(),
        "secondaryFixed": U(c["secondary"]), "secondaryFixedDim": darken(c["secondary"],0.15).upper(),
        "onSecondaryFixed": U(c["onAccent"]), "onSecondaryFixedVariant": blend(c["secondary"],c["bg"],0.7).upper(),
        "tertiaryFixed": U(c["tertiary"]), "tertiaryFixedDim": darken(c["tertiary"],0.15).upper(),
        "onTertiaryFixed": U(c["onAccent"]), "onTertiaryFixedVariant": blend(c["tertiary"],c["bg"],0.7).upper(),
    }
    for i in range(16): d[f"term{i}"] = t[i]
    d.update({
        "rosewater": t[3], "flamingo": t[5], "pink": t[5], "mauve": U(c["primary"]),
        "red": U(c["error"]), "maroon": t[1], "peach": t[3], "yellow": t[3], "green": t[2],
        "teal": t[6], "sky": t[4], "sapphire": t[4], "blue": U(c["secondary"]), "lavender": t[5],
        "klink": t[4], "klinkSelection": t[4], "kvisited": t[5], "kvisitedSelection": t[5],
        "knegative": U(c["error"]), "knegativeSelection": U(c["error"]), "kneutral": t[3],
        "kneutralSelection": t[3], "kpositive": t[2], "kpositiveSelection": t[2],
        "text": U(c["fg"]), "subtext1": U(c["onSurfaceVar"]), "subtext0": blend(c["fg"],c["bg"],0.4).upper(),
        "overlay2": blend(c["fg"],c["bg"],0.55).upper(), "overlay1": blend(c["fg"],c["bg"],0.65).upper(),
        "overlay0": U(c["outline"]), "surface2": U(c["s2"]), "surface1": U(c["s1"]), "surface0": U(c["s0"]),
        "base": U(c["bg"]), "mantle": U(c["mantle"]), "crust": U(c["crust"]),
        "success": t[2], "onSuccess": U(c["onAccent"]),
        "successContainer": blend(t[2],c["bg"],0.7).upper(), "onSuccessContainer": t[2],
    })
    return d

def apply_caelestia(c, theme, amoled):
    state = HOME/".local/state/caelestia/scheme.json"
    if not state.parent.exists(): return "not installed"
    cols = caelestia_colours(c)
    doc = {"name": theme, "flavour": "amoled" if amoled else "default",
           "mode": "dark", "variant": "tonalspot", "colours": cols}
    state.write_text(json.dumps(doc))
    return "written (hot-reloads)"

def dms_theme(c):
    H = lambda x: "#"+x
    return {"name":"Oxo","primary":H(c["primary"]),"primaryText":H(c["onAccent"]),
        "primaryContainer":H(blend(c["primary"],c["bg"],0.7)),"secondary":H(c["secondary"]),
        "surfaceTint":H(c["primary"]),"surface":H(c["surface"]),"surfaceText":H(c["fg"]),
        "surfaceVariant":H(c["sVar"]),"surfaceVariantText":H(c["onSurfaceVar"]),
        "surfaceContainer":H(c["cont"]),"surfaceContainerHigh":H(c["cHigh"]),
        "surfaceContainerHighest":H(c["cHighest"]),"surfaceContainerLowest":H(c["cLowest"]),
        "surfaceContainerLow":H(c["cLow"]),"background":H(c["bg"]),"backgroundText":H(c["fg"]),
        "outline":H(c["outline"]),"error":H(c["error"]),"warning":H(c["term"][3]),"info":H(c["secondary"])}

def apply_dms(c):
    cfg = HOME/".config/DankMaterialShell"
    if not cfg.exists(): return "not installed"
    tf = cfg/"themes"; tf.mkdir(exist_ok=True)
    path = tf/"current.json"
    path.write_text(json.dumps(dms_theme(c), indent=2))
    # apply live if dms is running
    def ipc(*a):
        subprocess.run(["dms","ipc","call","settings","set",*a],
                       capture_output=True, text=True)
    ipc("customThemeFile", str(path))
    ipc("currentThemeName", "custom")
    ipc("currentThemeCategory", "custom")
    return f"written -> {path}"

def apply_noctalia(c):
    cfg = HOME/".config/noctalia"
    pal = cfg/"palettes"
    pal.mkdir(parents=True, exist_ok=True)
    H = lambda x: "#"+x
    doc = {"dark": {
        "mPrimary":H(c["primary"]),"mOnPrimary":H(c["onAccent"]),
        "mSecondary":H(c["secondary"]),"mOnSecondary":H(c["onAccent"]),
        "mTertiary":H(c["tertiary"]),"mOnTertiary":H(c["onAccent"]),
        "mError":H(c["error"]),"mOnError":H(c["onAccent"]),
        "mSurface":H(c["surface"]),"mOnSurface":H(c["fg"]),
        "mSurfaceVariant":H(c["sVar"]),"mOnSurfaceVariant":H(c["onSurfaceVar"]),
        "mOutline":H(c["outline"]),"mShadow":"#000000",
        "mHover":H(c["cHigh"]),"mOnHover":H(c["fg"]),
        "terminal":{"background":H(c["bg"]),"foreground":H(c["fg"]),"cursor":H(c["fg"]),
                    "selection":H(c["s2"]),**{f"color{i}":H(c["term"][i]) for i in range(16)}}}}
    (pal/"Oxo.json").write_text(json.dumps(doc, indent=2))
    # point config.toml at it
    toml = cfg/"config.toml"
    lines = toml.read_text().splitlines() if toml.exists() else []
    # crude [theme] source/custom_palette upsert
    out, in_theme, set_src, set_pal = [], False, False, False
    for ln in lines:
        s = ln.strip()
        if s.startswith("[") :
            if in_theme and not set_src: out.append('source = "custom"'); set_src=True
            if in_theme and not set_pal: out.append('custom_palette = "Oxo"'); set_pal=True
            in_theme = (s == "[theme]")
        if in_theme and s.startswith("source"): ln='source = "custom"'; set_src=True
        if in_theme and s.startswith("custom_palette"): ln='custom_palette = "Oxo"'; set_pal=True
        out.append(ln)
    if not any(l.strip()=="[theme]" for l in out):
        out += ["[theme]", 'source = "custom"', 'custom_palette = "Oxo"']
    elif in_theme:
        if not set_src: out.append('source = "custom"')
        if not set_pal: out.append('custom_palette = "Oxo"')
    toml.write_text("\n".join(out)+"\n")
    # apply live via noctalia's own API if it's running
    if shutil.which("noctalia"):
        subprocess.run(["noctalia","msg","color-scheme-set","custom","Oxo"], capture_output=True, text=True)
        subprocess.run(["noctalia","msg","config-reload"], capture_output=True, text=True)
        return "written + msg color-scheme-set"
    return "written (not installed)"

def apply_ghostty(c):
    """Write a ghostty theme file; config points at 'current.conf'."""
    tdir = HOME/".config/ghostty/themes"
    if not tdir.exists(): return "not installed"
    H = lambda x: "#"+x
    lines = [f"palette = {i}={H(c['term'][i])}" for i in range(16)]
    lines += [f"background={H(c['bg'])}", f"foreground={H(c['fg'])}",
              f"cursor-color={H(c['fg'])}", "selection-foreground=#000000",
              f"selection-background={H(c['s2'])}"]
    (tdir/"current.conf").write_text("\n".join(lines)+"\n")
    # SIGUSR2 makes running ghostty re-read its config and repaint (no windows closed)
    r = subprocess.run(["pkill", "-USR2", "ghostty"], capture_output=True)
    return "written + reloaded" if r.returncode == 0 else "written (no running ghostty)"

def apply_wofi(c):
    """Write wofi GTK stylesheet (SUPER+R launcher). Read fresh each launch."""
    cfg = HOME/".config/wofi"
    cfg.mkdir(parents=True, exist_ok=True)
    H = lambda x: "#"+x
    if not (cfg/"config").exists():
        (cfg/"config").write_text("show=drun\nwidth=500\nlines=8\nprompt=Search\n"
                                  "insensitive=true\nallow_images=false\n")
    css = f"""* {{ font-family: "JetBrainsMono Nerd Font"; font-size: 13px; }}
window {{ background-color: {H(c['bg'])}; border: 2px solid {H(c['primary'])}; border-radius: 12px; }}
#outer-box {{ padding: 12px; }}
#input {{ background-color: {H(c['cont'])}; color: {H(c['fg'])}; border: none; border-radius: 8px; padding: 10px; margin-bottom: 10px; }}
#scroll {{ margin: 0; }}
#inner-box {{ }}
#entry {{ padding: 8px; border-radius: 8px; }}
#entry:selected {{ background-color: {H(c['primary'])}; }}
#entry:selected #text {{ color: {H(c['onAccent'])}; }}
#text {{ color: {H(c['fg'])}; }}
"""
    (cfg/"style.css").write_text(css)
    return "written (themed on next SUPER+R)"

def apply_rofi(c):
    """Write rofi color import (wifi/bluetooth menus). Read fresh each launch."""
    cfg = HOME/".config/rofi"
    if not cfg.exists(): return "not installed"
    H = lambda x: "#"+x
    rasi = ("* {\n"
            f"    bg:     {H(c['bg'])};\n"
            f"    bg-alt: {H(c['cont'])};\n"
            f"    fg:     {H(c['fg'])};\n"
            f"    accent: {H(c['primary'])};\n"
            "}\n")
    (cfg/"colors.rasi").write_text(rasi)
    return "written (themed on next launch)"

def main():
    args = sys.argv[1:]
    if not args or args[0]=="--list":
        print("Themes:", ", ".join(PALETTES))
        print("Usage: theme-apply.py <theme> [--amoled]")
        return
    theme = args[0]
    if theme not in PALETTES:
        print(f"unknown theme '{theme}'. Available: {', '.join(PALETTES)}"); sys.exit(1)
    amoled = "--amoled" in args or PALETTES[theme].get("amoled_default", False)
    c = build(theme, amoled)
    print(f"theme={theme} amoled={amoled}")
    print("  caelestia:", apply_caelestia(c, theme, amoled))
    print("  dms:      ", apply_dms(c))
    print("  noctalia: ", apply_noctalia(c))
    print("  ghostty:  ", apply_ghostty(c))
    print("  wofi:     ", apply_wofi(c))
    print("  rofi:     ", apply_rofi(c))
    # remember current selection so shell-switch can re-apply on shell start
    sel = HOME/"configs/shells/themes/.current"
    sel.write_text(f"{theme} {'amoled' if amoled else 'dark'}\n")

if __name__ == "__main__":
    main()
