# TRACE KEBUTUHAN TERHADAP KODE APLIKASI (K-01 sampai K-15)

> Keadaan per 10 Desember 2026. Sumber kebutuhan:
> - `analisis-kebutuhan-kaprodi.md` (K-01 sampai K-06)
> - `analisis-kebutuhan-dosen-pengampu.md` (K-07 sampai K-13)
> - `analisis-kebutuhan-dosen-wali.md` (K-14 dan K-15)
>
> Semua pemeriksaan hanya membaca. Basis data acuan `db.sqlite3` tidak diubah.

## 1. Pertanyaan Utama

**Apakah setiap kebutuhan yang sudah diturunkan dapat dijalankan oleh aktornya di aplikasi, dan apa yang masih menghalangi?**

Analisis kebutuhan menjawab *apa* yang dibutuhkan. Dokumen ini menjawab *di mana* kebutuhan itu terwujud di kode, dan *apa* yang masih kurang. Tujuannya agar setiap kebutuhan dapat ditelusuri dari dokumen ke tabel, dari tabel ke kode, dan dari kode ke halaman yang dipakai pengguna.

## 2. Logika Penelusuran

Setiap kebutuhan ditelusuri dengan empat pertanyaan berurutan:

> 1. **Tabel** apa yang diisi atau dibaca kebutuhan ini? (dari bagian "Bukti Kebutuhan pada Basis Data" di analisis)
> 2. **Kode** mana yang menulis atau membaca tabel itu?
> 3. **Jalan pengguna** apa yang memanggil kode itu, tanpa Django Admin dan tanpa terminal?
> 4. Apa yang **masih menghalangi** kebutuhan itu berjalan utuh?

Status ditentukan sebagai berikut:

| Status | Arti |
|---|---|
| **Terpenuhi** | Aktor dapat menjalankannya sendiri lewat halaman aplikasi |
| **Terpenuhi dengan catatan** | Berjalan, tetapi ada kekurangan yang memengaruhi hasil atau kenyamanan |
| **Belum terpenuhi** | Hanya dapat dilakukan superuser lewat Django Admin, atau belum ada sama sekali |

Penelusuran juga diterapkan pada **data dasar**, yaitu data tempat analisis berhenti ("■ berhenti"). Data dasar tidak menjadi kebutuhan aktor mana pun, tetapi tetap harus ada agar kebutuhan lain dapat berjalan.

## 3. Hasil Penelusuran

### 3.1 Kaprodi (K-01 sampai K-06)

| Kode | Kebutuhan | Tabel | Jalan pengguna | Kode yang menjalankan | Status |
|---|---|---|---|---|---|
| K-01 | Mengelola kurikulum | `obe_curriculum` | Menu **Kurikulum** → unduh template "Kerangka kurikulum" → sheet Kurikulum → Periksa → Impor | `obe/kaprodi_import.py` `import_curriculum_workbook`; `/kurikulum/impor/` | Terpenuhi dengan catatan (G-01) |
| K-02 | Mendaftarkan mata kuliah | `obe_course` | Template yang sama, sheet MataKuliah | idem | Terpenuhi |
| K-03 | Memetakan mata kuliah ke kurikulum | `obe_curriculum_course` | Sheet MataKuliah, kolom semester | idem | Terpenuhi |
| K-04 | Membuat CPL | `obe_cpl` | Sheet CPL | idem | Terpenuhi |
| K-05 | Menetapkan bobot kontribusi CPL | `obe_course_cpl_map` | Sheet Bobot | idem | Terpenuhi dengan catatan (G-02) |
| K-06 | Menetapkan ambang dan target CPL | `obe_outcome_target` | Halaman kurikulum → unduh template "Target CPL" → Periksa → Impor | `import_target_workbook`; `/kurikulum/<id>/impor-target/` | Terpenuhi dengan catatan (G-03, G-04) |

Hasil K-01 sampai K-06 tampil di satu halaman: `/kurikulum/<id>/`.

### 3.2 Dosen Pengampu (K-07 sampai K-13)

