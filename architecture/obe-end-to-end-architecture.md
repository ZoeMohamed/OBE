# Arsitektur End-to-End Pengukuran OBE

Dokumen ini menjelaskan workbook Draw.io `obe-end-to-end-architecture.drawio`. Diagram disusun berdasarkan User Manual SPMI/OBELIKS, audit implementasi Gibsteam, dan alur RPS OBE Studio.

## Cara membaca warna

- Biru: data dan fungsi yang berasal dari Gibsteam/OBELIKS.
- Hijau: kemampuan RPS OBE Studio yang digunakan kembali.
- Oranye: Assessment Module yang belum tersedia end-to-end.
- Ungu: Outcome Calculation dan Analytics yang perlu dibangun.
- Toska: Quality Improvement dan Rencana Tindak Lanjut.
- Merah muda: AI Assistant. AI hanya membantu dan tidak menghitung nilai resmi.

## Ringkasan keputusan arsitektur

Platform akhir mempunyai satu sumber kebenaran, tetapi dibagi menjadi domain yang jelas:

1. GIBS/Academic Foundation memiliki data akademik resmi.
2. RPS OBE memiliki rancangan dan versi pengukuran.
3. Assessment memiliki bukti nilai mahasiswa.
4. Outcome Engine memiliki hasil perhitungan CPMK dan CPL.
5. Analytics memiliki agregasi dan dashboard.
6. Quality memiliki temuan dan Rencana Tindak Lanjut.

Semua domain dapat dibangun sebagai modular monolith dengan satu backend Fastify dan satu PostgreSQL. Tidak perlu langsung memakai microservices.

## Halaman 1 - End-to-End Overview

Halaman ini digunakan untuk presentasi awal kepada dosen atau pimpinan.

Alur utamanya:

```text
Fondasi Akademik
    → RPS dan Desain Pengukuran
    → Penilaian Mahasiswa
    → Perhitungan CPMK/CPL
    → Dashboard Agregat
    → Peningkatan Mutu
```

### Fondasi akademik - GIBS

GIBS menjadi sumber resmi untuk:

- Pengguna dan role.
- Kurikulum, Profil Lulusan, CPL dan Bahan Kajian.
- Mata kuliah dan CPMK resmi/canonical.
- Periode, dosen, mahasiswa dan penawaran mata kuliah.

Keluaran terpenting tahap ini adalah `course_offering_id`, yaitu identitas satu mata kuliah yang dijalankan oleh dosen tertentu pada kelas dan periode tertentu.

### RPS dan desain - RPS OBE

Satu penawaran mata kuliah mempunyai satu RPS Published yang jelas versinya. RPS menyimpan snapshot CPL dan CPMK yang digunakan, jadwal, asesmen, rubrik dan bobot.

Keluaran tahap ini adalah `RPS_PUBLISHED`. Event tersebut membuka gradebook penilaian. RPS yang masih Draft tidak boleh dipakai untuk perhitungan resmi.

### Penilaian - Assessment Module

Dosen mengisi atau mengimpor nilai sampai tingkat soal atau kriteria rubrik. Nilai melewati Draft, Submitted, Verified dan Locked.

Keluaran tahap ini adalah `SCORES_LOCKED`. Hanya nilai Locked yang dapat dihitung dan masuk dashboard resmi.

### Perhitungan - Outcome Engine

Outcome Engine melakukan normalisasi, menghitung CPMK, memetakan CPMK ke CPL, menentukan tercapai/belum tercapai dan menyimpan snapshot.

Keluaran tahap ini adalah `SNAPSHOT_READY`. Perhitungan bersifat deterministik dan tidak menggunakan AI.

### Analytics dan Quality

Snapshot individual diagregasi menjadi kelas, mata kuliah, periode, angkatan dan kurikulum. Dashboard kemudian digunakan untuk menemukan CPL yang rendah, mata kuliah penyebab dan data yang belum lengkap.

Keluaran bisnis akhirnya adalah Rencana Tindak Lanjut, bukan sekadar grafik.

## Halaman 2 - Business Process Swimlane

Halaman ini menunjukkan siapa melakukan apa.

### Admin dan Tim Kurikulum

- Mengelola kurikulum, PL, CPL, BK, mata kuliah dan CPMK resmi.
- Membuka periode dan penawaran mata kuliah.
- Menentukan dosen dan peserta kelas.

### Dosen dan Koordinator Mata Kuliah

- Menyusun RPS.
- Memetakan CPMK ke CPL.
- Menyusun asesmen dan rubrik.
- Melakukan review dan publish RPS.
- Mengisi, mengajukan, memverifikasi dan mengunci nilai.

### Mahasiswa

- Melihat RPS.
- Mengikuti pembelajaran dan asesmen.
- Melihat hasil CPMK/CPL miliknya sendiri.

### Sistem otomatis

- Membuat gradebook setelah RPS dipublikasikan.
- Menghitung CPMK/CPL setelah nilai dikunci.
- Memperbarui agregat dashboard.

### Kaprodi dan GPM

- Menganalisis dashboard.
- Menetapkan temuan.
- Menentukan aksi, penanggung jawab dan target.
- Mengevaluasi efektivitas tindak lanjut pada periode berikutnya.

## Halaman 3 - Data Lineage CPMK-CPL

Halaman ini menjelaskan asal setiap angka pada dashboard.

Backbone datanya:

