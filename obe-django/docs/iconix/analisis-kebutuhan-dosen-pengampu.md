# ANALISIS KEBUTUHAN SISTEM AKTOR DOSEN PENGAMPU

## 1. Pertanyaan Utama

**Bagaimana CPL mahasiswa dapat diukur?**

Dokumen ini melanjutkan analisis kebutuhan aktor Kaprodi. Kaprodi menyiapkan kerangka pengukuran: kurikulum, mata kuliah, CPL, bobot kontribusi, serta ambang dan target. Dosen Pengampu mengisi kerangka itu dengan nilai.

Analisis memakai pendekatan *backward reasoning*, yaitu menurunkan kebutuhan dari hasil yang ingin dicapai dengan pertanyaan:

> "Agar hasil ini dapat dihasilkan, data apa yang harus tersedia terlebih dahulu?"

Penurunan berhenti ketika mencapai salah satu dari tiga jenis data berikut:

- data yang sudah disiapkan Kaprodi (K-01 sampai K-06);
- data dasar kelas, yaitu kelas, penugasan dosen, dan peserta kelas;
- data yang berada di luar kewenangan Dosen Pengampu, misalnya verifikasi RPS oleh GPM dan perhitungan capaian oleh sistem.

Tujuannya adalah memastikan setiap kebutuhan memiliki alasan yang jelas, bukan sekadar berasal dari daftar fitur aplikasi.

## 2. Logika Penurunan Kebutuhan

Penurunan dimulai dari **tabel hasil**, yaitu baris nilai CPL seorang mahasiswa. Dari sana penelusuran mengikuti kolom penghubung (*foreign key*) turun satu tabel demi satu tabel sampai ke akar, yaitu program studi. Di setiap tabel diajukan pertanyaan yang sama:

> "Agar baris ini ada, baris apa yang harus ada lebih dulu, dan siapa yang mengisinya?"

Penelusuran pada satu cabang berhenti ketika sampai di tabel milik Kaprodi, tabel data dasar, atau tabel yang diisi sistem.

### 2.1 Titik Awal: Hasil yang Ingin Dicapai

Tabel: obe_achievement

| id | run_id | target_id | student_id | value |
|---|---|---|---|---|
| ACH1CPL1S001 | RUN1 | TP1CPL1 | S001 | 92.70 |

**Penjelasan:** Mahasiswa 2020IF001 (S001) memperoleh nilai CPL-01 sebesar 92,70 dari kelas 2020-IF001-A. Baris ini dibuat sistem saat menghitung capaian, bukan diisi manusia. Sumber angkanya dicatat di tabel obe_achievement_source.

### 2.2 Pohon Penelusuran

```text
obe_achievement            CPL-01 = 92,70                       Sistem
├── obe_outcome_target     ambang 70, target 75%                Kaprodi K-06   ■ berhenti
├── obe_calculation_run    perhitungan kelas K1                 Sistem         ■ berhenti
└── obe_achievement_source jejak sumber angka                   Sistem
    ├── obe_score          skor 94, 92, 90 (Released)           DOSEN
    │   ├── obe_enrollment 2020IF001 terdaftar di K1            data dasar     ■ berhenti
    │   └── obe_assessment Tugas, UTS, Proyek/UAS               DOSEN
    │       └── obe_rps    RPS1 (Verified)                      DOSEN
    │           └── obe_class_section  2020-IF001-A             data dasar     ■ berhenti
    ├── obe_assessment_cpmk_map  Tugas, UTS → CPMK-1; UAS → CPMK-2   DOSEN
    │   └── obe_rps_cpmk   CPMK dipasang pada RPS1              DOSEN
    │       └── obe_cpmk   CPMK-1, CPMK-2                       DOSEN
    │           └── obe_course  IF001 Pemrograman               Kaprodi K-02   ■ berhenti
    └── obe_cpmk_cpl_map   CPMK-1 → CPL-01 0,90; CPMK-2 → 0,10  DOSEN
        └── obe_course_cpl_map  IF001 → CPL-01 0,10 (Approved)  Kaprodi K-05   ■ berhenti
            └── obe_curriculum_course → obe_curriculum → obe_program   (akar)
```