| Kode | Kebutuhan | Tabel | Jalan pengguna | Kode yang menjalankan | Status |
|---|---|---|---|---|---|
| K-07 | Menyusun RPS kelas | `obe_rps` | Halaman kelas → unduh template RPS → isi → Unggah RPS | `obe/dosen_import.py` `import_rps_workbook`; aksi `impor_rps` | Terpenuhi dengan catatan (G-06) |
| K-08 | Merumuskan CPMK | `obe_cpmk`, `obe_rps_cpmk` | Template RPS, sheet CPMK | idem | Terpenuhi |
| K-09 | Memetakan CPMK ke CPL | `obe_cpmk_cpl_map` | Template RPS, sheet CPMK_CPL (pilihan CPL ada di sheet Daftar_CPL) | idem | Terpenuhi |
| K-10 | Menyusun asesmen dan memetakannya ke CPMK | `obe_assessment`, `obe_assessment_cpmk_map` | Template RPS, sheet Asesmen dan Asesmen_CPMK | idem | Terpenuhi |
| K-11 | Mengajukan RPS | `obe_rps.status` | Tombol **Ajukan RPS** | `obe/services.py` `submit_rps`, `check_rps_complete` | Terpenuhi dengan catatan (G-07, G-08) |
| K-12 | Memasukkan nilai asesmen | `obe_score` (Draft) | Template nilai (tersedia setelah RPS Verified) → Unggah nilai | `import_score_workbook`; aksi `impor_nilai` | Terpenuhi dengan catatan (G-10) |
| K-13 | Merilis nilai | `obe_score.status` | Tombol **Rilis semua nilai** | `release_class_scores` → `release_score` | Terpenuhi |

Langkah di luar aksi dosen yang menjadi syarat:

| Langkah | Aktor | Jalan pengguna | Kode | Status |
|---|---|---|---|---|
| Verifikasi RPS | GPM | Tombol **Verifikasi RPS** di halaman kelas | `verify_rps` | Terpenuhi dengan catatan (G-07, G-08) |
| Hitung capaian | Sistem | Tombol **Hitung capaian** (dosen, GPM, Kaprodi) | `calculate_class` | Terpenuhi dengan catatan (G-09) |

### 3.3 Dosen Wali (K-14 dan K-15)

| Kode | Kebutuhan | Tabel | Jalan pengguna | Kode yang menjalankan | Status |
|---|---|---|---|---|---|
| K-14 | Melihat daftar mahasiswa bimbingan | `obe_student_advisor`, `obe_student` | Menu **Mahasiswa & CPL** | `obe/views.py` `students` → `permissions.students_for` | Terpenuhi dengan catatan (G-11) |
| K-15 | Melihat capaian CPL mahasiswa bimbingan | `obe_achievement`, `obe_imported_cpl_measurement` | Klik mahasiswa | `student_cpl_detail` → `build_imported_student_profile` atau `build_student_cpl_profile` | Terpenuhi dengan catatan (G-12) |

### 3.4 Data dasar (tempat analisis berhenti)

| Data dasar | Tabel | Disebut di analisis | Jalan pengguna | Status |
|---|---|---|---|---|
| Program studi | `obe_program` | Kaprodi §6.1 | Data awal | Tidak perlu jalan pengguna |
| Periode akademik | `obe_period` | Kaprodi §2B | Hanya Django Admin | Belum terpenuhi (G-05) |
| Kebijakan formula | `obe_formula_policy` | Kaprodi §6.7 (`formula_id`) | Hanya Django Admin | Belum terpenuhi (G-04) |
| Angkatan dan kurikulumnya | `obe_cohort` | — | Hanya Django Admin | Belum terpenuhi (**G-05**) |
| Kelas | `obe_class_section` | Dosen §6.1 | Hanya Django Admin | Belum terpenuhi (**G-05**) |
| Penugasan dosen | `obe_teaching_assignment` | Dosen §6.1 | Hanya Django Admin | Belum terpenuhi (**G-05**) |
| Peserta kelas | `obe_enrollment` | Dosen §6.1 | Hanya Django Admin | Belum terpenuhi (**G-05**) |
| Perwalian | `obe_student_advisor` | Wali §2A | Hanya Django Admin | Belum terpenuhi (**G-05**) |

### 3.5 Bukti Pemeriksaan

| Pemeriksaan | Cara | Hasil |
|---|---|---|
| Seluruh tes | `.venv/bin/python manage.py test obe` | 51 tes lolos (39 lama + 12 `KaprodiFlowTests`) |
| Hak akses data impor (H01) | `obeliks-v2/docs/handoff/2026-11-15/reproduce_import_scope.py` pada `db.sqlite3` (hanya baca) | Mahasiswa melihat 1 baris, 0 di luar haknya: **sudah tertutup** |
| Angka contoh analisis wali | `build_student_cpl_profile` untuk 2020IF001 | CPL-01 92,08; CPL-02 90,79; CPL-03 89,29, sama dengan analisis §5 |
| Perwalian aktif hari ini | `obe_student_advisor`, U04 | 10 mahasiswa angkatan 2026, sama dengan analisis §6.2 |
| Jalan pembuatan data dasar | Pencarian `ClassSection`, `Enrollment`, `TeachingAssignment`, `StudentAdvisor`, `Cohort` di `kaprodi_import.py`, `dosen_import.py`, `kaprodi_views.py` | Tidak ada yang membuat baris baru: semuanya hanya dibaca |
| Isi template RPS | `dosen_import.build_rps_template` | Hanya diisi dari RPS terbaru **kelas yang sama** |
| Daftar RPS untuk GPM | `templates/obe/classes.html` | Tidak menampilkan status RPS |

