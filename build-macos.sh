#!/bin/bash
set -euo pipefail

cd -- "$(dirname -- "$0")"
build_dir=$(mktemp -d "${TMPDIR:-/tmp}/dota-midway.XXXXXXXX")
trap 'rm -rf -- "$build_dir"' EXIT
app_name="Dota Midway Checklist"
output="dist/dota-midway-checklist-macos-$(uname -m).dmg"

python3 -m PyInstaller --noconfirm --windowed --onedir \
    --name "$app_name" --osx-bundle-identifier com.umutokcelik.dota-midway-checklist \
    --add-data "$PWD/icons:icons" \
    --specpath "$build_dir" --workpath "$build_dir/work" --distpath "$build_dir/dist" \
    antique_checklist.pyw

app="$build_dir/dist/$app_name.app"
codesign --verify --deep --strict "$app"

mkdir -p "$build_dir/image" dist
mv "$app" "$build_dir/image/"
ln -s /Applications "$build_dir/image/Applications"
hdiutil create -ov -volname "$app_name" -srcfolder "$build_dir/image" -format UDZO "$output"
