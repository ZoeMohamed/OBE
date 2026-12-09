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

- Kaprodi **tidak** mengisi kerangka kurikulum sendiri secara end-to-end. Data ditarik sekali dari sumber yang sudah ada (workbook asesmen, ekspor SIAKAD, dokumen kurikulum prodi), lalu Kaprodi memeriksa dan menyetujui.
- Jalur data MVP adalah jalur workbook. Pembacaannya sudah berjalan: dashboard, matriks, dan detail mahasiswa angkatan 2022.
- Perubahan data dilakukan dengan mengunggah ulang file master: pratinjau perbedaan, lalu diterapkan sebagai versi baru. Hasil lama tidak boleh berubah diam-diam (SRS 10 dan 11).

---

## 2. Daftar keputusan

| ID | Keputusan | Status | Sumber |
|---|---|---|---|
| D-01 | Dokumen ICONIX Kaprodi beralih dari form per entity ke strategi impor | DISETUJUI | pengguna, 26 November |
| D-02 | Revisi kerangka kurikulum dilakukan dengan unggah ulang selama belum disahkan | DISETUJUI | pengguna, 26 November |
| D-03 | Mata kuliah lama dipakai ulang bila kode, nama, dan SKS sama | DISETUJUI | pengguna, 26 November |
| D-04 | Kerja dibagi ke dua room: brainstorm dan executor | DISETUJUI | pengguna, 10 Desember |
| D-05 | Teks UC-13 Impor kerangka kurikulum (`draf-UC13-impor-kerangka-kurikulum.md`) | MENUNGGU | — |
| D-06 | Teks UC-14 Sahkan kurikulum (`draf-UC14-sahkan-kurikulum.md`) | MENUNGGU | — |
| D-07 | Pilihan MVP: (1) tambal data + persetujuan di luar sistem, (2) tambal data + tombol Sahkan, atau (3) tarik nilai semua angkatan dari SIAKAD | MENUNGGU | saran room brainstorm: (2) |
| D-08 | Sumber data yang tersedia: ekspor SIAKAD (MK + SKS, nilai), dokumen kurikulum (pernyataan CPL, matriks CPL–MK), workbook angkatan lain | MENUNGGU jawaban pengguna | — |
| D-09 | Perubahan yang tidak mengubah angka (salah ketik pernyataan CPL, nama MK) boleh langsung diganti dengan log; perubahan yang mengubah angka menjadi versi baru | MENUNGGU | saran room brainstorm |
| D-10 | Keputusan di `rencana-kaprodi-hemat.md` bagian 4 (kelas bukan tugas Kaprodi, Sahkan satu tombol, UC-11 digabung ke UC-10, profil lulusan masuk template, UC-12 tetap form) | MENUNGGU | saran room brainstorm |

---

## 3. Antrean tugas executor

| No | Tugas | Syarat mulai | Status |
|---|---|---|---|
| T-0 | `git init` lokal di `obe-django/` (tanpa remote). `.gitignore` memuat `db.sqlite3`, `uat/*.sqlite3`, `.env`, `backups/`, `.venv/`, `__pycache__/`, `staticfiles/`. Lalu commit awal. | konfirmasi pengguna di room executor | siap |
| T-1 | Baseline: jalankan seluruh tes dan catat hasilnya (terakhir tercatat 39 tes lolos, 26 November). Cek `~/Downloads/Asesmen_CPL_Anonim.xlsx` masih ada dan SHA-256 diawali `2210ccc9`. Hanya baca. | T-0 | siap |
| T-2 | Tombol Sahkan kurikulum (UC-14) | D-06 dan D-07 = pilihan (2) | tunggu |
| T-3 | Tambal SKS dan pernyataan CPL dari sumber nyata | D-07 dan D-08 | tunggu |
| T-4 | Impor kerangka kurikulum dengan pratinjau perbedaan (UC-13) | D-05 dan D-09 | tunggu |

---

## 4. Batasan untuk executor (wajib)

1. **Jangan pernah menulis ke `obe-django/db.sqlite3`**, termasuk lewat `migrate`. Kerjakan di salinan: `DJANGO_SQLITE_PATH=<salinan> .venv/bin/python manage.py …`. Contoh polanya ada di `uat/jalankan_uat.sh`.
2. Jangan menjalankan `seed_* --reset`, `rebuild_cpl_import`, `replace_domain_seed`, atau perintah apa pun dengan `--apply` terhadap basis data acuan.
3. Jangan menyalin atau membagikan isi `~/Downloads/Asesmen_CPL_Anonim.xlsx`. Itu satu-satunya data nyata.
4. Jangan menyentuh `~/Library/...` (Caches, Application Support, dan lainnya) maupun `~/.appdata-backups.noindex`.
5. Alur Dosen Pengampu sudah dibangun (`obe/dosen_import.py`, `DosenFlowTests`). Jangan merusaknya: seluruh tes harus tetap lolos.
6. Sequence ICONIX adalah rancangan *to-be*. Bila kode harus menyimpang dari brief, catat di `LAPORAN-EXECUTOR.md`.
7. Jangan menulis password atau email pengguna di berkas mana pun.