## 4. Daftar Gap

| ID | Gap | Kebutuhan terdampak | Aktor | Akibat |
|---|---|---|---|---|
| **G-05** | **Data dasar (angkatan, kelas, penugasan, peserta, perwalian) hanya dapat dibuat lewat Django Admin** | K-07 sampai K-15 | Semua | Kurikulum baru hasil impor Kaprodi tidak dapat dilanjutkan ke dosen dan wali. Selama UAT, gap ini tertutup oleh data seed lama. |
| G-01 | Kurikulum hasil impor tidak ditautkan ke angkatan | K-01 | Kaprodi | Bagian dari G-05; UC-14 Sahkan ditunda (KEPUTUSAN-MVP D-06) |
| G-02 | Pengusul dan penyetuju bobot tidak tercatat per baris; hanya di catatan audit impor | K-05 | Kaprodi | Sesuai keputusan D-12 (langsung sah); tetap dicatat sebagai selisih S-02 |
| G-03 | Ambang tidak seragam: 70 di kebijakan formula, 60 di sebagian target dan workbook | K-06 | Kaprodi | Hasil "tercapai" bergantung pada target mana yang dibaca |
| G-04 | Kebijakan formula baru hanya dapat dibuat lewat Admin, padahal impor target mewajibkannya | K-06 | Kaprodi | Target untuk periode di luar masa berlaku kebijakan yang ada akan ditolak |
| G-06 | Template RPS hanya terisi dari RPS kelas yang sama | K-07 sampai K-10 | Dosen | Kelas paralel dan periode baru harus mengetik ulang CPMK, pemetaan, asesmen, dan 16 pertemuan |
| G-07 | GPM tidak dapat mengembalikan RPS. Selama ada RPS Submitted, unggah ulang ditolak. | K-11 | Dosen, GPM | Bila GPM menolak, dosen tertahan sampai superuser mengubah status |
| G-08 | Daftar kelas tidak menampilkan status RPS | K-11 (verifikasi) | GPM | GPM harus membuka kelas satu per satu untuk menemukan RPS yang menunggu |
| G-09 | Hitung capaian manual per kelas; pemilik CQI otomatis = penekan tombol | K-13 → capaian | Sistem, GPM | Capaian bisa terlewat dihitung. Bila GPM yang menekan, ia tidak dapat menutup CQI itu (`close_cqi` menolak pemilik). |
| G-10 | Template nilai menolak rubrik berkriteria banyak | K-12 | Dosen | Tidak masalah selama rubrik bawaan dipakai |
| G-11 | Daftar bimbingan tidak menandai mahasiswa dengan CPL di bawah ambang | K-14 | Wali | Wali membuka mahasiswa satu per satu (catatan 4 analisis wali) |
| G-12 | Angka detail mahasiswa (model poin bulat) berbeda dengan angka kelas: 92,25 vs 92,70 | K-15 | Wali, Mahasiswa | Pembaca melihat dua angka berbeda untuk hal yang sama (catatan 2 analisis wali) |

## 5. Ketergantungan Antar-Gap

| Gap | Bergantung pada | Alasan |
|---|---|---|
| G-01 | G-05 | Tautan angkatan → kurikulum adalah bagian dari data dasar |
| G-07 | G-08 | GPM perlu menemukan RPS yang menunggu sebelum memutuskan verifikasi atau pengembalian |
| G-09 | — | Bisa ditutup kapan saja, tetapi perlu keputusan pemicu resmi |
| G-11 | G-12 | Penanda "di bawah ambang" harus memakai angka acuan yang sudah disepakati |
| G-03, G-04 | — | Keputusan prodi, bukan kode |

**Urutan logis penutupan:**

1. G-05 (dengan G-01): tanpanya, alur dari kurikulum baru berhenti di Kaprodi.
2. G-08, lalu G-07: alur RPS dosen–GPM tidak lagi bisa tertahan.
3. G-06 dan G-09: mengurangi kerja berulang dosen dan memastikan capaian selalu terhitung.
4. G-12, lalu G-11: angka pembaca seragam, lalu ditandai.
5. G-03 dan G-04 diputuskan bersama dosen pembimbing.

