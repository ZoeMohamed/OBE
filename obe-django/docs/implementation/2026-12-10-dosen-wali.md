# Trace gap dan implementasi Dosen Wali

> **Pembaruan 10 Desember 2026 (setelah bimbingan).** Yang berlaku sekarang ada di [kontrak 6 use case](../iconix/kontrak-6-use-case/README.md). Perubahan untuk Dosen Wali:
> - **K15:** wali tidak lagi membuka halaman kelas atau RPS. `/classes/` kosong, `/classes/<id>/` dan template nilai menjadi **404** (sebelumnya halaman kelas tampil tanpa nilai, template 403). Aturannya ada di `class_pages_for` (`permissions.py`).
> - Radar, matriks, dan jejak capaian mahasiswa bimbingan tetap terbaca.
> - Menu wali: Radar CPL, Radar Mahasiswa, Matriks CPL.
> - Tabel di bawah adalah catatan sebelum bimbingan.

Tanggal: 10 Desember 2026. Aplikasi: `obe-django`. Acuan kebutuhan: [analisis-kebutuhan-dosen-wali.md](../iconix/analisis-kebutuhan-dosen-wali.md) (K-14, K-15), activity v2 (A51, keputusan D09, A52), handoff [40-dosen-wali.md](../handoff/2026-12-10/40-dosen-wali.md).

Cadangan sebelum perubahan: `backups/kode-sebelum-wali-20261210/`. Basis data acuan tidak ditulis; pengukuran memakai salinan.

## 1. Trace aksi → implementasi sebelum pekerjaan

Diukur dengan login `wali` (U04) pada salinan basis data.

| Aksi | Route / kode | Keadaan | Gap |
|---|---|---|---|
| K-14 / A51 Melihat daftar bimbingan | `/students/` → `views.students` → `students_for()` | Tepat 10 bimbingan aktif (2026IF001–010); perwalian berakhir tidak tampil | **Tidak ada status CPL**; wali harus membuka mahasiswa satu per satu |
| K-15 / A51 Melihat capaian | `/students/<nim>/cpl/` → `build_student_cpl_profile` / `build_imported_student_profile` | Radar, nilai, mata kuliah pembentuk; label metode poin dan tautan snapshot sudah ada (tahap A Dosen) | Penanda hanya pada **nilai MK ≤ 60**, bukan pada **CPL terhadap ambang CPL** |
| D09 Ada CPL di bawah ambang? | — | Wali membandingkan sendiri | **Tidak didukung** |
| A52 Memberi saran | — | LUAR (rancangan) | Disengaja; menyimpan saran memerlukan tabel baru (migrasi), di luar batas |
| Batas akses | `permissions.py`, `views.py` | Mahasiswa lain 404; CQI, bukti, template nilai, tombol kelas 403 | Tidak ada |
| H01 data impor | `imported_dashboard_snapshot`, `matrix` | `reproduce_import_scope.py`: `out_of_scope_detected: false` (diperbaiki commit `99a9b63`) | **Tertutup** |
| Data demo | basis data acuan | Bimbingan aktif belum punya capaian; 185 mahasiswa workbook belum punya wali | Data, bukan kode (lihat bagian 4) |

## 2. Implementasi

| Gap | Perubahan | Berkas |
|---|---|---|
| D09 di detail | `annotate_cpl_thresholds(profile)`: ambang per CPL dari snapshot CPL terbaru (`Achievement.target`), atau ambang dataset impor, atau target CPL terbaru; CPL tanpa ambang tidak ditandai. Rumus tidak berubah. Banner "Perlu perhatian: CPL… < ambang …" dan lencana per CPL | `obe/services.py`, `obe/views.py` (`student_cpl_detail`), `templates/obe/student_cpl_detail.html` |
| K-14 tanpa status | `student_attention(student)` memakai profil yang sama dengan detail; kolom **Status CPL** (belum ada capaian / perlu perhatian + kode CPL / semua ≥ ambang / ambang belum tersedia) dan nilai CPL terendah | `obe/services.py`, `obe/views.py` (`students`), `templates/obe/students.html` |
| Menemukan mahasiswa berisiko | Filter **Hanya mahasiswa dengan CPL di bawah ambang** (`?perhatian=1`), ikut dibawa ke pagination | sama |

Tidak ada model, migrasi, atau route baru.

## 3. Verifikasi (10 Des)

Tes `DosenWaliTests` di `obe/tests.py` (alur K66 sampai Hitung, lalu login wali):

| Tes | Hasil |
|---|---|
| `test_k14_list_shows_only_active_advisees_and_empty_status_before_calculation` | Lolos: 10 bimbingan, "Belum ada capaian", 2020IF001 tidak tampil |
| `test_k14_status_column_and_attention_filter` | Lolos: 2026IF007 → CPL-01, CPL-02, CPL-03; filter memuat 2026IF007 dan 2026IF010, tidak memuat 2026IF001 |
| `test_k15_detail_marks_cpl_below_threshold` | Lolos: ambang 70 dari snapshot; banner dan lencana tampil; 2026IF001 "Semua CPL … mencapai ambang" |
| `test_wali_boundaries` | Lolos: 404 mahasiswa lain, 403 CQI dan template nilai, tanpa tabel nilai, Hitung ditolak |
| `test_imported_profile_uses_dataset_threshold_and_unknown_is_not_flagged` | Lolos: ambang dataset dipakai; ambang tak diketahui tidak ditandai |

| Pemeriksaan | Hasil |
|---|---|
| `manage.py test obe` | **72 tes lolos** |
| `manage.py check` | Tanpa masalah |
| `makemigrations --check --dry-run` | No changes detected |
| SHA-256 `db.sqlite3` | `b5ae1208…` sebelum dan sesudah |
| Waktu `/students/?perhatian=1` (salinan) | wali 0,01 s; kaprodi ±260 mahasiswa 2,3 s |

## 4. Yang tetap terbuka

| Hal | Status | Alasan |
|---|---|---|
| A52 saran tersimpan di sistem | LUAR | Perlu tabel baru dan keputusan siapa boleh membaca saran |
| Perwalian untuk 185 mahasiswa workbook | Data dasar | Diisi pengelola akademik; aman dilakukan karena H01 sudah tertutup |
| Demo wali dengan basis data acuan | Jalankan UAT Dosen sampai Hitung lebih dulu | Bimbingan aktif belum punya capaian |
| Filter untuk cakupan besar | Diterima untuk MVP | Menghitung profil per mahasiswa; 2,3 s untuk ±260 mahasiswa |
| Angka gabungan (metode poin) vs snapshot kelas | Keputusan domain | Diberi label dan tautan, tidak disamakan |
| Uji browser manual (desktop dan mobile) | Belum | `sh uat/jalankan_uat.sh --reset`, alur dosen sampai Hitung, lalu login `wali` |
