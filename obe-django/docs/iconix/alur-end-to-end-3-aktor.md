# ALUR END-TO-END PENGUKURAN CPL — KAPRODI, DOSEN PENGAMPU, DOSEN WALI

> Menyatukan tiga analisis kebutuhan menjadi satu alur:
> - `analisis-kebutuhan-kaprodi.md` (K-01 sampai K-06)
> - `analisis-kebutuhan-dosen-pengampu.md` (K-07 sampai K-13)
> - `analisis-kebutuhan-dosen-wali.md` (K-14 dan K-15)
>
> Representasi BPMN-nya ada di `bpmn-alur-end-to-end/README.md`. Keadaan kode per aksi ada di `trace-kebutuhan-vs-kode.md`.

## 1. Pertanyaan Utama

**Bagaimana CPL mahasiswa diukur dari awal sampai terbaca oleh Dosen Wali?**

Ketiga analisis menjawab pertanyaan yang sama dari sudut aktor masing-masing:
- **Kaprodi** menyiapkan kerangka pengukuran.
- **Dosen Pengampu** mengisi kerangka itu dengan nilai yang sah.
- **Dosen Wali** membaca hasilnya untuk mahasiswa bimbingannya.

Dokumen ini menyambung ketiganya menjadi satu urutan aksi. Dengan begitu terlihat aksi mana yang menyerahkan data ke aksi berikutnya, dan di mana alur bergantung pada aktor lain (GPM, sistem, data dasar).

## 2. Logika Penyambungan

Setiap analisis berhenti di data milik aktor lain ("■ berhenti"). Titik berhenti itu adalah **titik serah-terima**. Penyambungan dilakukan dengan pertanyaan:

> "Data apa yang diserahkan aktor ini, dan aksi siapa yang membutuhkannya berikutnya?"

| Titik serah-terima | Diserahkan oleh | Dipakai oleh | Data |
|---|---|---|---|
| S1 | Kaprodi K-02, K-05 | Dosen K-08, K-09 | Mata kuliah; bobot CPL–mata kuliah (Approved) |
| S2 | Kaprodi K-06 | Sistem (hitung) | Ambang dan target CPL per periode |
| S3 | Data dasar | Dosen K-07, K-12; Wali K-14 | Kelas, penugasan dosen, peserta, perwalian |
| S4 | Dosen K-11 | GPM | RPS berstatus Submitted |
| S5 | GPM | Dosen K-12, K-13 | RPS berstatus Verified |
| S6 | Dosen K-13 | Sistem (hitung) | Nilai berstatus Released |
| S7 | Sistem | Wali K-15 | Capaian CPL per mahasiswa |

**Hasil penyambungan:** 15 aksi kebutuhan, ditambah 3 langkah pendukung (data dasar, verifikasi GPM, perhitungan sistem) dan 1 langkah di luar sistem (saran akademik).

## 3. Rangkaian Aksi End-to-End

| Urutan | Tahap | Aktor | Kode | Aksi | Menghasilkan |
|---|---|---|---|---|---|
| 1 | A. Kerangka | Kaprodi | K-01 | Membuat kurikulum | `obe_curriculum` |
| 2 | A. Kerangka | Kaprodi | K-02 | Mendaftarkan mata kuliah | `obe_course` |
| 3 | A. Kerangka | Kaprodi | K-03 | Memetakan mata kuliah ke kurikulum | `obe_curriculum_course` |
| 4 | A. Kerangka | Kaprodi | K-04 | Membuat CPL | `obe_cpl` |
| 5 | A. Kerangka | Kaprodi | K-05 | Menetapkan bobot kontribusi CPL | `obe_course_cpl_map` |
| 6 | A. Kerangka | Kaprodi | K-06 | Menetapkan ambang dan target CPL | `obe_outcome_target` |
| 7 | B. Data dasar | (pendukung) | — | Menyiapkan kelas, dosen, peserta, perwalian | `obe_class_section`, `obe_teaching_assignment`, `obe_enrollment`, `obe_student_advisor` |
| 8 | C. RPS | Dosen | K-07 | Menyusun RPS kelas | `obe_rps` (Draft) |
| 9 | C. RPS | Dosen | K-08 | Merumuskan CPMK | `obe_cpmk`, `obe_rps_cpmk` |
| 10 | C. RPS | Dosen | K-09 | Memetakan CPMK ke CPL | `obe_cpmk_cpl_map` |
| 11 | C. RPS | Dosen | K-10 | Menyusun asesmen dan memetakannya ke CPMK | `obe_assessment`, `obe_assessment_cpmk_map` |
| 12 | C. RPS | Dosen | K-11 | Mengajukan RPS | `obe_rps.status` → Submitted |
| 13 | C. RPS | GPM (pendukung) | — | Memverifikasi RPS | `obe_rps.status` → Verified |
| 14 | D. Nilai | Dosen | K-12 | Memasukkan nilai asesmen | `obe_score` (Draft) |
| 15 | D. Nilai | Dosen | K-13 | Merilis nilai | `obe_score.status` → Released |
| 16 | E. Hitung | Sistem (pendukung) | — | Menghitung capaian | `obe_calculation_run`, `obe_achievement`, `obe_achievement_source` |
| 17 | F. Baca | Wali | K-14 | Melihat daftar mahasiswa bimbingan | — (membaca) |
| 18 | F. Baca | Wali | K-15 | Melihat capaian CPL mahasiswa bimbingan | — (membaca) |
| 19 | F. Baca | Wali | — | Memberi saran akademik bila ada CPL di bawah ambang | di luar sistem |

