#!/usr/bin/env bash
# Godot'ni rasmiy release'dan yuklaydi, checksum'ini tekshiradi va PATH'ga qo'shadi.
# «templates» argumenti bilan chaqirilsa, Windows build uchun kerakli fayllarni ham o'rnatadi.
#
# Godot versiyasini yangilash: VERSION va ikkala SHA512'ni o'zgartiring. Checksum'lar manbasi:
# https://github.com/godotengine/godot/releases sahifasidagi SHA512-SUMS.txt fayli.
set -euo pipefail

VERSION="4.7.2"
EDITOR_FILE="Godot_v${VERSION}-stable_linux.x86_64"
EDITOR_SHA512="9aa00f7a605200940bce3027a567b782f49bd8e940dd06ae9e987bd65aee1b1467edd56ed84fcdcbdd44354bf613bdbb4e5d2913e925850368e150c59ed54c65"
TEMPLATES_FILE="Godot_v${VERSION}-stable_export_templates.tpz"
TEMPLATES_SHA512="ca4d71c4d7b81dfc15d1a98baa07534aa95b03fdda78a0075b06672e1648d2e5f40980c9adc28d23e1b92e732ee7bf3461997aa804af74ec2fcd7a93ccb84079"

download() {
  local file="$1" sha512="$2"
  curl --fail --silent --show-error --location --retry 3 --output "$file" \
    "https://github.com/godotengine/godot/releases/download/${VERSION}-stable/${file}"
  # Checksum mos kelmasa, sha512sum xato beradi va skript shu yerda to'xtaydi.
  echo "${sha512}  ${file}" | sha512sum --check
}

mkdir -p "$RUNNER_TEMP/godot"
cd "$RUNNER_TEMP/godot"

download "${EDITOR_FILE}.zip" "$EDITOR_SHA512"
unzip -q "${EDITOR_FILE}.zip"
mv "$EDITOR_FILE" godot
echo "$RUNNER_TEMP/godot" >> "$GITHUB_PATH"

if [[ "${1:-}" == "templates" ]]; then
  download "$TEMPLATES_FILE" "$TEMPLATES_SHA512"
  templates_dir="$HOME/.local/share/godot/export_templates/${VERSION}.stable"
  mkdir -p "$templates_dir"
  unzip -q -j "$TEMPLATES_FILE" "templates/version.txt" "templates/windows_*x86_64*" -d "$templates_dir"
  rm "$TEMPLATES_FILE"
fi