### 2.3 Penelusuran Langkah demi Langkah

| Langkah | Tabel | Agar baris ini ada, dibutuhkan | Kolom penghubung | Diisi oleh |
|---|---|---|---|---|
| 1 | obe_achievement | Jejak sumber angka, target, dan perhitungan | run_id, target_id | Sistem |
| 2 | obe_achievement_source | Skor, pemetaan asesmen ke CPMK, dan pemetaan CPMK ke CPL | score_id, assessment_map_id, cpmk_cpl_map_id | Sistem |
| 3 | obe_score | Peserta kelas dan asesmen. Hanya skor berstatus Released yang dibaca sistem. | enrollment_id, assessment_id | **Dosen Pengampu** |
| 4 | obe_assessment_cpmk_map | Asesmen dan CPMK dalam RPS | assessment_id, rps_cpmk_id | **Dosen Pengampu** |
| 5 | obe_cpmk_cpl_map | CPMK dalam RPS dan bobot CPL–mata kuliah milik Kaprodi | rps_cpmk_id, course_cpl_map_id | **Dosen Pengampu** |
| 6 | obe_assessment | RPS sebagai wadah | rps_id | **Dosen Pengampu** |
| 7 | obe_rps_cpmk | RPS dan CPMK | rps_id, cpmk_id | **Dosen Pengampu** |
| 8 | obe_cpmk | Mata kuliah | course_id | **Dosen Pengampu** |
| 9 | obe_rps | Kelas. Hanya RPS berstatus Verified yang dipakai sistem. | class_id | **Dosen Pengampu**; diverifikasi GPM |
| 10 | obe_enrollment, obe_class_section | — | — | Data dasar ■ berhenti |
| 11 | obe_course, obe_course_cpl_map, obe_outcome_target | — | — | Kaprodi (K-02, K-05, K-06) ■ berhenti |
| 12 | obe_curriculum_course → obe_curriculum → obe_program | — | — | Kaprodi dan data awal; **akar** |

### 2.4 Dua Syarat Status

Penelusuran tabel tidak cukup; dua status juga harus terpenuhi sebelum sistem mau membaca datanya.

| Status yang disyaratkan | Siapa yang mengubahnya | Kebutuhan yang muncul |
|---|---|---|
| obe_rps.status = Verified | GPM memverifikasi, tetapi hanya RPS yang sudah diajukan dosen | Dosen mengajukan RPS (K-11) |
| obe_score.status = Released | Dosen merilis nilai | Dosen merilis nilai (K-13) |

### 2.5 Tabel yang Tidak Ada di Jalur Penelusuran

Tabel berikut tidak dirujuk oleh obe_achievement_source, sehingga tidak menjadi prasyarat angka:

| Tabel | Keterangan |
|---|---|
| obe_rps_meeting | Rencana 16 pertemuan; syarat kelengkapan RPS, bukan sumber angka |
| obe_rubric, obe_rubric_item, obe_rubric_score | Rubrik; di aplikasi dibuat otomatis sebagai "rubrik bawaan" satu kriteria |
| obe_sub_cpmk, obe_learning_material | Rincian pembelajaran |

**Hasil penurunan:** tabel yang diisi Dosen Pengampu dikelompokkan menjadi tujuh kebutuhan.

| Tabel yang diisi dosen | Kebutuhan |
|---|---|
| obe_rps | K-07 |
| obe_cpmk, obe_rps_cpmk | K-08 |
| obe_cpmk_cpl_map | K-09 |
| obe_assessment, obe_assessment_cpmk_map | K-10 |
| obe_rps.status → Submitted | K-11 |
| obe_score (Draft) | K-12 |
| obe_score.status → Released | K-13 |

## 3. Hasil Penurunan Kebutuhan

