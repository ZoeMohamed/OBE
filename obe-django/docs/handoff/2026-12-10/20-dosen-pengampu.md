# 20 — Room DOSEN PENGAMPU

Keadaan per 10 Desember 2026. **Baca dulu** `00-INDUK.md` §1 (pengguna), §2 (batasan), §15 (koordinasi). Rujukan "INDUK §n" menunjuk ke berkas itu.

Room sebelumnya untuk aktor ini: transkrip `90c0c68d-…` (26 Nov–9 Des). Memori: `alur-dosen-pengampu-excel.md`.

Aktor ini **paling maju**: analisis kebutuhan selesai, kode sudah dibangun, UAT dan tes sudah ada. Yang belum ada adalah **dokumen ICONIX** (use case baru, robustness, sequence, class).

---

## 1. Peran dan batas

- **Tanggung jawab** (SRS 3): menyusun RPS, CPMK, asesmen, dan rubrik; memberi dan merilis nilai; menjadi PIC tindakan CQI.
- **Posisi dalam rumus:** Dosen mengisi **pembilang** (nilai). Penyebutnya milik Kaprodi (INDUK §4.3).
- **Prasyarat dari aktor lain:**

| Prasyarat | Dari |
|---|---|
| Mata kuliah | Kaprodi K-02 |
| Bobot CPL–mata kuliah berstatus Approved | Kaprodi K-05 |
| Ambang dan target | Kaprodi K-06 |
| Kelas, penugasan dosen, peserta | Data dasar (Admin Akademik) |
| RPS berstatus Verified | GPM (`30-gpm.md`) |

- **Batas yang dipaksakan skema:** `CpmkCplMap.course_cpl_map` menunjuk ke baris bobot milik Kaprodi, sehingga dosen tidak bisa membuat pasangan CPL–mata kuliah baru.
- **Pemisahan peran:** penyusun RPS tidak boleh menjadi verifikatornya (SRS 3.1; batasan `rps_check_0`).

## 2. Aksi di activity v2

| ID | Aksi | Realisasi di kode |
|---|---|---|
| A18 | Membuka kelas yang ditugaskan | `/classes/`, `/classes/<id>/` (dibatasi `TeachingAssignment`) |
| A19–A23 | RPS + pertemuan, CPMK + Bloom, pemetaan CPMK–CPL, asesmen + bobot, rubrik | **IMPOR** template RPS (rubrik bawaan dibuat otomatis) |
| A24 (+ A25, A26 Sistem) | Mengajukan RPS | **TOMBOL** Ajukan RPS → `submit_rps` → `check_rps_complete` |
| A30 | Merevisi RPS | Unggah ulang membuat versi Draft baru. Tidak ada alur "dikembalikan GPM" (lihat `30-gpm.md`). |
| A33, A35 | Melaksanakan perkuliahan, memberikan asesmen | LUAR |
| A37, A39 (+ A38) | Memasukkan skor, memeriksa Draft | **IMPOR** template nilai; Draft tampil oranye di halaman kelas |
| A40 (+ A41, A42) | Merilis nilai | **TOMBOL** Rilis semua nilai → `release_class_scores` |
| (A43 pemicu) | Menghitung capaian | **TOMBOL** Hitung capaian (juga untuk GPM dan Kaprodi) |
| A62, A63 | Tindakan CQI, unggah bukti | LUAR / TUNDA (tidak ada unggah bukti) |

## 3. Kebutuhan (`docs/iconix/analisis-kebutuhan-dosen-pengampu.md`, revisi 10 Des)

- **Metode:** penelusuran kunci asing dari `obe_achievement` (CPL-01 = 92,70) sampai akar `obe_program`, dengan pertanyaan "agar baris ini ada, baris apa yang harus ada lebih dulu, dan siapa yang mengisinya?"
- **Penelusuran berhenti** pada tabel milik Kaprodi, data dasar, atau tabel sistem.
- Dua syarat status memunculkan K-11 dan K-13: sistem hanya membaca `rps.status = Verified` dan `score.status = Released`.

| K | Kebutuhan | Tabel |
|---|---|---|
| K-07 | Menyusun RPS kelas | `obe_rps` |
| K-08 | Merumuskan CPMK | `obe_cpmk`, `obe_rps_cpmk` |
| K-09 | Memetakan CPMK ke CPL | `obe_cpmk_cpl_map` (→ `course_cpl_map` Kaprodi) |
| K-10 | Menyusun asesmen dan memetakannya ke CPMK | `obe_assessment`, `obe_assessment_cpmk_map` |
| K-11 | Mengajukan RPS | `obe_rps.status` → Submitted |
| K-12 | Memasukkan nilai | `obe_score` (Draft) |
| K-13 | Merilis nilai | `obe_score.status` → Released |

Yang sengaja tidak diturunkan (bukan prasyarat angka):
- Rencana pertemuan dan Sub-CPMK.
- Rubrik (dibuat otomatis).
- Perkuliahan.
- CQI.
- Pemicu perhitungan.

