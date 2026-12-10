# UAT Alur Dosen Pengampu (K-07 sampai K-13)

> **Arsip (11 Des 2026).** Naskah ini memakai alur dan berkas **sebelum bimbingan 10 Des** (masih ada langkah GPM dan berkas target terpisah). Berkasnya sekarang ada di [`arsip-excel-lama/`](arsip-excel-lama/README.md). Contoh format yang berlaku ada di [`template-contoh/`](template-contoh/README.md).

Uji ini memeriksa satu alur utuh di kelas **2026-IF006-A Jaringan Komputer (K66)**: dosen mengunggah RPS, mengajukannya, GPM memverifikasi, dosen mengunggah dan merilis nilai, lalu sistem menghitung capaian CPL.

Semua langkah memakai **salinan** basis data (`uat/db-uat.sqlite3`). Basis data acuan `db.sqlite3` tidak diubah.

## Persiapan

1. Di terminal:
   ```sh
   cd /Users/zoemohamed/project/research-system/obe-django
   sh uat/jalankan_uat.sh --reset
   ```
2. Buka http://127.0.0.1:8001/classes/K66/.
3. Akun yang dipakai: `dosen`, `gpm`, `kaprodi`, `wali`, `mahasiswa` (password seperti biasa).
4. Berkas uji di folder `uat/`:

| Berkas | Isi |
|---|---|
| `rps-K66-salah.xlsx` | RPS dengan dua kesalahan: bobot asesmen berjumlah 0,9 dan CPL "CPL-99" |
| `nilai-K66-uat.xlsx` | Nilai 10 mahasiswa untuk A1, A2, A3 |
| `nilai-K66-salah.xlsx` | Sama, tetapi skor A1 untuk 2026IF001 tertulis 150 |

Untuk mengulang dari awal, hentikan server (Ctrl+C) lalu jalankan lagi dengan `--reset`.

## Skenario utama

| No | Akun | Langkah | Hasil yang diharapkan | Lolos |
|---|---|---|---|---|
| 1 | dosen | Buka halaman K66 | RPS versi 1 berstatus Draft. Ada enam penanda langkah; hanya "1. RPS diunggah" yang bertanda ✓ | ☐ |
| 2 | dosen | Tekan **Ajukan RPS versi 1** | Ditolak: "Jumlah bobot assessment Published harus 1." RPS tetap Draft. RPS lama memang belum lengkap. | ☐ |
| 3 | dosen | **Unggah RPS** dengan `rps-K66-salah.xlsx` | Ditolak dengan dua pesan merah: CPL-99 tidak punya bobot Approved, dan jumlah bobot asesmen 0,9. Versi tetap 1. | ☐ |
| 4 | dosen | Tekan **Unduh template RPS**. Boleh dibuka di Excel untuk melihat 8 sheet-nya, tetapi isinya jangan diubah. Lalu **Unggah RPS** dengan berkas itu | "RPS versi 2 tersimpan sebagai Draft: 2 CPMK, 6 pemetaan CPMK–CPL, 3 asesmen, 16 pertemuan." Tabel Pemetaan CPMK ke CPL berisi 6 baris; kolom Mengukur terisi; status asesmen Published. | ☐ |
| 5 | dosen | Tekan **Ajukan RPS versi 2** | "RPS versi 2 diajukan dan menunggu verifikasi GPM." Tombol Unggah RPS hilang. Tidak ada tombol Verifikasi. Langkah 2 ✓. | ☐ |
| 6 | gpm | Buka halaman K66, tekan **Verifikasi RPS versi 2** | "RPS versi 2 diverifikasi." Langkah 3 ✓. Tabel Nilai mahasiswa muncul dan masih kosong. | ☐ |
| 7 | dosen | **Unggah nilai** dengan `nilai-K66-salah.xlsx` | Ditolak: "2026IF001 A1: skor harus 0–100; tertulis "150"." Tabel nilai tetap kosong. | ☐ |
| 8 | dosen | **Unggah nilai** dengan `nilai-K66-uat.xlsx` | "Nilai tersimpan sebagai Draft: 30 baru, 0 diperbarui." Angka di tabel berwarna oranye. Muncul tombol "Rilis semua nilai (30 Draft)". | ☐ |
| 9 | dosen | Tekan **Rilis semua nilai** | "30 nilai dirilis dan sekarang terkunci." Angka tidak lagi oranye. Langkah 5 ✓. | ☐ |
| 10 | dosen | Tekan **Hitung capaian** | Tabel Hasil perhitungan sama dengan angka harapan di bawah. Langkah 6 ✓. | ☐ |
| 11 | dosen | Klik **Jejak** pada baris CPL-01 | Halaman jejak menampilkan skor sumber setiap mahasiswa. Hasil individu 2026IF001 = 92,7. | ☐ |
| 12 | dosen | Unggah lagi `nilai-K66-uat.xlsx` | "Tidak ada nilai yang berubah: 30 nilai sudah Released dan terkunci." | ☐ |

## Pemeriksaan peran

