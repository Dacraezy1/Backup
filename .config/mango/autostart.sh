#!/bin/bash
# ══════════════════════════════════════════════════════════════
#  MangoWM Autostart — Gruvbox Material Dark
# ══════════════════════════════════════════════════════════════

# 1. Update Activation Environment
systemctl --user import-environment WAYLAND_DISPLAY XDG_CURRENT_DESKTOP MANGO_INSTANCE_SIGNATURE &
dbus-update-activation-environment --systemd WAYLAND_DISPLAY XDG_CURRENT_DESKTOP=mango &

# 2. XDG Portals (file picker + screencast)
systemctl --user restart xdg-desktop-portal &
/usr/lib/xdg-desktop-portal-wlr >/dev/null 2>&1 &
/usr/lib/xdg-desktop-portal-gtk >/dev/null 2>&1 &

# 3. GTK / GNOME — Gruvbox Material Dark
gsettings set org.gnome.desktop.interface color-scheme 'prefer-dark' &
gsettings set org.gnome.desktop.interface gtk-theme 'Gruvbox-Material-Dark' &
gsettings set org.gnome.desktop.interface icon-theme 'Adwaita' &
gsettings set org.gnome.desktop.interface font-name 'JetBrainsMono Nerd Font 10' &
gsettings set org.gnome.desktop.interface document-font-name 'Noto Sans 10' &
gsettings set org.gnome.desktop.interface monospace-font-name 'JetBrainsMono Nerd Font 10' &
gsettings set org.gnome.desktop.interface accent-color 'orange' 2>/dev/null &

# 4. Polkit Agent
/usr/lib/polkit-gnome/polkit-gnome-authentication-agent-1 &

# 5. Wallpaper
pkill -x swaybg 2>/dev/null
swaybg -i "$HOME/Pictures/Wallpapers/gruvy-night.jpg" -m fill &

# 6. Waybar
pkill -x waybar 2>/dev/null
waybar -c "$HOME/.config/waybar/config.jsonc" -s "$HOME/.config/waybar/style.css" &

# 7. Notification Daemon (Mako)
pkill -x mako 2>/dev/null
mako &

# 8. Idle, Screen Off & Sleep
pkill -x swayidle 2>/dev/null
systemctl --user restart swayidle.service &
