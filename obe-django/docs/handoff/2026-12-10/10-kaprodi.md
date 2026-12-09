# 10 — Room KAPRODI

Keadaan per 10 Desember 2026. **Baca dulu** `00-INDUK.md` §1 (pengguna), §2 (batasan), §15 (koordinasi). Rujukan "INDUK §n" menunjuk ke berkas itu.

Room sebelumnya untuk aktor ini: transkrip `36826ff4-…` (26 Nov–9 Des) dan room utama `971e3083-…` (lihat INDUK §0).

---

## 1. Peran dan batas

- **Tanggung jawab** (SRS 3): kurikulum, profil lulusan, CPL, mata kuliah dan SKS, bobot mata kuliah terhadap CPL, ambang dan target. Kaprodi juga membaca dan menelusuri capaian.
- **Posisi dalam rumus:** Kaprodi menetapkan **penyebut** (bobot, SKS, anggaran 144) (INDUK §4.3). Dosen hanya bisa memetakan CPMK ke bobot yang sudah disetujui Kaprodi.
- **Bukan tugas Kaprodi lagi:** kelas, penugasan dosen, dan peserta. Sejak `rencana-kaprodi-hemat.md` keputusan 1, ini tugas Admin Akademik (LUAR). Asumsi A-01 dibalik (INDUK §6.3).
- **Aturan yang paling menyangkut Kaprodi:** R-01..R-19 (INDUK §4.5); selisih S-01, S-02, S-03, S-05, S-06, S-07 (INDUK §4.6).

## 2. Aksi di activity v2

| ID | Aksi | Realisasi yang direncanakan |
|---|---|---|
| A01, A03, A04, A05, A06 (+ A02, A07 Sistem) | Kurikulum, mata kuliah + SKS, penempatan, CPL, usulan bobot | **UC-13** IMPOR |
| A08, A09 (GPM) | Kecukupan mata kuliah pengukur tiap CPL | Peringatan di pratinjau UC-13 dan syarat di UC-14 |
| A10, A12 (+ A11, A13) | Menyetujui bobot, mengaktifkan kurikulum | **UC-14** TOMBOL Sahkan |
| A14 | Ambang dan target per periode | **UC-12** FORM kecil |
| A15, A16, A17 | Kelas, dosen, peserta | LUAR (Admin Akademik). Activity v2 belum diubah (INDUK §13 butir 3). |
| A48, A49, A50 | Memilih konteks, membaca, menelusuri | **UC-10** ADA (menyerap UC-11) |

## 3. Kebutuhan

| K | Kebutuhan | UC lama (form) | UC baru |
|---|---|---|---|
| K-01 | Mengelola kurikulum | UC-01 | UC-13 (tambah) + UC-14 (aktivasi) |
| K-02 | Mendaftarkan mata kuliah | UC-02 langkah 1 | UC-13 |
| K-03 | Memetakan mata kuliah ke kurikulum | UC-02 langkah 2 | UC-13 |
| K-04 | Membuat CPL | UC-03 | UC-13 |
| K-05 | Menetapkan bobot | UC-04 | UC-13 (usulan) + UC-14 (persetujuan) |
| K-06 | Ambang dan target | draf UC-12 | UC-12 |

- Dokumen kebutuhan Kaprodi milik pengguna ("ANALISIS KEBUTUHAN SISTEM AKTOR KAPRODI") ada di luar repo; teksnya tersalin di transkrip `90c0c68d`.
- Analisis Dosen (`docs/iconix/analisis-kebutuhan-dosen-pengampu.md` §2.2) memakai bobot IF001 → CPL-01 = 0,10 dari KUR-2020 sebagai contoh data Kaprodi.

## 4. Use case

| UC | Nama | Strategi | Status | Dokumen |
|---|---|---|---|---|
| UC-13 | Impor kerangka kurikulum | IMPOR | **Draf**, menunggu persetujuan pengguna | `docs/iconix/draf-UC13-impor-kerangka-kurikulum.md` |
| UC-14 | Sahkan kurikulum | TOMBOL | **Draf**, menunggu persetujuan | `docs/iconix/draf-UC14-sahkan-kurikulum.md` |
| UC-12 | Tetapkan ambang dan target CPL | FORM | **Draf** (teks); brief robustness dan sequence ada | `docs/iconix/brief-robustness-UC12/README.md` bagian 0 |
| UC-10 | Lihat dan telusuri capaian CPL | ADA | Teks UC-10 dan UC-11 perlu digabung | `docs/iconix/02-spesifikasi-use-case.md` |
| UC-01..UC-04, UC-11 | Versi form | — | Dipensiunkan setelah UC-13/14 disetujui; **nomornya tidak dipakai ulang** | `02-spesifikasi-use-case.md` |

