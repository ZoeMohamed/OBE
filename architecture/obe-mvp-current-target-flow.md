# OBE MVP - Current, Target, dan Phase 2

Dokumen ini menjelaskan `obe-mvp-current-target-flow.drawio`. Versi ini mengoreksi diagram full end-to-end sebelumnya dengan memisahkan lifecycle RPS dari flow hasil nilai existing GIBS.

## Keputusan utama

Untuk MVP sekarang, tidak perlu langsung membangun Assessment Engine baru.

```text
Lifecycle RPS
    dan
Flow hasil existing GIBS
```

adalah dua aliran berbeda. Keduanya bertemu pada monitoring dan dashboard, tetapi persetujuan RPS tidak otomatis menghasilkan nilai CPMK/CPL.

## 1. Lifecycle RPS MVP

```text
MK + CPL terbebankan dari GIBS
    → RPS Induk
    → Dosen menyusun CPMK
    → Mapping CPMK-CPL
    → Sub-CPMK + Bloom
    → 16 pertemuan
    → Assessment-Sub-CPMK + rubrik
    → Validasi blocker
    → SUBMITTED
    → GPM: NEEDS_REVISION atau VERIFIED
    → Kaprodi: APPROVED
```

`APPROVED` berarti final dan locked. MVP tidak menambahkan status `PUBLISHED`.

### Validasi blocker

Submission ditolak apabila:

- Tidak ada CPMK.
- CPMK tidak memiliki CPL terbebankan.
- CPMK tidak mempunyai Sub-CPMK.
- Kata kerja Bloom tidak valid.
- Struktur 16 pertemuan tidak lengkap.
- Total assessment bukan 100%.
- Assessment tidak mengukur Sub-CPMK.
- Ada Sub-CPMK yang tidak terukur.
- Rubrik tidak lengkap.

### RPS Induk dan kelas paralel

RPS tidak harus diduplikasi per kelas. Satu RPS Induk dapat dipakai oleh beberapa kelas jika mata kuliah, kurikulum, dan tahun akademiknya sama.

```text
RPS Induk Basis Data
    ├── Kelas A
    ├── Kelas B
    └── Kelas C
```

UX dosen tetap dapat dimulai dari `Kelas Saya → Basis Data A → RPS`, tetapi layar harus memberi tahu bahwa RPS tersebut digunakan bersama kelas lain.

## 2. Flow hasil existing untuk MVP

```text
Semester berjalan
    → hasil nilai existing GIBS
    → Legacy Outcome Adapter
    → agregasi baru
    → dashboard
    → tindak lanjut
```

Legacy Outcome Adapter diperlukan untuk:

- Menyeragamkan response nilai MK/CPMK/CPL existing.
- Menyimpan label sumber data.
- Menampilkan status kelengkapan/kualitas data.
- Memisahkan formula legacy dari direct OBE masa depan.
- Mencegah dashboard mengklaim angka lebih kuat daripada bukti yang tersedia.

Dashboard harus menampilkan metadata seperti:

```text
Sumber pengukuran: GIBS_EXISTING
Formula: LEGACY / perlu konfirmasi
Periode data: 20201
Terakhir dihitung: timestamp
Coverage: jumlah mahasiswa dan nilai yang tersedia
```

## 3. CPMK canonical

CPL resmi berasal dari master kurikulum GIBS. Dosen menyusun CPMK dalam RPS dengan memakai CPL yang dibebankan kepada mata kuliah.

CPMK existing GIBS dapat dipakai sebagai:

- Data migrasi.
- Prefill saat membuat RPS pertama.
- Referensi untuk review dosen.

Namun sistem tidak boleh memiliki dua CPMK canonical yang dapat berubah sendiri-sendiri. Setelah strategi migrasi disepakati, satu domain harus menjadi pemilik canonical dan domain lain hanya menyimpan referensi atau snapshot.

## 4. Kondisi yang dapat dibuktikan

### Dari source GIBS

- Login, master kurikulum, MK Periode, nilai MK, halaman nilai CPMK dan pengukuran CPL tersedia.
- Dashboard existing hanya dashboard profil/basic.
- `Kelas Saya` belum tersedia.
- Route RPS ada, tetapi `RPS.vue` masih kosong.
- Backend tidak mempunyai feature RPS.
- Ada `autoGenerateNilaiCpmk()` yang membagi nilai akhir MK berdasarkan bobot/fallback rata.
- Pengukuran CPL memanggil fungsi PostgreSQL `get_nilai_cpl_by_nim`.
- Definisi fungsi PostgreSQL tersebut tidak tersedia dalam source repo.

