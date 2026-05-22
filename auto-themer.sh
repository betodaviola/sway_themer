#!/usr/bin/env bash

###makes sure only one version is running when restarting or reloading sway
lock_file="/tmp/auto-themer.lock"
exec 9>"$lock_file"
if ! flock -n 9; then
    echo "auto-themer is already running. Exiting."
    exit 0
fi

jsonc='config.jsonc'
colors='colors.css'
color1=""
color2=""
color3=""

color_grabber() {
    color_file="/mnt/storage/Stuff/tux_bkp/GitProjects/auto-theming/theme_colors.txt"
    template_file="/home/beto/.config/waybar/scripts/templates/$1"
    temp_file="/home/beto/.config/waybar/$1.tmp"
    config_file="/home/beto/.config/waybar/$1"
    color1=$(sed '1q;d' "$color_file")
    color2=$(sed '2q;d' "$color_file")
    color3=$(sed '3q;d' "$color_file")

    rm "$temp_file"
    cp "$template_file" "$temp_file"

    sed -i -e "s/PRIMARY/$color1/g" "$temp_file"
    sed -i -e "s/SECONDARY/$color3/g" "$temp_file" #using the third color on list as it is more dissimilar to first one 
    sed -i -e "s/TERTIARY/$color2/g" "$temp_file" #again, flipped with second color

    rm "$config_file"
    cp "$temp_file" "$config_file"


}

restart_bar() {
    old_waybar_pid=$(pgrep -x waybar)

    waybar & disown
    sleep 3

    if [ -n "$old_waybar_pid" ]; then
        kill "$old_waybar_pid"
    fi
}

sway_themer() {
    #swaymsg    class    border    backgr.    text    indicator    child_border
    swaymsg client.focused "$color1" "$color1" "#ffffff" "$color3" "$color1"
    swaymsg client.focused_inactive "$color2" "$color2" "#ffffff" "$color2" "$color2"
    swaymsg client.unfocused "$color3" "$color3" "#ffffff" "$color3" "$color3"
}

while true; do
    python /mnt/storage/Stuff/tux_bkp/GitProjects/auto-theming/stellaris_themer.py
    
    sudo -n /usr/local/sbin/stellaris-kbd-led-writer

    color_grabber "$jsonc"
    color_grabber "$colors"

    sway_themer

    restart_bar
    
    sleep 300
done


