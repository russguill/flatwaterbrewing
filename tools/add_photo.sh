#!/usr/bin/env bash
# Turn a phone photo (HEIC, JPEG, or PNG) into a square WebP for a beer page.
#
#   tools/add_photo.sh path/to/IMG_1234.HEIC 2026 westie-ipa [gravity]
#
# Writes public/photos/{year}/{beer-name}.webp: rotated upright, cropped to a
# square, 1040x1040, with all metadata removed (including GPS location).
# gravity picks what the square crop keeps: center (default), north, south,
# east, west, northwest, northeast, southwest, or southeast.
set -euo pipefail

src="${1:?photo file}"; year="${2:?brew year}"; slug="${3:?beer-name}"; gravity="${4:-center}"
out="public/photos/${year}/${slug}.webp"
mkdir -p "$(dirname "$out")"

# Square crop size = the photo's shorter side, after rotating it upright.
size=$(convert "$src" -auto-orient -format '%[fx:min(w,h)]' info:)

convert "$src" -auto-orient \
  -gravity "$gravity" -crop "${size}x${size}+0+0" +repage \
  -resize 1040x1040 \
  -strip \
  -quality 82 \
  "$out"

echo "wrote $out ($(du -k "$out" | cut -f1) KB)"
echo "add to the beer file: photo: \"/photos/${year}/${slug}.webp\""