### 3.1 Keputusan di Sepanjang Alur

| Titik | Pertanyaan | Bila ya | Bila tidak |
|---|---|---|---|
| Setelah K-05 | Setiap CPL sudah punya mata kuliah pengukur? | Lanjut K-06 | Peringatan; Kaprodi mengimpor versi kurikulum baru |
| Setelah K-11 | RPS lengkap (CPMK, pemetaan, bobot asesmen = 1)? | RPS Submitted, menunggu GPM | Ditolak; dosen memperbaiki dan mengunggah ulang |
| Verifikasi GPM | RPS layak? | Verified; dosen boleh mengisi nilai | Dikembalikan untuk revisi *(belum ada di aplikasi, G-07)* |
| Setelah K-12 | Skor dalam rentang dan NIM peserta kelas? | Nilai Draft tersimpan | Impor ditolak seluruhnya |
| Setelah hitung | Capaian kelas mencapai target? | Selesai | CQI dibuka otomatis (ranah GPM) |
| K-15 | Ada CPL di bawah ambang? | Wali memberi saran (di luar sistem) | Tidak ada tindakan |

## 4. Ketergantungan Antar-Aksi

| Aksi | Prasyarat | Aktor prasyarat | Alasan |
|---|---|---|---|
| K-01, K-02 | Program studi | Data awal | Kurikulum dan mata kuliah dimiliki program studi |
| K-03 | K-01, K-02 | Kaprodi | Hubungan butuh kurikulum dan mata kuliah |
| K-04 | K-01 | Kaprodi | CPL bagian dari kurikulum |
| K-05 | K-03, K-04 | Kaprodi | Bobot butuh pasangan mata-kuliah-dalam-kurikulum dan CPL |
| K-06 | K-04, periode, kebijakan formula | Kaprodi, data awal | Target per CPL per periode |
| Data dasar | K-03, periode, angkatan | Data dasar | Kelas adalah penyelenggaraan mata kuliah kurikulum |
| K-07 | Kelas, penugasan dosen | Data dasar | RPS untuk kelas yang diampu |
| K-08 | K-07, K-02 | Dosen, Kaprodi | CPMK milik mata kuliah, dipasang pada RPS |
| K-09 | K-08, **K-05** | Dosen, Kaprodi | Hanya ke bobot yang sudah disetujui Kaprodi |
| K-10 | K-08 | Dosen | Asesmen mengukur CPMK di RPS yang sama |
| K-11 | K-07 sampai K-10 | Dosen | RPS diajukan setelah lengkap |
| Verifikasi | K-11 | GPM | GPM hanya memeriksa RPS yang diajukan |
| K-12 | Verifikasi, K-10, peserta | GPM, Dosen, data dasar | Nilai untuk asesmen RPS Verified dan peserta terdaftar |
| K-13 | K-12 | Dosen | Hanya nilai Draft yang dirilis |
| Hitung | K-13, **K-06** | Dosen, Kaprodi | Hanya nilai Released; dibandingkan dengan ambang |
| K-14 | Perwalian | Data dasar | Hanya perwalian yang berlaku |
| K-15 | K-14, hitung | Wali, sistem | Capaian ada setelah dihitung |

**Urutan logis:**

1. Kaprodi menyelesaikan K-01 sampai K-06 (sekali per versi kurikulum; K-06 setiap periode).
2. Data dasar periode disiapkan: kelas, dosen, peserta, perwalian.
3. Dosen menyelesaikan K-07 sampai K-11; GPM memverifikasi.
4. Dosen menyelesaikan K-12 dan K-13.
5. Sistem menghitung capaian.
6. Dosen Wali menjalankan K-14 dan K-15, lalu memberi saran bila perlu.