```text
curriculum_version
    → course_version dan CPL
    → course_offering
    → rps_version
    → rps_cpmk_snapshot
    → assessment_item
    → score_evidence
    → cpmk_result
    → cpl_result
    → calculation_snapshot
    → aggregate_snapshot
```

### Aturan penting

1. CPMK tidak boleh diperoleh dengan membagi nilai akhir mata kuliah.
2. CPMK dihitung dari asesmen yang memang dipetakan kepada CPMK tersebut.
3. Nilai belum masuk disimpan sebagai `NULL/belum dinilai`, bukan otomatis nol.
4. Hanya nilai Locked yang masuk laporan resmi.
5. Setiap hasil menyimpan versi RPS dan formula.
6. Koreksi menghasilkan snapshot baru agar riwayat tetap dapat diaudit.

### Legacy data

Nilai akhir Gibsteam yang lama dapat digunakan sebagai `Legacy Proxy` untuk analisis historis, tetapi tidak boleh dicampur dengan `Direct OBE` tanpa label. Direct OBE berasal dari nilai soal/rubrik yang benar-benar terhubung ke CPMK.

## Halaman 4 - Target Technical Architecture

### Frontend

Satu aplikasi React, Vite dan TypeScript menyediakan:

- Master kurikulum.
- Editor RPS.
- Gradebook.
- Dashboard.
- Quality Improvement.

### Backend

Satu backend Fastify dan TypeScript dibagi menjadi modul:

- Identity.
- Curriculum.
- Academic.
- RPS.
- Assessment.
- Outcome Engine.
- Analytics.
- Quality.
- AI Gateway.

Semua request melewati authentication, role-based access, validation dan audit context.

### Database dan worker

- PostgreSQL menjadi source of truth.
- Redis dan BullMQ menangani antrean import, perhitungan, ekspor dan AI.
- S3/MinIO menyimpan dokumen RPS dan bukti pendukung.
- Worker menjalankan pekerjaan berat di luar request pengguna.

### Integrasi eksternal

- SSO UNDIP untuk login institusi.
- SIAP/sistem akademik untuk mahasiswa, KRS dan kemungkinan nilai akhir.
- LMS atau Excel untuk import nilai.
- OpenRouter atau LLM kampus melalui AI Gateway.

Frontend tidak boleh memanggil provider AI menggunakan API key institusi secara langsung.

## Halaman 5 - Dashboard dan Output Akhir

### Filter global

- Kurikulum.
- Periode.
- Angkatan.
- CPL.
- Mata kuliah.
- Kelas.
- Status nilai.
- Direct OBE atau Legacy Proxy.

### KPI minimum

- Rata-rata CPL.
- Persentase mahasiswa mencapai target.
- Coverage data.
- Persentase RPS Published.
- Persentase nilai Locked.
- Jumlah CPL yang memerlukan tindakan.
- Jumlah RTL yang masih terbuka.

### Drill-down

```text
Program Studi
    → CPL
    → Mata Kuliah
    → CPMK
    → Asesmen
    → Mahasiswa sesuai hak akses
```

### Output per role

- Mahasiswa: nilai mata kuliah, CPMK, CPL dan perkembangan sendiri.
- Dosen: ketercapaian kelas, CPMK rendah dan data belum lengkap.
- Koordinator: perbandingan kelas dan konsistensi asesmen.
- Kaprodi/GPM: agregat periode, angkatan, kurikulum dan status RTL.
- Pimpinan/auditor: ringkasan terpublikasi dan bukti audit.

### Output resmi

1. RPS Published yang memiliki versi dan approval.
2. Laporan CPMK/CPL individual dan agregat.
3. Dashboard ketercapaian dan coverage.
4. Bukti audit yang dapat ditelusuri ke asesmen.
5. Rencana Tindak Lanjut dengan temuan, aksi, PIC, target dan bukti penyelesaian.

## Posisi AI

AI ditempatkan sebagai copilot pada:

- Penyusunan CPMK, asesmen dan rubrik.
- Pemeriksaan kualitas bahasa RPS.
- Penjelasan tren dashboard.
- Pembuatan draft rekomendasi dan RTL.

AI tidak digunakan untuk:

- Menghitung nilai CPMK/CPL.
- Mengubah atau mengunci nilai.
- Memublikasikan RPS.
- Mengambil keputusan resmi.

Semua saran AI melewati preview, validasi, persetujuan manusia dan audit log.

## Event utama antarproses

```text
COURSE_OFFERING_CREATED
    → RPS_DRAFT_CREATED
    → RPS_PUBLISHED
    → GRADEBOOK_CREATED
    → SCORES_SUBMITTED
    → SCORES_LOCKED
    → OUTCOME_CALCULATION_COMPLETED
    → DASHBOARD_SNAPSHOT_READY
    → FINDING_CREATED
    → ACTION_PLAN_APPROVED
```

Event tersebut tidak mengharuskan microservices. Pada modular monolith, event dapat diimplementasikan sebagai transactional outbox atau job BullMQ agar proses dapat diulang dengan aman.

## Target akhir

Tujuan sistem bukan hanya menghasilkan nilai atau dashboard. Target akhirnya adalah closed-loop improvement:

```text
Data pembelajaran
    → Pengukuran CPMK/CPL
    → Temuan berbasis bukti
    → Rencana Tindak Lanjut
    → Perbaikan RPS/pembelajaran/kurikulum
    → Pengukuran ulang pada periode berikutnya
```
