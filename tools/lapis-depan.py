"""Bungkus satu SVG jadi lapis-depan ikon adaptive Android (kanvas 108dp, logo 64%)."""
import re
import sys

def isi(svg: str) -> str:
    m = re.search(r"<svg[^>]*>(.*)</svg>", svg, re.S)
    if not m:
        raise SystemExit("bukan berkas SVG")
    return m.group(1).strip()

def main() -> None:
    src, tujuan = sys.argv[1], sys.argv[2]
    asli = open(src, encoding="utf-8").read()
    skala = 0.64
    geser = 54 * (1 - skala)
    keluar = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 108 108" width="108" height="108">\n'
        f'  <g transform="translate({geser:.2f},{geser:.2f}) scale({skala})">\n'
        f"{isi(asli)}\n  </g>\n</svg>\n"
    )
    open(tujuan, "w", encoding="utf-8").write(keluar)

if __name__ == "__main__":
    main()
