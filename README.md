# Logo Kahoon

Kandidat logo + pipa penggambarannya. **Semua penggambaran dikerjakan di GitHub Actions**, bukan di
perangkat — jadi hasilnya bisa diulang dan diperiksa siapa pun.

## Isi

- `src/*.svg` — kandidat logo. Satu berkas = satu arah desain. Nama berkas = nama di lembar pratinjau.
- `tools/lembar.py` — menyusun lembar pratinjau (tiap kandidat + tangga ukuran 64/32/16 px, latar kotak-kotak untuk melihat transparansi).
- `tools/paket-ikon.py` — mengubah **tanda** (SVG tanpa bingkai) + warna latar jadi paket ikon Android lengkap.
- `.github/workflows/logo.yml` — menjalankan semuanya tiap push ke `main` atau saat dipicu manual.

## Hasil tiap run

Unduh dari **Actions → run terakhir → Artifacts**, atau dari rilis tetap
[`logo-terbaru`](../../releases/tag/logo-terbaru):

- `lembar.png` — semua kandidat berdampingan + versi 64/32/16 px
- `ikon.png` — lapisan ikon Android: kotak legacy, lapis depan, monokrom, bulat
- `logo-512.zip` — PNG 512 px tiap kandidat
- `ikon-android.zip` — paket siap salin ke `app/src/main/res/`

Isi `ikon-android.zip`:

```
mipmap-{m,h,xh,xxh,xxxh}dpi/ic_launcher.png + ic_launcher_round.png   ikon lama (pra-Android 8)
drawable-{...}dpi/ic_launcher_foreground.png                          tanda saja, transparan
drawable-{...}dpi/ic_launcher_monochrome.png                          lapis tema Android 13+ (alpha)
drawable-{...}dpi/ic_stat_kahoon.png                                  ikon notifikasi (siluet putih)
mipmap-anydpi-v26/ic_launcher.xml + _round.xml                        background + foreground + monochrome
values/colors.xml                                                     warna latar adaptive icon
```

## Memakai ikon di APK

1. Jalankan workflow, atur input `tanda` (default `src/09-kahoon-mark-gold.svg`), `warna` (default
   `#0A1120`), `skala` (default `0.95`).
2. Salin isi `ikon-android.zip` ke `app/src/main/res/` pada repo `kahoon-build`.
3. Build APK lewat GitHub Actions. `applicationId` tetap → pemasangan berikutnya pembaruan biasa,
   data pengguna utuh.

**Jangan pakai PNG ikon yang sudah punya sudut membulat sebagai sumber adaptive icon.** Android
memasang mask sendiri (lingkar, squircle, tetesan air menurut OEM); bingkai bawaan gambar akan
tampak sebagai sudut ganda. Karena itu `paket-ikon.py` memisahkan tanda (foreground) dari latar
(`@color/ic_launcher_background`).

Zona aman: kanvas adaptive 108dp, area tampak 72dp, lingkaran aman 66dp (61%). `--skala 0.95`
menjaga ujung tanda tetap di dalam lingkaran itu; naikkan hanya kalau tanda memang kecil di dalam
viewBox-nya.

## Menambah kandidat

Letakkan SVG baru di `src/`, commit, push. Workflow menggambar ulang semuanya. Untuk kandidat
berbingkai pakai viewBox `0 0 512 512`; untuk sumber paket ikon pakai tanda tanpa bingkai dengan
viewBox `0 0 108 108` supaya skalanya langsung cocok.

## Catatan desain

- Bentuk dinyatakan oleh **siluet**, bukan gradien: gradien dan garis tipis hilang saat diperkecil.
- Isi penting jangan melewati 8% tepi.
- Pakai `<mask>` untuk rongga (mis. tombol play putih) — menghindari artefak gabungan bentuk di beberapa perender.
- Lembar pratinjau menanam PNG sebagai data-URI; `rsvg-convert` mengabaikan rujukan berkas gambar luar,
  sehingga lembar akan keluar kosong tanpa itu.