Contoh angka: CPMK-1 = 93, CPMK-2 = 90, **CPL-01 = 92,70** (§6.12 dokumen itu; sama dengan UAT).

Catatan yang perlu dikonfirmasi (bagian 8 dokumen itu):
- Penomoran K berbeda dari `00-penurunan-kebutuhan.md` nomor 7–10.
- K-11 dimasukkan meskipun verifikasi dianggap bukan prasyarat di penurunan awal.
- Syarat implementasi (16 pertemuan, rubrik) lebih ketat dari syarat bisnis.
- Daftar catatan melompat dari nomor 1 ke 3 dan perlu dirapikan (T-05).

Versi analisis sebelum revisi tersimpan di `backups/analisis-kebutuhan-dosen-pengampu-sebelum-trace-20261210.md`.

## 4. Use case

| UC | Keadaan |
|---|---|
| UC-05 Susun CPMK, UC-06 Kelola asesmen, UC-07 Input nilai, UC-08 Rilis nilai | Teks lama di `02-spesifikasi-use-case.md`, berbasis form. **Tidak cocok** dengan kode sekarang. |
| Usulan baru (memori `alur-dosen-pengampu-excel`) | **Impor RPS kelas** (K-07..K-10), **Ajukan RPS** (K-11), **Impor nilai kelas** (K-12), **Rilis nilai kelas** (K-13). Belum ditulis dan belum bernomor; nomor bebas berikutnya UC-15 (INDUK §8). UC-05..UC-08 dipensiunkan, nomornya tidak dipakai ulang. |

## 5. Artefak ICONIX

| Artefak | Keadaan |
|---|---|
| Analisis kebutuhan | Selesai (revisi 10 Des) |
| Teks use case baru | **Belum** |
| Robustness | **Belum**. Boundary dari kode: Halaman Kelas, Template RPS, Template Nilai, unggah RPS dan nilai. Entity: Rps, Cpmk, RpsCpmk, CpmkCplMap, Assessment, AssessmentCpmkMap, RpsMeeting, Rubric, RubricItem, Score, RubricScore, Enrollment, CourseCplMap. |
| Sequence | **Belum**. Operasi yang ada di kode bisa dipakai sebagai operasi rancangan, misalnya `check_rps_complete`, `submit_rps`, `release_score`, `release_class_scores`. Jangan memakai nama method framework (INDUK §9.1). |
| Class diagram Dosen | **Belum** |
| Activity | Tercakup di activity v2 (INDUK §6) |

Format brief mengikuti Kaprodi; contoh terbaik `docs/iconix/brief-sequence-UC04/README.md`.

## 6. Implementasi (dibangun 26 Nov; cadangan sebelum perubahan di `backups/kode-sebelum-alur-dosen-20261126/`)

| Berkas | Isi |
|---|---|
| `obe/dosen_import.py` | Template dan importer RPS dan nilai |
| `obe/services.py` | `check_rps_complete` (dipisah dari `verify_rps`), **`submit_rps`**, **`release_class_scores`** |
| `obe/views.py` | `class_detail` diperluas, **`class_action`** (`impor_rps`, `ajukan_rps`, `verifikasi_rps`, `impor_nilai`, `rilis_nilai`, `hitung`), **`class_template`** |
| `config/urls.py` | `/classes/<id>/aksi/`, `/classes/<id>/template/<rps\|nilai>/` |
| `templates/obe/class_detail.html` | Penanda 6 langkah, tombol per peran, tabel pemetaan, nilai, dan hasil |
| `obe/tests.py` | `DosenFlowTests` (6 tes) |

**Template RPS** (berkas kelas, unduh dari halaman kelas):
- Sheet yang diisi:
  - RPS (judul)
  - Pertemuan (minggu, materi, metode, menit; tepat 16 baris)
  - CPMK (kode, pernyataan, ranah_bloom, level_bloom 1–6)
  - CPMK_CPL (kode_cpmk, kode_cpl, kontribusi, alasan)
  - Asesmen (kode, nama, jenis, bobot, skor_maks, batas_waktu; total bobot = 1)
  - Asesmen_CPMK (kode_asesmen, kode_cpmk, bobot; per asesmen total 1)
- Ditambah sheet rujukan **Daftar_CPL**, yaitu bobot Kaprodi yang sudah Approved untuk mata kuliah ini.

**Aturan impor RPS:**
- Semua-atau-tidak-sama-sekali; maksimal 30 pesan galat ditampilkan.
- Ditolak bila masih ada RPS Submitted.
- Setiap unggahan membuat **versi baru Draft**; Draft berfungsi sebagai pratinjau.
- CPMK diberi versi per mata kuliah.
- Pemetaan berstatus Approved, asesmen Published.
- **Rubrik bawaan** satu kriteria "Skor total" dibuat otomatis.
- Dicatat di audit (`ImportRPS`, beserta sidik SHA-256).