Ringkasan UC-13:
- **Alur utama:**
  1. Kaprodi mengunggah berkas.
  2. Sistem memeriksa sheet dan kolom, serta memastikan berkas yang sama belum pernah diterapkan.
  3. Sistem memeriksa aturan setiap baris.
  4. Sistem menampilkan pratinjau: jumlah baris, galat per baris, dan CPL tanpa mata kuliah pengukur.
  5. Kaprodi menekan Terapkan.
  6. Sistem menyimpan semuanya sekaligus (kurikulum belum aktif, bobot berstatus usulan, beserta asal data).
  7. Sistem menampilkan daftar dan konfirmasi.
- **Alternatif:**
  - A1 sheet atau kolom tidak lengkap
  - A2 berkas sudah pernah diterapkan
  - A3 ada baris yang galat, termasuk kurikulum yang sudah disahkan; Terapkan tidak tersedia
  - A4 CPL tanpa mata kuliah pengukur: peringatan saja
  - A5 batal
  - A6 gagal simpan, tanpa data sebagian
  - A7 kurikulum belum disahkan: berkas baru **menggantikan** isinya
- **Template** (6 sheet):
  - Kurikulum (kode, versi, anggaran_poin)
  - ProfilLulusan (kode, pernyataan)
  - CPL (kode, pernyataan)
  - PetaProfil (kode_cpl, kode_profil, alasan)
  - MataKuliah (kode, nama, sks, semester)
  - Bobot (kode_mk, kode_cpl, bobot, alasan)

Ringkasan UC-14:
- **Alur:**
  1. Kaprodi memilih kurikulum yang belum aktif.
  2. Sistem menampilkan ringkasan dan cakupan.
  3. Kaprodi mengisi angkatan dan menekan Sahkan.
  4. Sistem memeriksa: kurikulum belum aktif, setiap CPL punya mata kuliah pengukur, dan angkatan belum memakai kurikulum lain.
  5. Sistem menyetujui semua bobot, mengaktifkan kurikulum, dan menautkan angkatan sekaligus, beserta penyetuju dan waktunya.
  6. Sistem menampilkan konfirmasi.
- **Alternatif:** A1 sudah aktif, A2 ada CPL tanpa pengukur, A3 angkatan sudah memakai kurikulum lain, A4 gagal simpan.
- **Rancangan yang dipakai ulang:** `cek_belum_aktif()` dan `aktifkan()` dari sequence aktivasi; `cek_belum_disetujui()` dan `setujui()` dari sequence K-05 langkah 2. Entity tambahan: `Cohort`.

## 5. Artefak ICONIX Kaprodi

### 5.1 Yang sudah ada (berbasis form)

Isi lengkap simbol dan pesan ada di `docs/iconix/HANDOFF-KAPRODI-2026-11-26.md` bagian 7. Ringkasnya:

| K | Robustness | Sequence (operasi utama) |
|---|---|---|
| K-01 tambah | Gambar pengguna: `brief-sequence-UC01/referensi-robustness-1.png`. Disarankan mengganti 4 label: "Periksa aturan model" → "Periksa aturan kurikulum", dan seterusnya. | `brief-sequence-UC01/` v2: `cek_terdaftar`, `cek_kode_unik`, `«create» buat`, `simpan`, `tampilkan` |
| K-01 aktivasi | `brief-robustness-UC01-aktivasi/` | `brief-sequence-UC01-aktivasi/`: `cek_belum_aktif`, `aktifkan`, `simpan` |
| K-02 + K-03 | `brief-robustness-UC02/` | `brief-sequence-UC02/` v2 (pesan 1–10 dan 11–21) |
| K-04 | `brief-robustness-UC03/` | `brief-sequence-UC03/` |
| K-05 | `brief-robustness-UC04/` v2 | `brief-sequence-UC04/` v2 (usulkan; setujui) |
| K-06 | `brief-robustness-UC12/` | `brief-sequence-UC12/` |
| Class | — | `brief-class-kaprodi/`: 10 entity, 2 enumerasi, 16 asosiasi, 31 operasi; 14 boundary |

Semua berstatus PASS WITH DOCUMENTED ASSUMPTIONS. Konvensinya ada di INDUK §9.1.

### 5.2 Yang belum ada

| Artefak | Catatan |
|---|---|
| Robustness dan sequence UC-13 | Boundary: Form Unggah Kerangka Kurikulum, Pratinjau Impor, Daftar Kurikulum. Entity: Program, Curriculum, GraduateProfile, CplProfileMap, Cpl, Course, CurriculumCourse, CourseCplMap. Pengolah impor boleh menjadi control class bila ada alasan tertulis, karena ia mengoordinasikan banyak entity dalam satu transaksi (master context §9). |
| Robustness dan sequence UC-14 | Pakai ulang operasi aktivasi dan persetujuan; tambah `Cohort` |
| Robustness dan sequence UC-10 | Mengikuti halaman yang sudah ada (dashboard, matriks, jejak) |
| Pembaruan class diagram | Tambah GraduateProfile, CplProfileMap, Cohort, dan boundary impor. Lakukan sekali di akhir. |
| Pembaruan `01-use-case.puml` dan `02-spesifikasi-use-case.md` | Berkas bersama (INDUK §15) |

