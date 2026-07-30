#!/usr/bin/env bash
# Switch between Quickshell-based desktop shells cleanly: stops whatever is
# running, then starts the requested one and re-applies the saved color theme.
# Usage: shell-switch.sh <caelestia|dms|noctalia|stop|list>
set -uo pipefail

THEMES_DIR="$HOME/configs/shells/themes"

stop_all() {
    caelestia shell -k         >/dev/null 2>&1 || true
    pkill -f "qs -c caelestia"  >/dev/null 2>&1 || true
    dms kill                   >/dev/null 2>&1 || true
    pkill -f "quickshell/dms"   >/dev/null 2>&1 || true
    pkill -x noctalia           >/dev/null 2>&1 || true
    pkill -x noctalia-shell     >/dev/null 2>&1 || true
    sleep 1
}

# Re-apply the last selected theme (default: oxocarbon amoled) to the now-running shell.
apply_theme() {
    sleep 3   # let the shell come up and create its config
    local sel="$THEMES_DIR/.current" name="oxocarbon" mode="amoled"
    [[ -f "$sel" ]] && read -r name mode < "$sel"
    if [[ "$mode" == "amoled" ]]; then
        python3 "$THEMES_DIR/theme-apply.py" "$name" --amoled >/dev/null 2>&1 || true
    else
        python3 "$THEMES_DIR/theme-apply.py" "$name" >/dev/null 2>&1 || true
    fi
}

case "${1:-}" in
    caelestia)
        stop_all
        setsid caelestia shell -d >/dev/null 2>&1 < /dev/null &
        disown
        apply_theme
        echo "Started caelestia"
        ;;
    dms)
        stop_all
        setsid dms run >/dev/null 2>&1 < /dev/null &
        disown
        apply_theme
        echo "Started DankMaterialShell"
        ;;
    noctalia)
        stop_all
        if ! command -v noctalia >/dev/null 2>&1; then
            echo "noctalia is not installed yet (build it first)"; exit 1
        fi
        setsid noctalia >/dev/null 2>&1 < /dev/null &
        disown
        apply_theme
        echo "Started noctalia"
        ;;
    stop)
        stop_all
        echo "Stopped all shells"
        ;;
    list|ls)
        # what is running right now?
        running="none"
        pgrep -f "qs -c caelestia" >/dev/null 2>&1 && running="caelestia"
        pgrep -f "quickshell/dms"  >/dev/null 2>&1 && running="dms"
        pgrep -x noctalia          >/dev/null 2>&1 && running="noctalia"
        pgrep -x noctalia-shell    >/dev/null 2>&1 && running="noctalia"
        # current theme
        theme="(none set)"
        [[ -f "$THEMES_DIR/.current" ]] && theme="$(cat "$THEMES_DIR/.current")"

        echo "Shells:"
        for s in caelestia dms noctalia; do
            case "$s" in
                caelestia) cmd="caelestia" ;;
                dms)       cmd="dms" ;;
                noctalia)  cmd="noctalia" ;;
            esac
            if command -v "$cmd" >/dev/null 2>&1; then inst="installed"; else inst="not installed"; fi
            if [[ "$running" == "$s" ]]; then mark="* running"; else mark="  "; fi
            printf "  %-10s %-14s %s\n" "$s" "$inst" "$mark"
        done
        echo
        echo "Active shell: $running"
        echo "Current theme: $theme"
        echo
        echo "Available themes: $(python3 "$THEMES_DIR/theme-apply.py" --list 2>/dev/null | sed -n 's/^Themes: //p')"
        ;;
    *)
        echo "Usage: $0 <caelestia|dms|noctalia|stop|list>"
        exit 1
        ;;
esac