**Template nilai:**
- Baru tersedia setelah RPS Verified.
- Sheet Nilai (nim, nama, satu kolom per kode asesmen) dan Asesmen (rujukan).

**Aturan impor nilai:**
- NIM harus peserta kelas dan tidak boleh ganda.
- Skor 0–maks; sel kosong dilewati.
- Nilai Released tidak diubah.
- Hasilnya Draft (attempt 1).
- Rubrik berkriteria banyak ditolak.

**Aturan rilis:** `release_class_scores` merilis semua Draft untuk RPS Verified terbaru. Satu nilai gagal, semuanya batal.

## 7. UAT dan tes

- Panduan: `uat/UAT-dosen-pengampu.md`.
- Kelas: K66 (2026-IF006-A Jaringan Komputer).
- Isi: 12 langkah skenario utama dan 5 pemeriksaan peran.
- Jalankan: `sh uat/jalankan_uat.sh --reset` (salinan basis data, port 8001).
- Angka harapan:
  - CPL-01 80%, CPL-02 80%, CPL-03 60% (Not Achieved).
  - CPMK-1 80%, CPMK-2 60% (Not Achieved).
  - Dua CQI baru terbentuk otomatis.
  - 2026IF001: CPL-01 = 92,70.
- Tes otomatis `DosenFlowTests`:
  - `test_full_flow_from_rps_upload_to_cpl_value`
  - `test_rps_import_rejects_bad_weights_and_unapproved_cpl`
  - `test_incomplete_draft_cannot_be_submitted`
  - `test_scores_wait_for_verification_and_stay_in_range`
  - `test_release_is_all_or_nothing`
  - `test_student_sees_class_but_cannot_act`
- Seluruh suite: 39 tes OK (10 Des).

## 8. Yang belum dibangun dan temuan

| Hal | Keadaan |
|---|---|
| GPM mengembalikan RPS dengan catatan (A28, A29) | Belum. Revisi = unggah ulang, tetapi hanya setelah RPS tidak lagi Submitted. Sekarang RPS Submitted tidak bisa dikembalikan, sehingga dosen tertahan bila GPM menolak. Lihat `30-gpm.md`. |
| Impor rubrik berkriteria banyak | Belum; nilai untuk rubrik berkriteria banyak ditolak |
| Unggah bukti tindakan CQI (A63) | Belum (TUNDA) |
| Impor langsung dari ekspor SIAP | Pengembangan berikutnya (analisis §9) |
| Selisih 92,25 vs 92,70 di detail mahasiswa | Temuan lama T-01 (INDUK §10.6), bukan akibat alur ini |

## 9. Pertanyaan terbuka

1. Penomoran dan teks use case baru Dosen (usulan mulai UC-15).
2. Apakah K-11 tetap kebutuhan Dosen meskipun penurunan awal menganggap verifikasi bukan prasyarat?
3. Apakah syarat 16 pertemuan dan rubrik dipertahankan di rancangan, atau dicatat sebagai [I] saja?
4. Siapa pemicu resmi Hitung capaian (A-08)?
5. Perlukah alur "dikembalikan GPM" dibangun sekarang? (Menyangkut room GPM.)

## 10. Urutan kerja yang disarankan

1. Rapikan catatan bagian 8 analisis (penomoran 1→3).
2. Tulis teks use case Dosen baru (4 UC), minta persetujuan, lalu catat nomornya di INDUK §8 lewat room utama.
3. Brief robustness dan sequence per UC, mengikuti operasi yang sudah ada di kode.
4. Class diagram Dosen (entity dari §5, operasi dari sequence).
5. Perbarui `01-use-case.puml` dan `02-spesifikasi-use-case.md` (berkas bersama, INDUK §15).

## 11. Jejak balik

| Butuh | Lihat |
|---|---|
| Domain, rumus, aturan alur Dosen | INDUK §4.3, §4.5 |
| ID aksi | INDUK §6.2 |
| Kode dan alamat | INDUK §10.1–§10.3 |
| Alasan desain impor dan rubrik bawaan | Transkrip `90c0c68d`; memori `alur-dosen-pengampu-excel.md` |
| Data Kaprodi yang dipakai | `10-kaprodi.md` §6 |
| Langkah GPM di tengah alur | `30-gpm.md` §2 |

## 12. Log sesi

| Tanggal | Room | Perubahan | Berkas | Tes |
|---|---|---|---|---|
| 26 Nov | `90c0c68d` | Alur Excel dan tombol K-07..K-13, UAT | §6, `uat/` | 39 OK |
| 10 Des | `90c0c68d` | Analisis kebutuhan ditulis ulang dengan penelusuran kunci asing | `docs/iconix/analisis-kebutuhan-dosen-pengampu.md` | — |
| | | *(isi baris baru setiap sesi)* | | |
