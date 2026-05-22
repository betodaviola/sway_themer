#!/usr/bin/env bash

last_wallpaper_file="/mnt/storage/Stuff/tux_bkp/GitProjects/auto-theming/last_wallpaper.txt"

if [ ! -f "$last_wallpaper_file" ]; then
    exit 0
fi

wallpaper=$(sed '1q;d' "$last_wallpaper_file")

if [ -z "$wallpaper" ]; then
    exit 0
fi

if [ ! -f "$wallpaper" ]; then
    exit 0
fi

swaymsg output '*' bg "$wallpaper" fill
