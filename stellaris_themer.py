from colorthief import ColorThief
import colorsys 
import random
import subprocess
import os

brightness_threshold_lo = 0.2
brightness_threshold_hi = 0.8
brightness_correction = 0.7
saturation_threshold = 0.4

hue_similarity_threshold = 0.08
lightness_similarity_threshold = 0.12
saturation_similarity_threshold = 0.20

folder_path = "/home/beto/Pictures/wallpaper-rotation"
images = os.listdir(folder_path) # Get list of all files in the directory
#wallpaper = "/home/beto/Pictures/wallpaper-rotation/yellow.jpg"
if images: # Randomly select a file from the list
    image = random.choice(images)
    print(image)
else:
    print("The folder is empty.")
    exit()
wallpaper = folder_path + "/" + image

# this is used when sway needs to reset, since swaybg breaks the walpaper when that happens
last_wallpaper_file = "/mnt/storage/Stuff/tux_bkp/GitProjects/auto-theming/last_wallpaper.txt"
with open(last_wallpaper_file, "w") as file:
    file.write(wallpaper + "\n")


subprocess.run(["swaymsg", "output", "*", "bg", wallpaper, "fill"], check=True)

# writes theme colors in hex for waybar
def write_to_file(colors):
    file_path = "/mnt/storage/Stuff/tux_bkp/GitProjects/auto-theming/theme_colors.txt"
    colors_hex = []
    for color in colors:
        colors_hex.append(f"#{color[0]:02x}{color[1]:02x}{color[2]:02x}")
    print(colors_hex)
    with open(file_path, "w") as file:
        for item in colors_hex:
            file.write(f"{item}\n")

# Applies theme colors to the keyboar
def led_path(n):
    if n == 0:
        return "/sys/class/leds/rgb:kbd_backlight/multi_intensity"
    return f"/sys/class/leds/rgb:kbd_backlight_{n}/multi_intensity"
def write_to_keys(colors_tups):
    super_key = [3] 
    arrow_keys = [13, 14, 15, 18]
    num_keys = [16, 17, 36, 37, 38, 39, 57, 58, 59, 78, 79, 80, 81, 99, 100, 101, 102]
    top_keys = [105, 106, 107, 108, 109, 110, 111, 112, 113, 114, 115, 116, 117, 118, 119, 120, 121, 122, 123, 124]
    special_keys_1 = super_key + num_keys
    special_keys_2 = top_keys + arrow_keys

    theme_color_1 = colors_tups[0]
    theme_color_2 = colors_tups[1]
    theme_color_3 = colors_tups[2]

    for n in range(0, 126):
        with open(led_path(n), "w") as f:
            if n in special_keys_1:
                f.write(f"{theme_color_2[0]} {theme_color_2[1]} {theme_color_2[2]}\n")
            elif n in special_keys_2:
                f.write(f"{theme_color_3[0]} {theme_color_3[1]} {theme_color_3[2]}\n")
            else:
                f.write(f"{theme_color_1[0]} {theme_color_1[1]} {theme_color_1[2]}\n")

def hls_distance(color_a_hls, color_b_hls):
    h_a, l_a, s_a = color_a_hls
    h_b, l_b, s_b = color_b_hls

    raw_h_diff = abs(h_a - h_b)
    h_diff = min(raw_h_diff, 1 - raw_h_diff)

    l_diff = abs(l_a - l_b)
    s_diff = abs(s_a - s_b)

    return h_diff + l_diff + s_diff

# get colors and their individual brightness from the image
color_thief = ColorThief(wallpaper)

# get the dominant color
#dominant_color = color_thief.get_color(quality=1)
#print(dominant_color)

# build a color palette
palette_dirty_rgb = color_thief.get_palette(color_count=6)
print(palette_dirty_rgb)

# convert rgl to hls, and clean the palette
palette_hls = []

palette_hls = []

