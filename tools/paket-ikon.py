"""Rakit paket ikon Android dari dua SVG: satu tanda (mark, transparan) + latar warna.

Cara pakai:
    python3 tools/paket-ikon.py --tanda src/09-kahoon-mark-gold.svg \
        --warna '#0A1120' --keluar keluaran/android [--skala 0.95]

Menghasilkan (semua dirender di CI, bukan di perangkat):
  - awal SVG perantara (legacy / lapis depan / monokrom / bulat) untuk lembar pratinjau
  - mipmap-<dpi>/ic_launcher.png + ic_launcher_round.png      (ikon lama, pra-Android 8)
  - drawable-<dpi>/ic_launcher_foreground.png                 (adaptive: tanda saja, transparan)
  - drawable-<dpi>/ic_launcher_monochrome.png                 (adaptive Android 13+, alpha saja)
  - drawable-<dpi>/ic_stat_kahoon.png                         (ikon notifikasi, siluet putih)
  - mipmap-anydpi-v26/ic_launcher{,_round}.xml                (background + foreground + monochrome)
  - values/colors.xml

Ukuran 108dp: kanvas 108, area tampak 72, zona aman lingkaran 66 (61%). Keutuhan tanda
dijaga dengan skala default 0.95 dari kanvas — batas tanda jangan melewati 61%.
"""
import argparse
import os
import re
import subprocess
import sys

DPI = [("mdpi", 1.0), ("hdpi", 1.5), ("xhdpi", 2.0), ("xxhdpi", 3.0), ("xxxhdpi", 4.0)]
UKURAN_IKON_LAMA = 48  # dp, dikali kerapatan
UKURAN_NOTIF = 24


def dalaman(svg: str) -> str:
    """Ambil isi <svg> tanpa pembungkusnya."""
    m = re.search(r"<svg[^>]*>(.*)</svg>", svg, re.S)
    if not m:
        raise SystemExit("bukan berkas SVG")
    return m.group(1).strip()


def monokrom(svg: str) -> str:
    """Paksa seluruh isian jadi putih (untuk lapis monokrom / notifikasi)."""
    return re.sub(r'fill="url\(#[^)]*\)"', 'fill="#FFFFFF"', svg)


def tulis(jalur: str, teks: str) -> None:
    os.makedirs(os.path.dirname(jalur), exist_ok=True)
    with open(jalur, "w", encoding="utf-8") as f:
        f.write(teks)


def render(svg_jalur: str, ukuran: int, tujuan: str) -> None:
    os.makedirs(os.path.dirname(tujuan), exist_ok=True)
    subprocess.run(
        ["rsvg-convert", "-w", str(ukuran), "-h", str(ukuran), svg_jalur, "-o", tujuan], check=True
    )


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--tanda", required=True, help="SVG tanda (idealnya viewBox 0 0 108 108, transparan)")
    p.add_argument("--warna", default="#0A1120", help="warna latar adaptive icon")
    p.add_argument("--keluar", default="keluaran/android")
    p.add_argument("--skala", type=float, default=0.95, help="skala tanda di kanvas 108dp")
    p.add_argument("--putih", action="store_true", help="tanda sudah putih (tema terang)")
    a = p.parse_args()

    svg_tanda = open(a.tanda, encoding="utf-8").read()
    isi = dalaman(svg_tanda)
    isi_mono = isi if a.putih else monokrom(isi)
    out = a.keluar
    os.makedirs(out, exist_ok=True)

    # --- SVG perantara: lapis depan, monokrom, legacy (kotak membulat), bulat ---
    geser = 54 * (1 - a.skala)
    depan = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 108 108" width="108" height="108">\n'
        f'  <g transform="translate({geser:.3f},{geser:.3f}) scale({a.skala})">\n{isi}\n  </g>\n</svg>\n'
    )
    mono = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 108 108" width="108" height="108">\n'
        f'  <g transform="translate({geser:.3f},{geser:.3f}) scale({a.skala})">\n{isi_mono}\n  </g>\n</svg>\n'
    )

    kanvas_lama = 256
    skala_lama = kanvas_lama / 108.0
    def wadah(bentuk: str) -> str:
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {kanvas_lama} {kanvas_lama}" '
            f'width="{kanvas_lama}" height="{kanvas_lama}">\n'
            f"  {bentuk}\n"
            f'  <g transform="scale({skala_lama:.4f})">\n{isi}\n  </g>\n</svg>\n'
        )
    kotak = wadah(f'<rect width="{kanvas_lama}" height="{kanvas_lama}" rx="56" fill="{a.warna}"/>')
    bulat = wadah(f'<circle cx="128" cy="128" r="128" fill="{a.warna}"/>')

    tulis(f"{out}/awal/ikon-kotak.svg", kotak)
    tulis(f"{out}/awal/ikon-bulat.svg", bulat)
    tulis(f"{out}/awal/lapis-depan.svg", depan)
    tulis(f"{out}/awal/monokrom.svg", mono)

    # --- PNG tiap kerapatan ---
    for nama, faktor in DPI:
        px_lama = round(UKURAN_IKON_LAMA * faktor)
        px_adaptive = round(108 * faktor)
        px_notif = round(UKURAN_NOTIF * faktor)
        render(f"{out}/awal/ikon-kotak.svg", px_lama, f"{out}/mipmap-{nama}/ic_launcher.png")
        render(f"{out}/awal/ikon-bulat.svg", px_lama, f"{out}/mipmap-{nama}/ic_launcher_round.png")
        render(f"{out}/awal/lapis-depan.svg", px_adaptive, f"{out}/drawable-{nama}/ic_launcher_foreground.png")
        render(f"{out}/awal/monokrom.svg", px_adaptive, f"{out}/drawable-{nama}/ic_launcher_monochrome.png")
        render(f"{out}/awal/monokrom.svg", px_notif, f"{out}/drawable-{nama}/ic_stat_kahoon.png")
        print(f"  {nama}: ikon {px_lama}px · adaptive {px_adaptive}px · notif {px_notif}px")

    # --- Sumber daya XML ---
    tulis(
        f"{out}/values/colors.xml",
        '<?xml version="1.0" encoding="utf-8"?>\n<resources>\n'
        f'    <color name="ic_launcher_background">{a.warna}</color>\n</resources>\n',
    )
    for nama in ("ic_launcher", "ic_launcher_round"):
        tulis(
            f"{out}/mipmap-anydpi-v26/{nama}.xml",
            '<?xml version="1.0" encoding="utf-8"?>\n'
            '<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">\n'
            '    <background android:drawable="@color/ic_launcher_background"/>\n'
            '    <foreground android:drawable="@drawable/ic_launcher_foreground"/>\n'
            '    <monochrome android:drawable="@drawable/ic_launcher_monochrome"/>\n'
            "</adaptive-icon>\n",
        )

    print(f"selesai: {out}")


if __name__ == "__main__":
    main()
