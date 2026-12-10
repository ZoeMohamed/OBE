# Arsip Excel lama (sebelum bimbingan 10 Des 2026)

**Jangan dipakai untuk demo atau laporan.** Folder Excel yang berlaku: [`../template-contoh/`](../template-contoh/README.md).

Berkas di folder ini memakai format **sebelum** arahan bimbingan 10 Des:
- kerangka kurikulum masih memakai sheet `Bobot`, belum ada `Target` dan kolom `angkatan` (AR-20, AR-24, AR-27);
- target CPL masih berkas terpisah (AR-24);
- RPS masih 8 sheet, belum satu sheet `RPS_Kelas` (AR-30);
- nilai masih ada sheet `Asesmen` (AR-36, AR-37);
- nama "data dasar" belum diganti menjadi "Data Akademik" (AR-58);
- naskah UAT-nya masih memakai langkah GPM (AR-33).

Aplikasi masih menerima format lama ini; diuji ulang 11 Des untuk RPS dan nilai. Berkas-berkas ini disimpan karena dirujuk oleh naskah UAT lama (`../UAT-kaprodi.md`, `../UAT-dosen-pengampu.md`) serta laporan audit dan executor 10 Des.

## Asal berkas (dirapikan 11 Des 2026)

| Di sini | Asal | Catatan |
|---|---|---|
| `kerangka-*.xlsx`, `target-uat.xlsx`, `data-dasar-*.xlsx`, `rps-*.xlsx`, `nilai-*.xlsx` (13 berkas) | `uat/*.xlsx` | Salinan identik di `uat/berkas-excel/` dan `uat/semua-excel/` dihapus (isi dicek sama dengan md5) |
| `template-lama-*.xlsx` (8 berkas) | `uat/berkas-excel/template-contoh/` | Versi template-contoh 10 Des pagi; salinan identik di `uat/semua-excel/` dihapus |
| `README-semua-excel-lama.md`, `README-template-contoh-lama.md` | `uat/semua-excel/README.md`, `uat/berkas-excel/template-contoh/README.md` | README lama |

Semua perpindahan tercatat di git (branch `kontrak-6uc-20261211`). Kode dan dokumen sebelum perapihan dicadangkan di `backups/kode-sebelum-rapih-excel-20261211/`.

`../buat_berkas_kaprodi.py` (pembuat berkas UAT Kaprodi lama) sekarang menulis ke folder ini.
