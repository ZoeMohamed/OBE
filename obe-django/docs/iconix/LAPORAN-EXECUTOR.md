# LAPORAN EXECUTOR — Kaprodi

Ditulis oleh **Kaprodi executor room**. Satu baris per langkah. Acuan: `KEPUTUSAN-MVP.md` bagian 3 dan `RENCANA-EXECUTOR-KAPRODI.md`.

## Log langkah

| Tanggal | Tugas | Hasil | Bukti |
|---|---|---|---|
| 10 Des | T-1 baseline | 39 tes lolos (`manage.py test obe`, DB diarahkan ke salinan di scratchpad) | `Ran 39 tests … OK` |
| 10 Des | T-1 baseline | md5 `db.sqlite3` acuan = `194af59863f796a59e8dd48958095a45` (terakhir berubah 20 Nov 10:04); tidak berubah setelah tes | `md5 -q db.sqlite3` |
| 10 Des | T-1 baseline | `~/Downloads/Asesmen_CPL_Anonim.xlsx` masih ada; SHA-256 diawali `2210ccc92d0c` (cocok) | `shasum -a 256` |
| 10 Des | T-1 baseline | H01 masih bocor: mahasiswa sintetis melihat 185 baris `/matriks/`, 184 di luar cakupan; skrip keluar dengan kode 1 | `reproduce_import_scope.py --db <salinan>` |
| 10 Des | T-0 | Diputuskan pengguna: **tidak** `git init`; commit lokal di repo `research-system` yang sudah ada, path eksplisit, tanpa push (M-01 pilihan 1). | — |
| 10 Des | cadangan | Berkas bersama disalin ke `backups/kode-sebelum-kaprodi-20261210/` (views, services, tests, context_processors, urls, base.html) | commit `01278ec` |
| 10 Des | T-2 H01 | `services.imported_dashboard_snapshot` dapat parameter opsional `student_ids`; `views._imported_cpl_context` mengirimnya bila pengguna bukan superuser dan bukan KAPRODI/GPM program dataset. Kaprodi/GPM tidak berubah. | `reproduce_import_scope.py --db <salinan>` → exit 0 (1 baris, 0 di luar cakupan); tes 12 `KaprodiFlowTests.test_12_…`; 40 tes lolos |
| 10 Des | T-3 Kaprodi K-01..K-06 | Modul baru `obe/kaprodi_import.py` (template, parser, `import_curriculum_workbook`, `import_target_workbook`, parameter `terapkan`) dan `obe/kaprodi_views.py`; template `curriculum_list.html`, `curriculum_detail.html`; 6 URL `/kurikulum/…`; menu "Kurikulum" (`can_curriculum`). Berkas bersama yang diubah: `config/urls.py`, `obe/context_processors.py`, `templates/obe/base.html`, `obe/tests.py`. `dosen_import.py` tidak diubah. | 51 tes lolos (39 lama + 12 `KaprodiFlowTests`); uji mutasi (rollback Periksa dan aturan bobot > 0 dirusak di salinan) → 3 tes gagal sesuai harapan; `makemigrations --check` tidak ada perubahan; md5 DB acuan tetap `194af598…` |
| 10 Des | T-3 perbaikan | Bobot di halaman detail tampil tanpa nol di belakang koma (0,1 bukan 0,1000) | 51 tes lolos |
| 10 Des | T-4 UAT | `uat/UAT-kaprodi.md`, `uat/buat_berkas_kaprodi.py`, `uat/arsip-excel-lama/kerangka-uat.xlsx`, `uat/arsip-excel-lama/kerangka-salah.xlsx`, `uat/arsip-excel-lama/target-uat.xlsx` (semua dummy). Skenario 1–7, P1–P4, dan H1–H3 dijalankan executor dengan akun login asli (`kaprodi`, `gpm`, `dosen`, `mahasiswa`) lewat Django test client pada salinan baru `db.sqlite3` di scratchpad: **semua sesuai hasil yang diharapkan**. Pengguna belum mencoba lewat browser. | Lihat bagian Laporan akhir |

## Masalah yang butuh keputusan

### M-01 — T-0 `git init` bertabrakan dengan repo yang sudah ada

**Temuan:** `research-system/` sudah menjadi repo git sejak 10 Des 02:12 (commit `4511f48` "im tired", cabang `main`, remote `origin` = GitHub `ZoeMohamed/OBE`). `obe-django/` sudah terlacak di dalamnya (293 berkas). `db.sqlite3`, `.env`, dan `.venv/` **tidak** terlacak karena `obe-django/.gitignore` sudah memuat `*.sqlite3`, `.env`, dan `.venv/`. Folder `backups/` dan berkas `uat/*.xlsx` ikut terlacak.

