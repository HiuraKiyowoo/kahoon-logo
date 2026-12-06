# Logo Kahoon

Kandidat logo + pipa penggambarannya. **Semua penggambaran dikerjakan di GitHub Actions**, bukan di
perangkat — jadi hasilnya bisa diulang dan diperiksa siapa pun.

## Isi

- `src/*.svg` — kandidat logo. Satu berkas = satu arah desain. Nama berkas = nama yang muncul di lembar pratinjau.
- `tools/lembar.py` — menyusun lembar pratinjau (tiap kandidat + tangga ukuran 64/32/16 px).
- `tools/bikin-ikon-android.sh` — mengubah **satu** SVG jadi paket ikon Android siap pasang.
- `tools/lapis-depan.py` — membuat lapis depan adaptive icon (kanvas 108dp, logo 64% di tengah).
- `.github/workflows/logo.yml` — menjalankan semuanya tiap push ke `main` atau saat dipicu manual.

## Hasil tiap run

Unduh dari halaman **Actions → run terakhir → Artifacts**, atau dari rilis tetap
[`logo-terbaru`](../../releases/tag/logo-terbaru):

- `lembar.png` — semua kandidat berdampingan, plus versi 64/32/16 px
- `logo-512.zip` — PNG 512 px tiap kandidat
- `ikon-android.zip` — paket ikon: `mipmap-{m,h,xh,xxh,xxxh}dpi/ic_launcher.png` (+ `_round`),
  `drawable-*dpi/ic_launcher_foreground.png`, `mipmap-anydpi-v26/ic_launcher.xml`, `values/colors.xml`

## Memakai ikon di APK

1. Pilih kandidat, lalu jalankan workflow dengan input `kandidat` (default `src/04-layar-padat.svg`).
2. Salin isi `ikon-android.zip` ke `app/src/main/res/` pada repo `kahoon-build`.
3. Build APK seperti biasa (GitHub Actions). Ikon boleh diganti kapan saja setelah `applicationId`
   tetap — pemasangan berikutnya hanya pembaruan biasa, data pengguna utuh.

Warna latar adaptive icon diatur env `IKON_WARNA` (default `#6C4FD8`), dijalankan lewat
`IKON_WARNA=#... bash tools/bikin-ikon-android.sh`.

## Menambah kandidat

Letakkan SVG baru di `src/` (viewBox `0 0 512 512`, satu warna fisik kalau bisa agar tahan diperkecil),
commit, push. Workflow menggambar ulang semuanya.

## Catatan desain

- Bentuk dinyatakan oleh **siluet**, bukan gradien: gradien dan garis tipis hilang saat diperkecil.
- Kanvas `0 0 512 512`, isi penting jangan melewati 8% tepi.
- Pakai `<mask>` untuk rongga (mis. tombol play putih) — menghindari artefak gabungan bentuk di beberapa perender.