| Kode | Kebutuhan Dosen Pengampu | Alasan Kebutuhan |
|---|---|---|
| K-07 | Menyusun RPS kelas | CPMK dan asesmen membutuhkan RPS kelas sebagai wadah. |
| K-08 | Merumuskan CPMK | CPMK menjadi perantara antara asesmen dan CPL. Tanpa CPMK, nilai asesmen tidak punya tujuan ukur. |
| K-09 | Memetakan CPMK ke CPL | Menentukan besarnya sumbangan setiap CPMK terhadap CPL. Tanpa pemetaan, nilai tidak sampai ke CPL. |
| K-10 | Menyusun asesmen dan memetakannya ke CPMK | Asesmen adalah alat ukur. Pemetaannya menentukan CPMK yang diukur dan bobotnya. |
| K-11 | Mengajukan RPS | Nilai hanya dapat dirilis dari RPS yang sudah diverifikasi GPM, dan GPM hanya memeriksa RPS yang diajukan. |
| K-12 | Memasukkan nilai asesmen | Mengisi pembilang rumus, yaitu skor setiap mahasiswa. |
| K-13 | Merilis nilai | Hanya nilai yang dirilis yang sah dihitung. Rilis mengunci nilai dan mencatat penilainya. |

### 3.1 Bukti Kebutuhan pada Basis Data

| Kode | Tabel | Data Utama |
|---|---|---|
| K-07 | obe_rps | class_id, version, title, status, author_id |
| K-08 | obe_cpmk | course_id, code, statement, bloom_domain, bloom_level, version, status |
| K-08 | obe_rps_cpmk | rps_id, cpmk_id |
| K-09 | obe_cpmk_cpl_map | rps_cpmk_id, course_cpl_map_id, contribution, rationale, status |
| K-10 | obe_assessment | rps_id, code, name, course_weight, max_score, status |
| K-10 | obe_assessment_cpmk_map | assessment_id, rps_cpmk_id, weight |
| K-11 | obe_rps | status, submitted_at |
| K-12 | obe_score | enrollment_id, assessment_id, attempt, raw_score, status, graded_by |
| K-13 | obe_score | status, released_at |

K-11 dan K-13 tidak membuat baris baru. Keduanya mengubah status baris yang dibuat oleh K-07 dan K-12.

## 4. Ketergantungan Antar-Kebutuhan

| Kebutuhan | Prasyarat | Alasan Ketergantungan |
|---|---|---|
| K-07 | Kelas dan penugasan dosen | RPS disusun untuk kelas yang diampu dosen. |
| K-08 | K-07, K-02 | CPMK milik mata kuliah dan dipasang pada RPS. |
| K-09 | K-08, K-05 | Pemetaan menghubungkan CPMK ke bobot CPL–mata kuliah yang sudah disetujui Kaprodi. |
| K-10 | K-08 | Asesmen harus mengukur CPMK pada RPS yang sama. |
| K-11 | K-07 sampai K-10 | RPS diajukan setelah isinya lengkap. |
| K-12 | K-10, peserta kelas | Skor diberikan kepada mahasiswa terdaftar untuk asesmen tertentu. |
| K-13 | K-12, RPS terverifikasi | Hanya nilai Draft yang dapat dirilis, dan RPS-nya harus sudah diverifikasi GPM. |

**Urutan logis:**

1. Kaprodi sudah menyelesaikan K-01 sampai K-06. Kelas, penugasan dosen, dan peserta kelas tersedia sebagai data dasar.
2. Dosen Pengampu menyusun RPS kelas (K-07).
3. Dosen Pengampu merumuskan CPMK (K-08), lalu memetakannya ke CPL (K-09).
4. Dosen Pengampu menyusun asesmen dan memetakannya ke CPMK (K-10).
5. Dosen Pengampu mengajukan RPS (K-11). GPM memeriksa dan memverifikasinya.
6. Dosen Pengampu memasukkan nilai (K-12), lalu merilisnya (K-13).
7. Sistem menghitung capaian CPL dari nilai yang sudah dirilis.

