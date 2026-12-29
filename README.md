# AWD TV Catalog

Katalog pribadi untuk aplikasi AWD TV Store. Isi repo ini:

- `catalog.json` — daftar aplikasi yang ditampilkan di AWD TV Store
- `icons/` — ikon aplikasi
- `buat-entri.py` — script pembantu membuat entri katalog dari file APK

File APK **tidak** disimpan di dalam repo, melainkan di **GitHub Releases**
repo ini, supaya repo tetap ringan dan APK besar tetap bisa diunduh TV.

## Cara menambah aplikasi

1. Buka tab **Releases** di repo ini, buat release baru (mis. tag `apps-v1`)
   atau edit release yang sudah ada.
2. Upload file APK sebagai asset release.
3. Salin link download asset-nya, bentuknya:
   `https://github.com/aguswahyu29/tv-catalog/releases/download/apps-v1/nama.apk`
4. Tambahkan entri baru ke `catalog.json` dengan `apkUrl` = link tersebut.
   Script `buat-entri.py` bisa membuatkan entrinya otomatis dari file APK.
5. Commit perubahan `catalog.json`. AWD TV Store akan membaca katalog
   terbaru saat dibuka, tanpa perlu build ulang.

## URL katalog untuk AWD TV Store

Masukkan URL ini di Settings AWD TV Store:

```
https://raw.githubusercontent.com/aguswahyu29/tv-catalog/main/catalog.json
```

Catatan: repo ini publik supaya TV bisa membaca katalog dan mengunduh APK
tanpa token. Siapa pun yang tahu link-nya bisa mengunduh isinya, jadi jangan
taruh file pribadi/rahasia di sini.
