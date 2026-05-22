#!/bin/bash
color_file='/mnt/storage/Stuff/tux_bkp/GitProjects/auto-theming/theme_colors.txt'
template_file='/home/beto/.config/waybar/scripts/templates/config.jsonc'
temp_file='/home/beto/.config/waybar/config.jsonc.tmp'
config_file='/home/beto/.config/waybar/config.jsonc'
color1=$(sed '1q;d' "$color_file")
color2=$(sed '2q;d' "$color_file")
color3=$(sed '3q;d' "$color_file")

rm $temp_file
cp $template_file $temp_file

sed -i -e "s/PRIMARY/$color1/g" "$temp_file"
sed -i -e "s/SECONDARY/$color2/g" "$temp_file"

rm $config_file
cp $temp_file $config_file
#rm $temp_file

old_waybar_pid=$(pgrep -x waybar)

waybar &
sleep 3

if [ -n "$old_waybar_pid" ]; then
    kill "$old_waybar_pid"
fi