## 5. Contoh Konkret Hasil Penurunan

Contoh melanjutkan data pada analisis Kaprodi: kurikulum KUR-2020, mata kuliah IF001 Pemrograman, dan CPL-01. Semua data diambil dari basis data aplikasi.

| Kebutuhan | Contoh Hasil |
|---|---|
| Data dari Kaprodi | IF001 berkontribusi 0,10 terhadap CPL-01 (Approved); ambang 70 dan target 75% pada periode 2020/2021 Ganjil |
| Data dasar kelas | Kelas 2020-IF001-A, periode 2020/2021 Ganjil, diampu Dosen Demo, 10 mahasiswa termasuk 2020IF001 |
| K-07 | RPS Pemrograman 2020/2021 versi 1 untuk kelas 2020-IF001-A |
| K-08 | CPMK-1 "Menganalisis prinsip Pemrograman" (kognitif level 4); CPMK-2 "Menghasilkan dan mengevaluasi solusi Pemrograman" (kognitif level 6) |
| K-09 | CPMK-1 menyumbang 0,90 dan CPMK-2 menyumbang 0,10 terhadap CPL-01 |
| K-10 | Tugas (0,20) dan UTS (0,20) mengukur CPMK-1; Proyek/UAS (0,60) mengukur CPMK-2; skor maksimum masing-masing 100 |
| K-11 | RPS diajukan, lalu diverifikasi GPM |
| K-12 | 2020IF001 mendapat Tugas 94, UTS 92, Proyek/UAS 90 |
| K-13 | Ketiga nilai berstatus Released |

## 6. Simulasi Perubahan Data Setelah Setiap Aksi

### 6.1 Keadaan Awal — Data dari Kaprodi dan Data Dasar Kelas

Tabel: obe_course_cpl_map (hasil K-05 Kaprodi)

| id | curriculum_course_id | cpl_id | contribution | status |
|---|---|---|---|---|
| MKCPL1-1-1 | CC1-1 | CPL1 | 0.10 | Approved |

Tabel: obe_class_section

| id | curriculum_course_id | cohort_id | period_id | code |
|---|---|---|---|---|
| K1 | CC1-1 | COH1 | P1 | 2020-IF001-A |

Tabel: obe_teaching_assignment

| id | class_id | user_id | responsibility |
|---|---|---|---|
| TA1 | K1 | U02 | Coordinator |

Tabel: obe_enrollment (1 dari 10 peserta ditampilkan)

| id | class_id | student_id |
|---|---|---|
| EN1-S001 | K1 | S001 |

**Penjelasan:** Data ini menjadi acuan bagi aksi Dosen Pengampu, tetapi tidak dihitung sebagai aksinya. Bobot CPL–mata kuliah adalah hasil K-05 Kaprodi. Kelas, penugasan dosen, dan peserta kelas disiapkan sebelum perkuliahan oleh Kaprodi (sementara) atau bagian akademik. U02 adalah akun Dosen Demo.

### 6.2 Aksi 1 (K-07) — Menyusun RPS Kelas

Tabel: obe_rps

| id | class_id | version | title | status | author_id |
|---|---|---|---|---|---|
| RPS1 | K1 | 1 | RPS Pemrograman 2020/2021 | Draft | U02 |

**Penjelasan:** RPS baru berstatus Draft. Penyusunnya dicatat sebagai author_id.

### 6.3 Aksi 2 (K-08) — Merumuskan CPMK

Tabel: obe_cpmk

| id | course_id | code | statement | bloom_domain | bloom_level | version |
|---|---|---|---|---|---|---|
| CP1-1 | MK1 | CPMK-1 | Menganalisis prinsip Pemrograman | Cognitive | 4 | 1 |
| CP1-2 | MK1 | CPMK-2 | Menghasilkan dan mengevaluasi solusi Pemrograman | Cognitive | 6 | 1 |