Kesimpulan yang aman:

> GIBS mempunyai mekanisme existing CPMK/CPL, tetapi mekanisme itu belum terintegrasi dengan Assessment/Sub-CPMK dari RPSOBE dan formula CPL terakhir belum sepenuhnya dapat diaudit dari source repo.

### Dari database lokal ketika audit

Pada database lokal hasil inisialisasi saat pengecekan:

```text
nilai_mk     = 2.000
bobot_cpmk   = 0
nilai_cpmk   = 0
get_nilai_cpl_by_nim = tidak tersedia
```

Angka tersebut harus ditulis sebagai **kondisi database lokal saat pengecekan**, bukan kondisi database production, kecuali production telah di-query secara langsung.

### Dari repo MVP RPS OBE Studio

Repo yang ada saat ini mempunyai editor identitas, CPL/CPMK, jadwal, assessment, rubrik, validasi, AI dan ekspor. Repo tersebut masih browser-local dan README menyatakan belum mempunyai akun, approval workflow, version history terpusat, atau server database.

Istilah `SyllabusMaster`, workflow `NEEDS_REVISION → VERIFIED → APPROVED`, dan roadmap `AssessmentScore` diperlakukan sebagai **spesifikasi target yang diberikan**, bukan fitur yang sudah berjalan pada repo MVP saat ini.

## 5. Scope fitur baru MVP

- Dashboard Dosen dan Kaprodi.
- `Kelas Saya` sebagai UX berbasis konteks.
- Adapter master GIBS ke RPS.
- Penyimpanan RPS di backend.
- RPS Induk dan relasi ke kelas paralel.
- Workflow status dan komentar.
- Monitoring RPS untuk GPM/Kaprodi.
- Legacy Outcome Adapter.
- Agregasi berdasarkan kurikulum, periode dan angkatan.
- Dashboard capaian dengan label sumber/kualitas.
- Rencana Tindak Lanjut.

## 6. Yang bukan scope MVP

- Gradebook baru.
- Input nilai per assessment di platform OBE.
- Student dan Enrollment baru jika sudah tersedia dari sistem akademik.
- Perhitungan direct Sub-CPMK/CPMK/CPL dari AssessmentScore.
- Mengganti mekanisme nilai GIBS sebelum formula dan kebutuhan akademik disepakati.

## 7. Phase 2

Jika direct OBE disetujui, adapter hasil existing dapat diganti atau dilengkapi dengan:

```text
Student + Enrollment
    → AssessmentScore
    → Sub-CPMK attainment
    → CPMK attainment
    → CPL attainment
    → dashboard yang sama
```

Sebelum Phase 2 dimulai, program studi harus memutuskan apakah nilai detail akan:

1. Diinput langsung dalam platform OBE; atau
2. Diimpor dari SIAP/LMS/sistem akademik.

## 8. Output MVP

### Dosen

- Melihat kelas.
- Membuka RPS Induk.
- Menyusun dan merevisi RPS.
- Melihat status dan komentar review.

### GPM

- Melihat antrian RPS SUBMITTED.
- Meminta revisi atau menetapkan VERIFIED.

### Kaprodi

- Mengelola master kurikulum melalui data GIBS.
- Melihat kelas dan penugasan dosen.
- Memonitor lifecycle RPS.
- Menetapkan APPROVED.
- Melihat dashboard agregat dari hasil existing GIBS.
- Membuat Rencana Tindak Lanjut.

## 9. Pertanyaan keputusan sebelum implementasi

1. Data production mana yang benar-benar mempunyai nilai CPMK dan CPL?
2. Apa formula resmi `get_nilai_cpl_by_nim`?
3. CPMK existing GIBS akan dimigrasikan, dijadikan prefill, atau hanya referensi?
4. Apakah satu RPS Induk boleh digunakan lintas kelas dengan dosen berbeda?
5. Apakah Kaprodi dapat langsung meminta revisi atau harus kembali melalui GPM?
6. Apakah dashboard MVP boleh menampilkan CPL existing jika formula belum tervalidasi?
7. Apakah Rencana Tindak Lanjut masuk MVP atau hanya laporan/dashboard?
