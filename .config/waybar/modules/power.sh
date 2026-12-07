#!/bin/sh

choice=$(printf '%s\n' 'Lock' 'Log out' 'Reboot' 'Shut down' | wofi --dmenu --prompt 'Power') || exit $?

case "$choice" in
    'Lock')
        exec swaylock --daemonize --config "$HOME/.config/swaylock/config"
        ;;
    'Log out')
        exec swaynag -t warning -m 'Log out of Sway?' -Z 'Log out' 'swaymsg exit'
        ;;
    'Reboot')
        exec swaynag -t warning -m 'Reboot the computer?' -Z 'Reboot' 'systemctl reboot'
        ;;
    'Shut down')
        exec swaynag -t warning -m 'Shut down the computer?' -Z 'Shut down' 'systemctl poweroff'
        ;;
    '')
        exit 0
        ;;
    *)
        printf 'Unknown power menu option: %s\n' "$choice" >&2
        exit 1
        ;;
esac