| No | Akun | Langkah | Hasil yang diharapkan | Lolos |
|---|---|---|---|---|
| P1 | kaprodi | Buka halaman K66 | Bisa melihat tabel nilai dan hasil. Tidak ada tombol Unggah, Ajukan, atau Verifikasi. | ☐ |
| P2 | kaprodi | Buka http://127.0.0.1:8001/classes/K66/template/nilai/ | Ditolak (403) | ☐ |
| P3 | mahasiswa | Buka halaman K66 | Tidak ditemukan (404). Akun ini bukan peserta kelas K66. | ☐ |
| P4 | wali | Buka halaman K66 | Bisa melihat RPS, tetapi tidak melihat nilai teman sekelas dan tidak ada tombol | ☐ |
| P5 | wali | Menu Mahasiswa & CPL → 2026IF001 | Radar CPL terisi (setelah langkah 10) | ☐ |

## Angka harapan (setelah langkah 10)

Ambang 70, target 75% mahasiswa.

| Sasaran | Capaian kelas | Mencapai ambang | Status |
|---|---|---|---|
| CPL-01 | 80,00% | 8 dari 10 | Achieved |
| CPL-02 | 80,00% | 8 dari 10 | Achieved |
| CPL-03 | 60,00% | 6 dari 10 | Not Achieved |
| CPMK-1 | 80,00% | 8 dari 10 | Achieved |
| CPMK-2 | 60,00% | 6 dari 10 | Not Achieved |

Dua sasaran yang tidak tercapai otomatis membuat 2 CQI baru dengan status Open.

Nilai per mahasiswa:

| NIM | A1 | A2 | A3 | CPMK-1 | CPMK-2 | CPL-01 | CPL-02 | CPL-03 |
|---|---|---|---|---|---|---|---|---|
| 2026IF001 | 94 | 92 | 90 | 93,00 | 90,00 | 92,70 | 91,65 | 90,30 |
| 2026IF002 | 80 | 78 | 85 | 79,00 | 85,00 | 79,60 | 81,70 | 84,40 |
| 2026IF003 | 75 | 71 | 68 | 73,00 | 68,00 | 72,50 | 70,75 | 68,50 |
| 2026IF004 | 88 | 84 | 60 | 86,00 | 60,00 | 83,40 | 74,30 | 62,60 |
| 2026IF005 | 75 | 70 | 72 | 72,50 | 72,00 | 72,45 | 72,28 | 72,05 |
| 2026IF006 | 90 | 95 | 88 | 92,50 | 88,00 | 92,05 | 90,48 | 88,45 |
| 2026IF007 | 55 | 62 | 58 | 58,50 | 58,00 | 58,45 | 58,28 | 58,05 |
| 2026IF008 | 70 | 74 | 79 | 72,00 | 79,00 | 72,70 | 75,15 | 78,30 |
| 2026IF009 | 82 | 86 | 91 | 84,00 | 91,00 | 84,70 | 87,15 | 90,30 |
| 2026IF010 | 60 | 64 | 52 | 62,00 | 52,00 | 61,00 | 57,50 | 53,00 |

Cara menghitung (contoh 2026IF001):
- CPMK-1 = rata-rata berbobot Tugas dan UTS = 94 × 0,5 + 92 × 0,5 = 93
- CPMK-2 = Proyek/UAS = 90
- CPL-01 = 93 × 0,90 + 90 × 0,10 = 92,70

Ini sama dengan contoh di `docs/iconix/analisis-kebutuhan-dosen-pengampu.md` bagian 6.12.

## Catatan untuk penguji

- **Angka di detail mahasiswa berbeda.** Halaman Mahasiswa & CPL (langkah P5) menampilkan 92,25 / 91,50 / 90,75 untuk 2026IF001, bukan 92,70 / 91,65 / 90,30. Halaman itu memakai model poin bulat, sehingga kontribusi 0,90/0,10 dibulatkan menjadi 0,75/0,25. Selisih ini sudah ada sebelum UAT ini; catat sebagai temuan, bukan kegagalan alur dosen.
- **Rubrik bawaan.** Setiap asesmen dari template mendapat rubrik satu kriteria "Skor total" agar memenuhi syarat rilis. Rubrik berkriteria banyak belum didukung template nilai.
- **Belum dicakup:** GPM mengembalikan RPS dengan catatan, dan unggah bukti tindakan CQI.

## Uji otomatis

Uji otomatis menjalankan skenario yang sama tanpa browser:

```sh
.venv/bin/python manage.py test obe.tests.DosenFlowTests
```

## Perubahan kode (untuk jejak)

Cadangan sebelum perubahan: `backups/kode-sebelum-alur-dosen-20261126/`.

| Berkas | Perubahan |
|---|---|
| `obe/dosen_import.py` | Baru: template RPS dan nilai, importer RPS dan nilai |
| `obe/services.py` | `check_rps_complete` dipisah dari `verify_rps`; baru: `submit_rps`, `release_class_scores` |
| `obe/views.py` | Halaman kelas diperluas; baru: `class_action`, `class_template` |
| `config/urls.py` | Dua alamat baru: `/classes/<id>/aksi/` dan `/classes/<id>/template/<rps|nilai>/` |
| `templates/obe/class_detail.html` | Penanda langkah, tombol per peran, tabel pemetaan, nilai, dan hasil |
| `templates/obe/base.html`, `static/obe/app.css` | Pesan galat berwarna merah; gaya halaman kelas |
| `obe/tests.py` | 6 tes alur dosen |
