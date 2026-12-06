"""Susun lembar pratinjau: tiap SVG konsep + tangga ukuran 64/32/16 px.

Pakai: python3 tools/lembar.py keluaran/lembar.svg src/*.svg
Lalu render: rsvg-convert -w 1600 keluaran/lembar.svg -o keluaran/lembar.png
"""
import base64
import os
import subprocess
import sys
import tempfile

LEBAR, TINGGI = 380, 470
PAD = 24
KOLOM = 3


def png(svg: str, ukuran: int, tmp: str) -> str:
    tujuan = os.path.join(tmp, f"{os.path.basename(svg)}-{ukuran}.png")
    subprocess.run(["rsvg-convert", "-w", str(ukuran), "-h", str(ukuran), svg, "-o", tujuan], check=True)
    # rsvg menolak merujuk berkas gambar eksternal saat merender SVG, jadi tanam sebagai data-URI.
    return "data:image/png;base64," + base64.b64encode(open(tujuan, "rb").read()).decode("ascii")


def main() -> None:
    tujuan, berkas = sys.argv[1], sys.argv[2:]
    baris = (len(berkas) + KOLOM - 1) // KOLOM
    lebar_total = KOLOM * (LEBAR + PAD) + PAD
    tinggi_total = baris * (TINGGI + PAD) + PAD + 90
    potongan = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{lebar_total}" height="{tinggi_total}" '
        f'viewBox="0 0 {lebar_total} {tinggi_total}">',
        '<rect width="100%" height="100%" fill="#F5F5F7"/>',
        '<defs><pattern id="petak" width="12" height="12" patternUnits="userSpaceOnUse">'
        '<rect width="12" height="12" fill="#FFFFFF"/>'
        '<rect width="6" height="6" fill="#E4E4EA"/>'
        '<rect x="6" y="6" width="6" height="6" fill="#E4E4EA"/></pattern></defs>',
        '<text x="24" y="52" font-family="sans-serif" font-size="30" font-weight="bold" fill="#1B1B1F">'
        "Kahoon — kandidat logo</text>",
        '<text x="24" y="78" font-family="sans-serif" font-size="15" fill="#5A5A66">'
        "Tiap kartu: ukuran besar, lalu 64 / 32 / 16 px</text>",
    ]
    with tempfile.TemporaryDirectory() as tmp:
        for i, svg in enumerate(berkas):
            kol, bar = i % KOLOM, i // KOLOM
            x = PAD + kol * (LEBAR + PAD)
            y = 90 + PAD + bar * (TINGGI + PAD)
            nama = os.path.splitext(os.path.basename(svg))[0]
            besar = png(svg, 256, tmp)
            kecil = [(u, png(svg, u, tmp)) for u in (64, 32, 16)]
            potongan.append(f'<rect x="{x}" y="{y}" width="{LEBAR}" height="{TINGGI}" rx="18" fill="#FFFFFF"/>')
            potongan.append(
                f'<rect x="{x + 62}" y="{y + 22}" width="256" height="256" fill="url(#petak)"/>'
            )
            potongan.append(f'<image x="{x + 62}" y="{y + 22}" width="256" height="256" href="{besar}"/>')
            kx = x + 62
            ky = y + 292
            for ukuran, jalur in kecil:
                potongan.append(
                    f'<rect x="{kx}" y="{ky}" width="{ukuran}" height="{ukuran}" fill="url(#petak)"/>'
                )
                potongan.append(f'<image x="{kx}" y="{ky}" width="{ukuran}" height="{ukuran}" href="{jalur}"/>')
                potongan.append(
                    f'<text x="{kx}" y="{ky + ukuran + 16}" font-family="sans-serif" font-size="11" '
                    f'fill="#8A8A96">{ukuran}px</text>'
                )
                kx += 100
            potongan.append(
                f'<text x="{x + 22}" y="{y + 400}" font-family="sans-serif" font-size="17" font-weight="bold" '
                f'fill="#1B1B1F">{nama}</text>'
            )
    potongan.append("</svg>")
    open(tujuan, "w", encoding="utf-8").write("\n".join(potongan))
    print("tulis", tujuan)


if __name__ == "__main__":
    main()