for color in palette_dirty_rgb:
    color_scaled = [x / 255 for x in color]
    h, l, s = colorsys.rgb_to_hls(*color_scaled)

    # Remove colors that are too bright or too dark.
    # In colorsys HLS, the second value is lightness.
    # So this keeps only colors whose lightness is between 0.2 and 0.8.
    if brightness_threshold_lo < l < brightness_threshold_hi:

        # If the color is too gray / washed out, keep its hue and lightness,
        # but force the saturation slightly above the minimum threshold.
        # This keeps muted wallpaper colors usable on the keyboard LEDs.
        if s < saturation_threshold:
            s = 0.41

        # If the color passed the brightness filter but is still very light,
        # bring its lightness down a bit so it does not look almost white on the LEDs.
        if l > brightness_correction:
            l = brightness_correction

        final_color = (h, l, s)

        # Check whether final_color is too similar to any color already kept.
        # Hue is circular: hue 0.99 and hue 0.01 are close to each other,
        # even though their raw numerical difference is large.
        too_similar = False

        for existing_color in palette_hls:
            existing_h, existing_l, existing_s = existing_color

            raw_h_diff = abs(h - existing_h)
            h_diff = min(raw_h_diff, 1 - raw_h_diff)

            l_diff = abs(l - existing_l)
            s_diff = abs(s - existing_s)

            # These thresholds are separate on purpose.
            # For example, two reds can have almost the same hue and saturation,
            # but still be useful as separate LED colors if their lightness differs enough.
            #
            # Your two test reds have a lightness difference of about 0.125,
            # so a threshold of 0.12 keeps them separate, but only barely.
            if (
                h_diff < hue_similarity_threshold and
                l_diff < lightness_similarity_threshold and
                s_diff < saturation_similarity_threshold
            ):
                too_similar = True
                break

        # Only keep this color if it is not too close to something already kept.
        if not too_similar:
            palette_hls.append(final_color)

#convert clean palette back to rgb
palette_clean = []
for color in palette_hls:
    color_rgb = colorsys.hls_to_rgb(*color)
    #scale back
    color_rescaled = tuple(round(x * 255) for x in color_rgb)
    palette_clean.append(color_rescaled)

print(palette_clean)


        
if len(palette_clean) < 1:
    color1 = tuple(random.sample(range(30, 256), 3))
    palette_clean.append(color1)
    print("creating primary color")
else:
    color1 = palette_clean[0]

color1_scaled = [x / 255 for x in color1]
color1_hls = colorsys.rgb_to_hls(*color1_scaled) # The "*" unpacks the tupple into 3 values so colorsys can use it


if len(palette_clean) == 1:
    print("Creating 2 additional colors")
    color2_hls = ((color1_hls[0] + (35 / 360)) % 1.0,)
    new_l2 = min(0.75, color1_hls[1] + 0.20)
    new_s2 = min(1.0, color1_hls[2] * 1.25)
    color2_hls += (new_l2, new_s2)
    color2_scaled = colorsys.hls_to_rgb(*color2_hls)
    color2 = tuple(round(x * 255) for x in color2_scaled)

    color3_hls = ((color1_hls[0] + (180 / 360)) % 1.0,)
    new_l3 = 0.8
    new_s3 = max(0.65, color1_hls[2] * 0.85)
    color3_hls += (new_l3, new_s3)
    color3_scaled = colorsys.hls_to_rgb(*color3_hls)
    color3 = tuple(round(x * 255) for x in color3_scaled)
elif len(palette_clean) == 2:
    print("Creating 1 additional color")
    color2 = palette_clean[1]
    color3_hls = ((color1_hls[0] + (180 / 360)) % 1.0,)
    new_l3 = 0.8
    new_s3 = max(0.65, color1_hls[2] * 0.85)
    color3_hls += (new_l3, new_s3)
    color3_scaled = colorsys.hls_to_rgb(*color3_hls)
    color3 = tuple(round(x * 255) for x in color3_scaled)
else:
    print("No color creation")
    color1 = palette_clean[0]

    color2_candidate = palette_clean[1]
    color3_candidate = palette_clean[2]

    color2_candidate_scaled = [x / 255 for x in color2_candidate]
    color3_candidate_scaled = [x / 255 for x in color3_candidate]

    color2_candidate_hls = colorsys.rgb_to_hls(*color2_candidate_scaled)
    color3_candidate_hls = colorsys.rgb_to_hls(*color3_candidate_scaled)

    distance2 = hls_distance(color1_hls, color2_candidate_hls)
    distance3 = hls_distance(color1_hls, color3_candidate_hls)

    if distance2 <= distance3:
        color2 = color2_candidate
        color3 = color3_candidate
    else:
        color2 = color3_candidate
        color3 = color2_candidate

theme_colors = [color1, color2, color3]

print(theme_colors)
write_to_file(theme_colors)