Tabel: obe_rps_cpmk

| id | rps_id | cpmk_id |
|---|---|---|
| RC1-1 | RPS1 | CP1-1 |
| RC1-2 | RPS1 | CP1-2 |

**Penjelasan:** CPMK menjadi milik mata kuliah IF001 (MK1), sehingga dapat dipakai lagi oleh RPS lain. Tabel obe_rps_cpmk memasang CPMK itu pada RPS kelas ini.

### 6.4 Aksi 3 (K-09) — Memetakan CPMK ke CPL

Tabel: obe_cpmk_cpl_map (hanya baris untuk CPL-01)

| id | rps_cpmk_id | course_cpl_map_id | contribution |
|---|---|---|---|
| CM1-1-1 | RC1-1 | MKCPL1-1-1 | 0.90 |
| CM1-1-2 | RC1-2 | MKCPL1-1-1 | 0.10 |

**Penjelasan:** Kolom course_cpl_map_id menunjuk ke bobot IF001 → CPL-01 milik Kaprodi, bukan langsung ke CPL. Dengan begitu dosen hanya dapat memetakan CPMK ke CPL yang memang sudah ditetapkan untuk mata kuliahnya. Pada contoh ini kontribusi ke CPL-01 berjumlah 1 (0,90 + 0,10). Di basis data ada empat baris lain untuk CPL-02 dan CPL-03 yang tidak ditampilkan.

### 6.5 Aksi 4 (K-10) — Menyusun Asesmen dan Memetakannya ke CPMK

Tabel: obe_assessment

| id | rps_id | code | name | course_weight | max_score |
|---|---|---|---|---|---|
| AS1-1 | RPS1 | A1 | Tugas Pemrograman | 0.20 | 100 |
| AS1-2 | RPS1 | A2 | UTS Pemrograman | 0.20 | 100 |
| AS1-3 | RPS1 | A3 | Proyek/UAS Pemrograman | 0.60 | 100 |

Tabel: obe_assessment_cpmk_map

| id | assessment_id | rps_cpmk_id | weight |
|---|---|---|---|
| AM1-1 | AS1-1 | RC1-1 | 1 |
| AM1-2 | AS1-2 | RC1-1 | 1 |
| AM1-3 | AS1-3 | RC1-2 | 1 |

**Penjelasan:** Jumlah bobot asesmen dalam satu RPS adalah 1,00. Setiap asesmen dibagi ke CPMK dengan jumlah bobot 1. Pada contoh ini setiap asesmen hanya mengukur satu CPMK.

### 6.6 Aksi 5 (K-11) — Mengajukan RPS

Tabel: obe_rps

| id | status | submitted_at |
|---|---|---|
| RPS1 | Draft → **Submitted** | 2020-07-24 09:00 |

**Penjelasan:** Aksi ini tidak membuat baris baru. Status RPS berubah menjadi Submitted, dan waktu pengajuan dicatat.

### 6.7 Di Luar Aksi Dosen — GPM Memverifikasi RPS

Tabel: obe_rps

| id | status | verified_by | verified_at |
|---|---|---|---|
| RPS1 | Submitted → **Verified** | U03 | 2020-07-27 09:00 |

**Penjelasan:** Verifikasi adalah aksi GPM, bukan aksi Dosen Pengampu. Langkah ini ditampilkan karena menjadi syarat rilis nilai pada aksi 7. Verifikator (U03, GPM Demo) harus berbeda dari penyusun (U02).

### 6.8 Aksi 6 (K-12) — Memasukkan Nilai Asesmen

Tabel: obe_score (1 dari 10 mahasiswa ditampilkan)

| id | enrollment_id | assessment_id | attempt | raw_score | status | graded_by |
|---|---|---|---|---|---|---|
| SC1-S001-1 | EN1-S001 | AS1-1 | 1 | 94 | Draft | U02 |
| SC1-S001-2 | EN1-S001 | AS1-2 | 1 | 92 | Draft | U02 |
| SC1-S001-3 | EN1-S001 | AS1-3 | 1 | 90 | Draft | U02 |