Brief form lama **jangan dihapus**. Simpan sebagai `README-v2-form.md` ketika penggantinya selesai.

## 6. Implementasi

| Hal | Keadaan |
|---|---|
| Form, impor, atau tombol Kaprodi | **Belum ada.** Semua lewat Admin superuser (S-01). |
| Membaca | Dashboard `/`, `/matriks/`, `/students/…`, `/classes/<id>/` (nilai dan hasil terlihat; tombol Hitung capaian), `/achievement/<id>/`, `/cqi/` |
| `/tables/` | Hanya superuser (koreksi atas handoff lama, INDUK §14) |
| Model yang sudah tersedia | `Curriculum` (status, `approved_at`, `total_points`), `GraduateProfile`, `CplProfileMap`, `Cohort` → `Curriculum`, `CourseCplMap` (status), `OutcomeTarget` |
| Importer workbook | **Tidak bisa dipakai ulang begitu saja** (T-04, INDUK §10.6). UC-13 butuh importer baru yang meniru polanya: dry-run, sidik berkas, satu transaksi, asal data. Pola terdekat: `obe/dosen_import.py`. |
| Penguncian Admin | `frozen()` mengunci baris berversi yang sudah Approved/Active; `outcome_target` terkunci begitu dibuat (S-03) |

Data acuan Kaprodi (INDUK §10.5):
- 3 kurikulum, semuanya Approved.
- 19 CPL; 4 profil lulusan; 6 peta profil.
- 44 mata kuliah; 54 penempatan; 66 bobot, semuanya Approved, tanpa pengusul atau penyetuju.
- 197 target dengan ambang 70 dan 60 bercampur.

## 7. Urutan kerja yang disarankan (dari `rencana-kaprodi-hemat.md` §3)

Dokumen:
1. Minta pengguna menyetujui teks UC-13 dan UC-14.
2. Brief robustness UC-13, lalu sequence UC-13.
3. Brief robustness dan sequence UC-14.
4. Gabungkan teks UC-10 dan UC-11, lalu buat robustness dan sequence-nya.
5. Perbarui class diagram, `01-use-case.puml`, dan `02-spesifikasi-use-case.md` sekali di akhir.

Kode (berkas bersama, ikuti INDUK §15):

6. Halaman unggah, pratinjau, dan terapkan UC-13. Modul baru disarankan `obe/kaprodi_import.py`.
7. Tombol Sahkan UC-14.
8. Form ambang dan target UC-12.
9. Template Excel contoh dengan data dummy. Tes dan UAT menyalin pola `uat/`.

## 8. Pertanyaan terbuka

1. Persetujuan teks UC-13, UC-14, dan UC-12.
2. Label gambar robustness K-01 milik pengguna: diganti?
3. UC-13 R-02/R-06/R-07/R-10/R-12/R-13 masih "perlu konfirmasi"; SKS > 0?
4. Bobot dinyatakan dalam satuan apa (angka mentah atau persen)?
5. Bagaimana mengoreksi target yang salah (S-03)? Ambang 60 atau 70 (S-04)?
6. Activity v2: pindahkan A15–A17 ke Admin Akademik? Tambahkan aksi profil lulusan? (Berkas bersama.)
7. Apakah CPL punya status sendiri?

## 9. Jejak balik

| Butuh | Lihat |
|---|---|
| Domain, rumus, aturan | INDUK §4 |
| Proses end-to-end dan ID aksi | INDUK §6; `docs/iconix/brief-activity-proses-bisnis/` |
| Register UC dan artefak | INDUK §8, §9 |
| Isi lengkap brief form Kaprodi | `docs/iconix/HANDOFF-KAPRODI-2026-11-26.md` bagian 4–7 |
| Rencana hemat dan alasan keputusan | `docs/iconix/rencana-kaprodi-hemat.md`; transkrip `36826ff4` |
| Kebutuhan Kaprodi asli | Transkrip `90c0c68d` (tempelan "ANALISIS KEBUTUHAN SISTEM AKTOR KAPRODI") |
| Keterkaitan dengan Dosen | `20-dosen-pengampu.md` §1 (Dosen bergantung pada K-02, K-05, K-06) |

## 10. Log sesi

| Tanggal | Room | Perubahan | Berkas | Tes |
|---|---|---|---|---|
| 26 Nov | `36826ff4` | Rencana hemat, draf UC-13, draf UC-14 | `docs/iconix/rencana-kaprodi-hemat.md`, `draf-UC13-…`, `draf-UC14-…` | — |
| | | *(isi baris baru setiap sesi)* | | |