## 5. Contoh Konkret Satu Alur

Satu rantai data yang sama dipakai di ketiga analisis.

| Urutan | Aksi | Contoh hasil |
|---|---|---|
| 1 | K-01 | Kurikulum KUR-2020, anggaran 144 poin, Approved |
| 2–3 | K-02, K-03 | IF001 Pemrograman, 3 SKS, semester 1 di KUR-2020 |
| 4 | K-04 | CPL-01 "Menganalisis kebutuhan dan data" |
| 5 | K-05 | IF001 berkontribusi 0,10 terhadap CPL-01, Approved |
| 6 | K-06 | CPL-01: ambang 70, target 75% pada 2020/2021 Ganjil |
| 7 | Data dasar | Kelas 2020-IF001-A diampu Dosen Demo (U02); 10 peserta termasuk 2020IF001; wali U04 (2020-08-01 s.d. 2021-07-31) |
| 8–11 | K-07 s.d. K-10 | RPS1; CPMK-1 dan CPMK-2; CPMK-1 → CPL-01 0,90, CPMK-2 → 0,10; Tugas 0,20 dan UTS 0,20 → CPMK-1, Proyek/UAS 0,60 → CPMK-2 |
| 12–13 | K-11, verifikasi | RPS1 Submitted, lalu Verified oleh GPM Demo (U03) |
| 14–15 | K-12, K-13 | 2020IF001: Tugas 94, UTS 92, Proyek/UAS 90; Released |
| 16 | Hitung | CPL-01 2020IF001 di kelas 2020-IF001-A = **92,70** (Achieved) |
| 17 | K-14 | 2020IF001 tampil di daftar bimbingan U04 selama masa perwalian |
| 18 | K-15 | Gabungan seluruh mata kuliah: CPL-01 **92,08**, CPL-02 90,79, CPL-03 89,29 |
| 19 | Saran | Ketiganya ≥ 70; tidak ada saran khusus |

## 6. Simulasi Perubahan Data End-to-End

### 6.1 Keadaan Awal

| Tabel | Baris | Sumber |
|---|---|---|
| `obe_program` | PRG01 Informatika | Data awal |
| `obe_period` | P1 2020/2021 Ganjil | Data awal |
| `obe_formula_policy` | F1 WEIGHTED-ATTAINMENT | Data awal |

### 6.2 Tahap A — Kaprodi (K-01 sampai K-06)

| Aksi | Tabel | Baris baru |
|---|---|---|
| K-01 | `obe_curriculum` | CUR1: PRG01, KUR-2020, v1, 144, Approved |
| K-02 | `obe_course` | MK1: PRG01, IF001, Pemrograman, 3 |
| K-03 | `obe_curriculum_course` | CC1-1: CUR1, MK1, semester 1 |
| K-04 | `obe_cpl` | CPL1: CUR1, CPL-01, Active |
| K-05 | `obe_course_cpl_map` | MKCPL1-1-1: CC1-1, CPL1, 0,10, Approved |
| K-06 | `obe_outcome_target` | TP1CPL1: P1, CPL1, F1, ambang 70, target 75, set_by U01 |

### 6.3 Tahap B — Data Dasar

| Tabel | Baris baru |
|---|---|
| `obe_class_section` | K1: CC1-1, COH1, P1, 2020-IF001-A |
| `obe_teaching_assignment` | TA1: K1, U02 |
| `obe_enrollment` | EN1-S001: K1, S001 (dan 9 peserta lain) |
| `obe_student_advisor` | ADV1: S001, U04, 2020-08-01, 2021-07-31 |

### 6.4 Tahap C — Dosen Menyusun RPS, GPM Memverifikasi

| Aksi | Tabel | Perubahan |
|---|---|---|
| K-07 | `obe_rps` | RPS1: K1, v1, Draft, author U02 |
| K-08 | `obe_cpmk`, `obe_rps_cpmk` | CP1-1, CP1-2; RC1-1, RC1-2 |
| K-09 | `obe_cpmk_cpl_map` | CM1-1-1: RC1-1 → MKCPL1-1-1, 0,90; CM1-1-2: RC1-2 → MKCPL1-1-1, 0,10 |
| K-10 | `obe_assessment`, `obe_assessment_cpmk_map` | AS1-1 0,20; AS1-2 0,20; AS1-3 0,60; AM1-1, AM1-2 → RC1-1; AM1-3 → RC1-2 |
| K-11 | `obe_rps` | RPS1: Draft → **Submitted** |
| GPM | `obe_rps` | RPS1: Submitted → **Verified**, verified_by U03 |