**Pilihan:**
1. **Pakai repo yang sudah ada (disarankan).** Tidak menjalankan `git init`. Commit lokal hanya untuk berkas milik executor (`obe-django/obe/`, `templates/`, `config/`, `uat/`, `LAPORAN-EXECUTOR.md`), dengan path eksplisit supaya berkas room brainstorm yang belum di-commit tidak ikut. **Tidak push** kecuali pengguna minta.
2. `git init` di `obe-django/` sesuai rencana. Akibatnya terbentuk repo bersarang: repo induk akan melihat `obe-django/` sebagai *embedded repository*, sehingga riwayat terpecah dan berisiko saat push.

**Rekomendasi:** pilihan 1.

## Penyimpangan dari rencana (T-3)

| No | Rencana | Yang dibangun | Alasan |
|---|---|---|---|
| P-01 | Views di `obe/views.py` | Views di modul baru `obe/kaprodi_views.py`; `views.py` hanya disentuh untuk H01 | Mengurangi perubahan berkas bersama; room lain (Dosen Wali) aktif bersamaan |
| P-02 | AuditLog `ImportTargetCpl` berisi `curriculum` **dan** `formula` (§6) | Hanya `curriculum`; id formula dicatat di snapshot `after.formula` | Constraint `audit_log_check_0` mewajibkan tepat satu acuan. Dua acuan akan gagal disimpan. |
| P-03 | `periode` sama dengan `Period.code` | Dicocokkan tanpa membedakan huruf besar-kecil dan spasi ganda; yang disimpan tetap `Period` aslinya | Mengurangi galat ketik di Excel; aturannya sama |
| P-04 | Bagian K-06: tabel CPL × periode | Satu baris per (periode, CPL): ambang, target, formula, penetap, waktu | Tanpa JavaScript, tetap terbaca bila periode banyak |
| P-05 | — | CPL kurikulum = versi terbaru per kode (template target, impor target, halaman detail) | Model `Cpl` berversi; data acuan semuanya versi 1 |
| P-06 | Pesan peringatan | Tampil sebagai `notice warning` (warna sama dengan sukses) dengan awalan "Peringatan:"; di halaman detail peringatan K-05 memakai gaya merah `notice error` | `static/obe/app.css` (berkas bersama) tidak diubah |

## Laporan akhir

| Butir definisi selesai (RENCANA §0) | Hasil |
|---|---|
| 1. Kaprodi mengerjakan K-01..K-06 tanpa Admin/terminal | Ya: menu Kurikulum, impor kerangka (K-01..K-05), impor target (K-06) |
| 2. Hasil K-01..K-06 terlihat di satu halaman | Ya: `/kurikulum/<pk>/`, enam bagian berlabel K-xx |
| 3. H01 tertutup | Ya: `reproduce_import_scope.py` exit 0 di salinan kerja dan salinan UAT. Matriks workbook angkatan 2022: kaprodi 185, gpm 185, dosen 10 (kelas yang diajar), wali 0, mahasiswa seed 0 |
| 4. Seluruh tes lolos + tes baru | 51 lolos (39 lama termasuk `DosenFlowTests` + 12 `KaprodiFlowTests`) |
| 5. UAT lolos di salinan | Ya, dijalankan executor (lihat log T-4). Centang ☐ di `UAT-kaprodi.md` untuk pengguna |
| 6. `db.sqlite3` tidak berubah | md5 sebelum = sesudah = `194af59863f796a59e8dd48958095a45` |
| 7. Tidak ada migrasi baru | `makemigrations --check`: No changes detected |

Commit lokal (tanpa push): `01278ec` baseline, `99a9b63` H01, `1b97815` K-01..K-06, ditambah commit UAT ini.

### Catatan untuk room brainstorm

1. D-05: teks UC-13 perlu disesuaikan dengan yang dibangun (status langsung sah, Periksa/Impor, tanpa A7 "menggantikan isi"), dan UC untuk impor target K-06 belum ada teksnya.
2. CPL hasil impor berstatus `Active` (D-12). Data acuan mencampur `Active` (15) dan `Approved` (4); keduanya tetap tampil apa adanya.
3. Penyimpangan P-01..P-06 di atas perlu dicerminkan bila diagram robustness/sequence dibuat dari kode ini (terutama P-02: AuditLog target hanya menunjuk kurikulum).
4. Room ini tidak mengubah `dosen_import.py`, `app.css`, `models.py`, atau berkas milik room lain.