**Penjelasan:** Nilai baru berstatus Draft dan masih dapat dikoreksi. Skor harus berada di antara 0 dan skor maksimum asesmen. Untuk satu kelas terdapat 30 baris (10 mahasiswa × 3 asesmen).

### 6.9 Aksi 7 (K-13) — Merilis Nilai

Tabel: obe_score

| id | status | released_at |
|---|---|---|
| SC1-S001-1 | Draft → **Released** | 2020-08-29 09:00 |
| SC1-S001-2 | Draft → **Released** | 2020-09-26 09:00 |
| SC1-S001-3 | Draft → **Released** | 2020-11-21 09:00 |

**Penjelasan:** Aksi ini tidak membuat baris baru. Status nilai berubah menjadi Released, lalu waktu rilis dan penilainya dicatat. Nilai Released terkunci dan menjadi satu-satunya nilai yang dihitung sistem.

### 6.10 Keadaan Akhir Basis Data

| Tabel | Jumlah Baris (contoh) | Sumber |
|---|---|---|
| obe_course_cpl_map | 1 | Data dari Kaprodi (K-05) |
| obe_class_section | 1 | Data dasar kelas |
| obe_teaching_assignment | 1 | Data dasar kelas |
| obe_enrollment | 1 (10 untuk satu kelas) | Data dasar kelas |
| obe_rps | 1 | Aksi 1; status diubah aksi 5 dan GPM |
| obe_cpmk | 2 | Aksi 2 |
| obe_rps_cpmk | 2 | Aksi 2 |
| obe_cpmk_cpl_map | 2 (6 untuk ketiga CPL) | Aksi 3 |
| obe_assessment | 3 | Aksi 4 |
| obe_assessment_cpmk_map | 3 | Aksi 4 |
| obe_score | 3 (30 untuk satu kelas) | Aksi 6; status diubah aksi 7 |

### 6.11 Hubungan Data dan Alasan Urutan Aksi

| Aksi | Foreign Key | Mengacu ke Data |
|---|---|---|
| 1 | class_id | Kelas (data dasar) |
| 1 | author_id | Dosen yang ditugaskan (data dasar) |
| 2 | course_id | Mata kuliah (K-02 Kaprodi) |
| 2 | rps_id | RPS (aksi 1) |
| 2 | cpmk_id | CPMK (aksi 2) |
| 3 | rps_cpmk_id | CPMK dalam RPS (aksi 2) |
| 3 | course_cpl_map_id | Bobot CPL–mata kuliah (K-05 Kaprodi) |
| 4 | rps_id | RPS (aksi 1) |
| 4 | rps_cpmk_id | CPMK dalam RPS (aksi 2) |
| 5 | — | Mengubah status RPS (aksi 1) |
| 6 | enrollment_id | Peserta kelas (data dasar) |
| 6 | assessment_id | Asesmen (aksi 4) |
| 7 | — | Mengubah status nilai (aksi 6) |

### 6.12 Dari Data Menjadi Angka

Data hasil ketujuh aksi cukup untuk menghitung nilai CPL-01 mahasiswa 2020IF001 dari mata kuliah IF001.

| Langkah | Perhitungan | Hasil |
|---|---|---|
| Faktor Tugas dan UTS ke CPMK-1 | 0,20 ÷ (0,20 + 0,20) | 0,50 masing-masing |
| Nilai CPMK-1 | 94 × 0,50 + 92 × 0,50 | 93,00 |
| Nilai CPMK-2 | 90 × 1 | 90,00 |
| Nilai CPL-01 dari IF001 | 93,00 × 0,90 + 90,00 × 0,10 | **92,70** |
| Dibandingkan dengan ambang | 92,70 ≥ 70 | Tercapai |

