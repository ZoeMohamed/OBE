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

## Masalah yang butuh keputusan

### M-01 — T-0 `git init` bertabrakan dengan repo yang sudah ada

**Temuan:** `research-system/` sudah menjadi repo git sejak 10 Des 02:12 (commit `4511f48` "im tired", cabang `main`, remote `origin` = GitHub `ZoeMohamed/OBE`). `obe-django/` sudah terlacak di dalamnya (293 berkas). `db.sqlite3`, `.env`, dan `.venv/` **tidak** terlacak karena `obe-django/.gitignore` sudah memuat `*.sqlite3`, `.env`, dan `.venv/`. Folder `backups/` dan berkas `uat/*.xlsx` ikut terlacak.

**Pilihan:**
1. **Pakai repo yang sudah ada (disarankan).** Tidak menjalankan `git init`. Commit lokal hanya untuk berkas milik executor (`obe-django/obe/`, `templates/`, `config/`, `uat/`, `LAPORAN-EXECUTOR.md`), dengan path eksplisit supaya berkas room brainstorm yang belum di-commit tidak ikut. **Tidak push** kecuali pengguna minta.
2. `git init` di `obe-django/` sesuai rencana. Akibatnya terbentuk repo bersarang: repo induk akan melihat `obe-django/` sebagai *embedded repository*, sehingga riwayat terpecah dan berisiko saat push.

**Rekomendasi:** pilihan 1.
