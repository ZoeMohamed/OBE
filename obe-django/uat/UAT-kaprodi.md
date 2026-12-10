# UAT Alur Kaprodi (K-01 sampai K-06)

> **Arsip (11 Des 2026).** Naskah ini memakai alur dan berkas **sebelum bimbingan 10 Des** (masih ada langkah GPM dan berkas target terpisah). Berkasnya sekarang ada di [`arsip-excel-lama/`](arsip-excel-lama/README.md). Contoh format yang berlaku ada di [`template-contoh/`](template-contoh/README.md).

Uji ini memeriksa menu **Kurikulum**. Kaprodi mengimpor kerangka kurikulum (K-01 sampai K-05), melihat hasilnya di halaman detail, lalu mengimpor ambang dan target CPL (K-06). Data yang sudah diimpor tidak bisa diubah; perubahan dilakukan dengan versi baru.

Semua langkah memakai **salinan** basis data (`uat/db-uat.sqlite3`). Basis data acuan `db.sqlite3` tidak diubah. Semua berkas uji berisi **data dummy**.

## Persiapan

1. Di terminal:
   ```sh
   cd /Users/zoemohamed/project/research-system/obe-django
   sh uat/jalankan_uat.sh --reset
   ```
2. Buka http://127.0.0.1:8001/kurikulum/. Skrip menampilkan alamat halaman kelas K66; abaikan saja.
3. Akun yang dipakai: `kaprodi`, `gpm`, `dosen`, `mahasiswa` (password seperti biasa).
4. Berkas uji di folder `uat/`. Bisa dibuat ulang dengan `.venv/bin/python uat/buat_berkas_kaprodi.py`.

| Berkas | Isi |
|---|---|
| `kerangka-uat.xlsx` | KUR-UAT versi 1: 3 mata kuliah (IF001 sudah terdaftar, UAT201, UAT202), 2 CPL, 4 bobot |
| `kerangka-salah.xlsx` | Satu galat atau lebih di setiap sheet: versi 0, SKS IF001 berbeda, semester 9, pernyataan CPL kosong, bobot 0, CPL-99 |
| `target-uat.xlsx` | CPL-01 dan CPL-02 pada periode 2026/2027 GANJIL |

Untuk mengulang dari awal, hentikan server (Ctrl+C) lalu jalankan lagi dengan `--reset`.

## Skenario utama

| No | Akun | Langkah | Hasil yang diharapkan | Lolos |
|---|---|---|---|---|
| 1 | kaprodi | Klik menu **Kurikulum**, lalu tekan **Unduh template kerangka** | Daftar kurikulum tampil (KUR-2020, KUR-2024, KUR-POIN). Berkas terunduh dengan sheet Petunjuk, Kurikulum, MataKuliah, CPL, Bobot. | ☐ |
| 2 | kaprodi | Pilih `kerangka-salah.xlsx`, tekan **Periksa** | "Impor ditolak. Tidak ada data yang disimpan." disusul enam pesan merah, masing-masing menyebut sheet dan baris: versi, IF001 "sudah terdaftar sebagai "Pemrograman", 3 SKS", semester, pernyataan CPL, bobot, dan CPL-99. Daftar kurikulum tidak bertambah. | ☐ |
| 3 | kaprodi | Pilih `kerangka-uat.xlsx`, tekan **Periksa** | "Periksa lolos. Belum ada yang disimpan. Berkas ini akan menyimpan kurikulum KUR-UAT versi 1: 3 mata kuliah (2 baru, 1 dipakai ulang), 2 CPL, 4 bobot." KUR-UAT **belum** muncul di daftar. | ☐ |
| 4 | kaprodi | Pilih `kerangka-uat.xlsx` lagi, tekan **Impor** | Pindah ke halaman detail KUR-UAT dengan pesan "Impor berhasil. … Status: Approved." Ada bagian K-01, K-02 dan K-03, K-04, K-05, K-06. K-01: status Approved, pemilik Kaprodi Demo, tanggal disetujui terisi. Total SKS 10. Matriks K-05: CPL-01 = 0,15 (UAT201); CPL-02 = 0,1 + 0,05 + 0,2, dengan jumlah 0,35. K-06: "Belum ada target." | ☐ |
| 5 | kaprodi | Di halaman detail KUR-UAT, tekan **Unduh template target**. Lalu pilih `target-uat.xlsx`, tekan **Impor** | Template berisi CPL-01 dan CPL-02 dengan ambang 70 dan target 75, kolom periode kosong. Setelah impor: "Impor berhasil. Tersimpan 2 target CPL untuk periode 2026/2027 GANJIL." Tabel K-06: CPL-01 ambang 70, target 75%; CPL-02 ambang 65, target 80%; formula WEIGHTED-ATTAINMENT v1; ditetapkan oleh Kaprodi Demo. | ☐ |
| 6 | kaprodi | Kembali ke **Kurikulum**, impor lagi `kerangka-uat.xlsx` | Ditolak: "Sheet Kurikulum baris 2: kode KUR-UAT versi 1 sudah dipakai. Perubahan dilakukan dengan versi baru." Tidak ada data baru. | ☐ |
| 7 | kaprodi | Di detail KUR-UAT, impor lagi `target-uat.xlsx` | Ditolak: CPL-01 dan CPL-02 "pada 2026/2027 GANJIL sudah punya target. Target yang sudah ada tidak diubah." | ☐ |

## Pemeriksaan peran

| No | Akun | Langkah | Hasil yang diharapkan | Lolos |
|---|---|---|---|---|
| P1 | gpm | Klik menu **Kurikulum**, buka KUR-UAT | Bisa membaca semua bagian K-01 sampai K-06. Tidak ada panel impor, baik di daftar maupun di detail. | ☐ |
| P2 | gpm | Buka http://127.0.0.1:8001/kurikulum/template/kerangka/ | Ditolak (403) | ☐ |
| P3 | dosen | Lihat sidebar, lalu buka http://127.0.0.1:8001/kurikulum/ | Tidak ada menu Kurikulum. Halaman ditolak (403). | ☐ |
| P4 | mahasiswa | Sama seperti P3 | Tidak ada menu Kurikulum. Halaman ditolak (403). | ☐ |

## Pemeriksaan H01 (kebocoran data workbook)

| No | Akun | Langkah | Hasil yang diharapkan | Lolos |
|---|---|---|---|---|
| H1 | kaprodi | Matriks CPL → pilih angkatan 2022 (sumber workbook), mode kumulatif | 185 baris mahasiswa | ☐ |
| H2 | dosen | Langkah yang sama | Hanya mahasiswa di kelas yang diajar dosen itu (10 baris pada data acuan), bukan 185 | ☐ |
| H3 | mahasiswa | Langkah yang sama | Tidak melihat mahasiswa lain. Akun `mahasiswa` adalah mahasiswa angkatan 2020, jadi tabelnya kosong. | ☐ |

Pemeriksaan otomatis H01 (keluar dengan kode 0 bila aman):
```sh
.venv/bin/python ../obeliks-v2/docs/handoff/2026-11-15/reproduce_import_scope.py --db uat/db-uat.sqlite3
```