Hasil ini sama dengan yang tersimpan di basis data (tabel obe_achievement, kelas 2020-IF001-A, mahasiswa 2020IF001: 92,70, Achieved). Angka 92,70 inilah yang kemudian digabung dengan mata kuliah lain memakai faktor mata kuliah dari Kaprodi.

## 7. Hal yang Sengaja Tidak Diturunkan

| Hal | Alasan |
|---|---|
| Rencana pertemuan dan Sub-CPMK | Nilai CPL tidak melewatinya. Asesmen menempel pada RPS, bukan pada pertemuan. |
| Rubrik | Tidak dirujuk jejak sumber angka (bagian 2.5). Di aplikasi dibuat otomatis sebagai rubrik bawaan satu kriteria. |
| Melaksanakan perkuliahan dan memberikan asesmen | Terjadi di luar sistem. |
| Tindakan perbaikan CQI dan bukti pelaksanaannya | Terjadi setelah angka terbentuk, bukan prasyaratnya. |
| Memicu perhitungan capaian | Aksi sistem. Di aplikasi tersedia tombol Hitung capaian bagi dosen, Kaprodi, dan GPM; pemicu resminya belum diputuskan. |

## 8. Catatan yang Perlu Dikonfirmasi

1. **Penomoran.** K-07 sampai K-13 melanjutkan K-01 sampai K-06 milik Kaprodi. Dokumen `00-penurunan-kebutuhan.md` memakai nomor urut 7–10 (bukan kode K) dengan pembagian yang lebih kasar: nomor 7 = K-02. **K-11 Mengajukan RPS.** `00-penurunan-kebutuhan.md` menganggap verifikasi RPS bukan prasyarat angka. Di sini K-11 dimasukkan karena penelusuran bagian 2.4: sistem hanya memakai RPS berstatus Verified, dan GPM hanya memverifikasi RPS yang sudah diajukan. SRS 14 juga menyatakan bobot CPMK–CPL disusun dosen lalu diverifikasi GPM/Kaprodi.
3. **Syarat implementasi yang lebih ketat dari bisnis.** Aplikasi mewajibkan 16 pertemuan agar RPS dapat diverifikasi, dan rubrik lengkap sebelum nilai dirilis. Keduanya tidak ada di jalur penelusuran (bagian 2.5). Di aplikasi, 16 pertemuan diisi lewat sheet Pertemuan, sedangkan rubrik dibuat otomatis sebagai rubrik bawaan.
4. **Kolom status pada obe_cpmk, obe_cpmk_cpl_map, dan obe_assessment** tidak ditampilkan di simulasi. Di aplikasi, ketiganya diisi saat impor RPS (Active, Approved, Published). Persetujuan sebenarnya berada di tingkat RPS, karena sistem hanya memakai RPS berstatus Verified. Di basis data lama, obe_cpmk.status masih memakai dua kata untuk satu keadaan (Active dan Approved).
5. **Data contoh.** Semua baris diambil dari basis data aplikasi (kelas K1). Status yang tertulis menggambarkan keadaan pada setiap tahap. Di basis data, RPS1 sekarang berstatus Verified dan ketiga nilai berstatus Released.

## 9. Realisasi di Aplikasi

Sejak 26 November 2026, ketujuh kebutuhan dapat dijalankan akun Dosen Pengampu dari halaman kelas, tanpa formulir per tabel.

| Kebutuhan | Cara di aplikasi |
|---|---|
| K-07 sampai K-10 | Unduh template Excel RPS kelas, isi, lalu unggah. Hasilnya RPS versi baru berstatus Draft. |
| K-11 | Tombol Ajukan RPS |
| K-12 | Unduh template Excel nilai kelas, isi, lalu unggah. Hasilnya nilai berstatus Draft. |
| K-13 | Tombol Rilis semua nilai |

Pola unduh-isi-unggah ini mengikuti pola impor Excel pada aplikasi referensi GIBS. Impor langsung dari berkas ekspor SIAP dicatat sebagai pengembangan berikutnya.
