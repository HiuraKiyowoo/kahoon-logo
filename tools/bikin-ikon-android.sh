#!/usr/bin/env bash
# Rakit paket ikon Android dari SATU berkas SVG konsep.
# Pakai: bash tools/bikin-ikon-android.sh src/04-layar-padat.svg keluaran/android
set -euo pipefail

SRC="${1:-src/04-layar-padat.svg}"
OUT="${2:-keluaran/android}"
WARNA="${IKON_WARNA:-#6C4FD8}"

perlu() { command -v "$1" >/dev/null 2>&1 || { echo "butuh $1" >&2; exit 1; }; }
perlu rsvg-convert
perlu python3

mkdir -p "$OUT"/{values,mipmap-anydpi-v26,drawable}
for d in mdpi:48:108 hdpi:72:162 xhdpi:96:216 xxhdpi:144:324 xxxhdpi:192:432; do
  nama="${d%%:*}"; sisa="${d#*:}"; ikon="${sisa%%:*}"; latar="${sisa##*:}"
  mkdir -p "$OUT/mipmap-$nama" "$OUT/drawable-$nama"
  # Ikon klasik (piringan penuh, sudut membulat sudah ada di dalam SVG)
  rsvg-convert -w "$ikon" -h "$ikon" "$SRC" -o "$OUT/mipmap-$nama/ic_launcher.png"
  cp "$OUT/mipmap-$nama/ic_launcher.png" "$OUT/mipmap-$nama/ic_launcher_round.png"
  # Lapis depan adaptive icon: logo 64% di tengah kanvas 108dp, sisa transparan
  python3 tools/lapis-depan.py "$SRC" "$OUT/drawable-$nama/ic_launcher_foreground.svg"
  rsvg-convert -w "$latar" -h "$latar" "$OUT/drawable-$nama/ic_launcher_foreground.svg" \
    -o "$OUT/drawable-$nama/ic_launcher_foreground.png"
  rm -f "$OUT/drawable-$nama/ic_launcher_foreground.svg"
  echo "  $nama: ikon ${ikon}px · lapis depan ${latar}px"
done

cat > "$OUT/values/colors.xml" <<XML
<?xml version="1.0" encoding="utf-8"?>
<resources>
    <color name="ic_launcher_background">${WARNA}</color>
</resources>
XML

for nama in ic_launcher ic_launcher_round; do
  cat > "$OUT/mipmap-anydpi-v26/${nama}.xml" <<XML
<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@color/ic_launcher_background"/>
    <foreground android:drawable="@drawable/ic_launcher_foreground"/>
</adaptive-icon>
XML
done

echo "selesai: $OUT"
