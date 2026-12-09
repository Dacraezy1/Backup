#!/bin/bash
# ══════════════════════════════════════════════════════════════
#  Screenshot Helper — Gruvbox Material Dark
# ══════════════════════════════════════════════════════════════

select_region() {
    # slurp: dimmed bg_dim backdrop, amber border, transparent fill
    slurp -d -b "#1b1b1bb0" -c "#e78a4eff" -s "#00000000" -w 2
}

case "${1:-clip}" in
    clip|select)
        geom=$(select_region) || exit 0
        [ -z "$geom" ] && exit 0
        if grim -g "$geom" - | wl-copy -t image/png; then
            notify-send -a Screenshot "Screenshot" "Selection copied to clipboard"
        fi
        ;;
    full)
        if grim - | wl-copy -t image/png; then
            notify-send -a Screenshot "Fullscreen Screenshot" "Copied to clipboard"
        fi
        ;;
    save)
        dir="$HOME/Pictures/Screenshots"
        mkdir -p "$dir"
        file="$dir/Screenshot_$(date +%Y%m%d_%H%M%S).png"
        geom=$(select_region) || exit 0
        [ -z "$geom" ] && exit 0
        if grim -g "$geom" "$file"; then
            wl-copy -t image/png < "$file"
            notify-send -a Screenshot -i "$file" "Area Screenshot" "Saved to $(basename "$file")\nCopied to clipboard"
        fi
        ;;
esac