## 6. Contoh Konkret: Di Mana Alur Berhenti

Contoh memakai berkas UAT Kaprodi (`uat/arsip-excel-lama/kerangka-uat.xlsx`, data dummy).

| Langkah | Aktor | Hasil saat ini |
|---|---|---|
| 1 | Kaprodi mengimpor kerangka kurikulum | Berhasil. Kurikulum, mata kuliah, penempatan, CPL, dan bobot tersimpan dan sah. |
| 2 | Kaprodi mengimpor target CPL | Berhasil, selama ada kebijakan formula yang berlaku pada periodenya (G-04) |
| 3 | Kelas untuk kurikulum baru dibuka; dosen dan mahasiswa dipasang | **Berhenti.** Tidak ada jalan selain Django Admin (G-05). |
| 4 | Dosen mengunggah RPS, GPM memverifikasi, dosen mengunggah dan merilis nilai | Tidak dapat dimulai karena kelasnya belum ada |
| 5 | Sistem menghitung; Wali membaca | Tidak dapat dimulai |

Bandingkan dengan UAT Dosen (kelas K66): langkah 4 dan 5 berhasil karena kelas, peserta, dan perwalian K66 **sudah ada di data seed**.

## 7. Usulan Penutupan Gap

| No | Usulan | Jenis | Menutup | Usaha |
|---|---|---|---|---|
| 1 | **Impor "Data akademik periode" oleh Kaprodi.** Satu template, empat sheet: Kelas (kode_kelas, kode_mk, angkatan, periode), Pengampu (kode_kelas, dosen), Peserta (kode_kelas, nim), Perwalian (nim, dosen_wali, mulai, selesai). Pola Periksa → Impor sama dengan impor kurikulum. Akun yang belum ada ditolak, tidak dibuat otomatis. | IMPOR | G-05, G-01 | Sedang; meniru `kaprodi_import.py` |
| 2 | Kolom status RPS dan saringan "menunggu verifikasi" di daftar kelas | Optimasi proses | G-08 | Kecil |
| 3 | Tombol **Kembalikan RPS** dengan catatan (status kembali Draft) | TOMBOL | G-07 | Kecil |
| 4 | Template RPS terisi dari RPS Verified terbaru **mata kuliah yang sama** bila kelas belum punya RPS | Optimasi proses | G-06 | Kecil |
| 5 | Hitung capaian otomatis setelah Rilis semua nilai; pemilik CQI = dosen kelas | Optimasi proses | G-09 | Kecil |
| 6 | Satu angka acuan di detail mahasiswa (usulan: gabungan snapshot berbobot, 92,70) | Keputusan + kode kecil | G-12 | Kecil |
| 7 | Kolom "CPL di bawah ambang" di daftar mahasiswa bimbingan | Optimasi proses | G-11 | Kecil |
| 8 | Sheet Kebijakan formula di template Target CPL, atau tetap lewat Admin | Keputusan | G-04 | Kecil |

**Dampak usulan 1 terhadap dokumen analisis:**

| Dokumen | Perubahan |
|---|---|
| `analisis-kebutuhan-kaprodi.md` | Tambah **K-16 Menyiapkan data akademik periode**. Alasan: kelas, peserta, dan perwalian menjadi prasyarat K-07 sampai K-15; SRS menyebut bagian akademik, tetapi peran itu tidak ada di sistem, sehingga Kaprodi mewakilinya (sejalan dengan `00-penurunan-kebutuhan.md` kebutuhan 5 dan 6). |
| `analisis-kebutuhan-dosen-pengampu.md` §6.1 | "Kaprodi (sementara) atau bagian akademik" menjadi "Kaprodi lewat impor data akademik (K-16)" |
| `analisis-kebutuhan-dosen-wali.md` §1, §2A, §7 | "bagian akademik" menjadi "Kaprodi lewat impor data akademik (K-16)" |

## 8. Keputusan yang Dibutuhkan

| No | Keputusan | Usulan |
|---|---|---|
| 1 | Siapa yang mengimpor data akademik | Kaprodi (K-16) |
| 2 | Akun dosen dan mahasiswa yang belum ada | Ditolak saat impor; dibuat superuser |
| 3 | Pemicu resmi Hitung capaian | Otomatis setelah rilis nilai |
| 4 | Angka acuan detail mahasiswa | 92,70 (gabungan snapshot berbobot) |
| 5 | Ambang | 70; dikonfirmasi ke dosen pembimbing |
