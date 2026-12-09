# KEPUTUSAN MVP — aktor Kaprodi

Berkas penghubung dua room chat:

| Room | Peran | Pemilik berkas |
|---|---|---|
| Room brainstorm Kaprodi | Diskusi, keputusan, draf use case, brief ICONIX | Berkas ini dan seluruh `obe-django/docs/iconix/`, kecuali `LAPORAN-EXECUTOR.md` |
| **Kaprodi executor room** | Menulis kode, tes, UAT | `obe-django/obe/`, `templates/`, `config/`, `uat/`, dan `docs/iconix/LAPORAN-EXECUTOR.md` |

**Aturan:**
- Executor hanya membangun butir berstatus **DISETUJUI** di bagian 2.
- Bila menemukan masalah desain, executor berhenti, mencatatnya di `LAPORAN-EXECUTOR.md`, dan tidak memutuskan sendiri.
- Room brainstorm tidak mengubah kode atau basis data.

Diperbarui: 10 Desember 2026.

---

## 1. Arah MVP

- **Acuan kebutuhan Kaprodi:** `analisis-kebutuhan-kaprodi.md` (K-01 sampai K-06, dokumen pengguna).
- **Rencana kerja executor:** `RENCANA-EXECUTOR-KAPRODI.md`.
- Kaprodi mengerjakan K-01 sampai K-06 di aplikasi lewat **impor Excel**, bukan form per entity. Hasilnya bisa dilihat di satu halaman detail kurikulum.
- Data Kaprodi (bobot `CourseCplMap` dan target `OutcomeTarget`) menjadi prasyarat alur Dosen Pengampu yang sudah dibangun: pemetaan CPMK, lalu nilai, lalu hitung capaian.
- Jalur workbook historis (angkatan 2022) tetap berjalan seperti sekarang.
- Perubahan data dilakukan dengan versi baru. Hasil lama tidak boleh berubah diam-diam (SRS 10 dan 11).

---

## 2. Daftar keputusan

| ID | Keputusan | Status | Sumber |
|---|---|---|---|
| D-01 | Dokumen ICONIX Kaprodi beralih dari form per entity ke strategi impor | DISETUJUI | pengguna, 26 November |
| D-02 | Revisi dengan unggah ulang selama belum disahkan | DIGANTI oleh D-12 dan D-14 | — |
| D-03 | Mata kuliah lama dipakai ulang bila kode, nama, dan SKS sama | DISETUJUI | pengguna, 26 November |
| D-04 | Kerja dibagi ke dua room: brainstorm dan executor | DISETUJUI | pengguna, 10 Desember |
| D-05 | Teks UC-13 Impor kerangka kurikulum | PERLU DIREVISI agar sesuai D-12 sampai D-15 (tugas room brainstorm) | — |
| D-06 | UC-14 Sahkan kurikulum | DITUNDA (tidak ada di acuan K-01 sampai K-06) | pengguna, 10 Desember |
| D-07 | Pilihan MVP | DIGANTI oleh D-11 | — |
| D-08 | Sumber data nyata (ekspor SIAKAD, dokumen kurikulum, workbook angkatan lain) | MENUNGGU jawaban pengguna; tidak menghalangi rencana executor | — |
| D-09 | Perbaikan salah ketik tanpa versi baru | DITUNDA; untuk MVP semua perubahan lewat versi baru (D-14) | — |
| D-10 | Keputusan di `rencana-kaprodi-hemat.md` bagian 4 | Sebagian diganti D-11 sampai D-15; sisanya ditinjau ulang di room brainstorm | — |
| D-11 | Kaprodi mengerjakan K-01 sampai K-06 di aplikasi lewat impor Excel, ditambah halaman baca kurikulum | DISETUJUI | pengguna, 10 Desember ("buat halamannya sampai K-06 selesai") |
| D-12 | Status langsung sah saat impor, mengikuti simulasi acuan: kurikulum `Approved`, CPL `Active`, bobot `Approved` | DISETUJUI | acuan pengguna bagian 6 |
| D-13 | Dua template: "Kerangka kurikulum" (K-01 sampai K-05) dan "Target CPL" (K-06, per periode) | DISETUJUI | room brainstorm, mengikuti irama K-06 per periode |
| D-14 | Data yang sudah diimpor tidak diubah atau dihapus; perubahan kerangka = versi baru; target CPL+periode ganda ditolak | DISETUJUI | R-03, perbaikan S-03 |
| D-15 | Setiap impor punya tombol Periksa (tanpa menyimpan) dan Impor | DISETUJUI | room brainstorm |
| D-16 | Perbaikan kebocoran H01 wajib sebelum peluncuran | DISETUJUI | hasil cek 10 Desember: mahasiswa melihat 185 baris |

---

## 3. Antrean tugas executor

| No | Tugas | Syarat mulai | Status |
|---|---|---|---|
| T-0 | `git init` lokal di `obe-django/` (tanpa remote). `.gitignore` memuat `db.sqlite3`, `uat/*.sqlite3`, `.env`, `backups/`, `.venv/`, `__pycache__/`, `staticfiles/`. Lalu commit awal. | konfirmasi pengguna di room executor | siap |
| T-1 | Baseline: jalankan seluruh tes dan catat hasilnya (terakhir 39 lolos, 26 November). Catat `md5 -q db.sqlite3`. Cek `~/Downloads/Asesmen_CPL_Anonim.xlsx` masih ada, SHA-256 diawali `2210ccc9`. | T-0 | siap |
| T-2 | Perbaikan H01 (`RENCANA-EXECUTOR-KAPRODI.md` bagian 9) | T-1 | siap |
| T-3 | Halaman dan impor Kaprodi K-01 sampai K-06 (`RENCANA-EXECUTOR-KAPRODI.md` bagian 2–8) | T-2 | siap |
| T-4 | UAT Kaprodi (`RENCANA-EXECUTOR-KAPRODI.md` bagian 10) | T-3 | siap |

---

## 4. Batasan untuk executor (wajib)

1. **Jangan pernah menulis ke `obe-django/db.sqlite3`**, termasuk lewat `migrate`. Kerjakan di salinan: `DJANGO_SQLITE_PATH=<salinan> .venv/bin/python manage.py …`. Contoh polanya ada di `uat/jalankan_uat.sh`.
2. Jangan menjalankan `seed_* --reset`, `rebuild_cpl_import`, `replace_domain_seed`, atau perintah apa pun dengan `--apply` terhadap basis data acuan.
3. Jangan menyalin atau membagikan isi `~/Downloads/Asesmen_CPL_Anonim.xlsx`. Itu satu-satunya data nyata. Data UAT harus dummy.
4. Jangan menyentuh `~/Library/...` (Caches, Application Support, dan lainnya) maupun `~/.appdata-backups.noindex`.
5. Alur Dosen Pengampu sudah dibangun (`obe/dosen_import.py`, `DosenFlowTests`). Jangan mengubah `dosen_import.py`, dan seluruh tes harus tetap lolos.
6. Jangan membuat migrasi basis data baru.
7. Jangan menulis password atau email pengguna di berkas mana pun.