### 6.5 Tahap D — Dosen Menilai

| Aksi | Tabel | Perubahan |
|---|---|---|
| K-12 | `obe_score` | SC1-S001-1 94, SC1-S001-2 92, SC1-S001-3 90 (Draft) |
| K-13 | `obe_score` | Ketiganya Draft → **Released** |

### 6.6 Tahap E — Sistem Menghitung

| Tabel | Baris baru |
|---|---|
| `obe_calculation_run` | RUN1: K1, Completed |
| `obe_achievement` | ACH1CPL1S001: RUN1, TP1CPL1, S001, 92,70, Achieved |
| `obe_achievement_source` | Jejak ke SC1-S001-1..3, AM1-1..3, CM1-1-1..2 |

Perhitungan: CPMK-1 = 94 × 0,5 + 92 × 0,5 = 93; CPMK-2 = 90; CPL-01 = 93 × 0,90 + 90 × 0,10 = **92,70**.

### 6.7 Tahap F — Dosen Wali Membaca

| Aksi | Tabel yang dibaca | Perubahan |
|---|---|---|
| K-14 | `obe_student_advisor`, `obe_student` | Tidak ada |
| K-15 | `obe_achievement` (seluruh kelas S001) | Tidak ada; gabungan CPL-01 = 92,08 |

### 6.8 Rekap Tabel per Aktor

| Aktor | Mengisi | Mengubah status | Hanya membaca |
|---|---|---|---|
| Kaprodi | `obe_curriculum`, `obe_course`, `obe_curriculum_course`, `obe_cpl`, `obe_course_cpl_map`, `obe_outcome_target` | — | Capaian (dashboard) |
| Dosen Pengampu | `obe_rps`, `obe_cpmk`, `obe_rps_cpmk`, `obe_cpmk_cpl_map`, `obe_assessment`, `obe_assessment_cpmk_map`, `obe_score` | `obe_rps` → Submitted; `obe_score` → Released | Kelas, peserta, bobot Kaprodi |
| GPM (pendukung) | — | `obe_rps` → Verified | RPS |
| Sistem (pendukung) | `obe_calculation_run`, `obe_achievement`, `obe_achievement_source` | — | Nilai Released, pemetaan, target |
| Dosen Wali | — | — | `obe_student_advisor`, `obe_achievement` |

## 7. Batasan Alur

| Hal | Keterangan |
|---|---|
| Profil lulusan, Sub-CPMK, pertemuan, rubrik | Bukan prasyarat angka; tidak masuk alur |
| Verifikasi GPM dan CQI | Ditampilkan sebagai langkah pendukung, belum dianalisis sebagai kebutuhan GPM |
| Perkuliahan dan pengerjaan asesmen | Di luar sistem |
| Saran akademik Dosen Wali | Di luar sistem |
| Workbook historis (`Asesmen_CPL_Anonim.xlsx`) | Jalur kedua: nilai akhir mata kuliah langsung menjadi capaian, melompati tahap C dan D |

## 8. Catatan yang Perlu Dikonfirmasi

1. **Pemilik tahap B (data dasar).** Ketiga analisis berhenti di sini tanpa menurunkannya menjadi kebutuhan. Usulan: Kaprodi lewat impor (K-16). Lihat `trace-kebutuhan-vs-kode.md` §7.
2. **Pengembalian RPS oleh GPM** belum ada di aplikasi (G-07).
3. **Pemicu perhitungan** (tahap E) belum diputuskan. Saat ini manual lewat tombol.
4. **Angka yang dibaca wali** (92,08 gabungan) memakai model poin bulat. Untuk 2026IF001, angka ini berbeda dengan angka kelas (92,25 vs 92,70) (G-12).

## 9. Realisasi di Aplikasi

| Tahap | Cara di aplikasi | Status |
|---|---|---|
| A. Kaprodi | Menu Kurikulum: impor "Kerangka kurikulum" (K-01..K-05) dan "Target CPL" (K-06) | Jalan |
| B. Data dasar | Hanya Django Admin | **Belum** (G-05) |
| C. RPS | Halaman kelas: template RPS, tombol Ajukan; GPM tombol Verifikasi | Jalan |
| D. Nilai | Halaman kelas: template nilai, tombol Rilis semua nilai | Jalan |
| E. Hitung | Tombol Hitung capaian | Jalan (manual) |
| F. Wali | Menu Mahasiswa & CPL | Jalan |
