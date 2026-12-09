# ANALISIS KEBUTUHAN SISTEM AKTOR DOSEN WALI

## 1. Pertanyaan Utama

**Bagaimana Dosen Wali memperoleh informasi capaian CPL mahasiswa bimbingannya?**

Kaprodi menyiapkan kerangka pengukuran (K-01 sampai K-06), Dosen Pengampu menyediakan nilai yang sah (K-07 sampai K-13), dan sistem menghitung capaian. Dosen Wali berada di ujung rantai tersebut. Ia tidak mengisi data pengukuran apa pun. Ia membaca capaian mahasiswa bimbingannya, lalu memberi saran akademik di luar sistem.

Penurunan kebutuhan dimulai dari informasi yang dibaca Dosen Wali, yaitu capaian CPL seorang mahasiswa bimbingan. Melalui *backward reasoning*, setiap data ditelusuri dengan pertanyaan:

> "Agar Dosen Wali dapat membaca capaian CPL mahasiswa bimbingannya, data apa yang harus tersedia lebih dahulu, dan siapa yang mengisinya?"

Penelusuran berhenti ketika mencapai data hasil sistem, data hasil Kaprodi dan Dosen Pengampu, atau data dasar perwalian. Data perwalian disiapkan bagian akademik; perhitungan capaian dilakukan sistem. Dengan demikian, kebutuhan yang diturunkan hanya mencakup tindakan yang menjadi wewenang Dosen Wali, dan seluruhnya berupa **membaca**.

## 2. Logika Penurunan Kebutuhan

Titik awal penurunan adalah nilai CPL-01 mahasiswa 2020IF001 yang dibaca Dosen Wali Demo (U04) pada masa perwalian 1 Agustus 2020 sampai 31 Juli 2021. Mahasiswa ini sama dengan contoh pada analisis Dosen Pengampu.

Agar angka itu dapat dibaca, dibutuhkan dua hal:

### A. Hubungan perwalian yang masih berlaku

Dosen Wali hanya boleh membaca mahasiswa bimbingannya. Hubungan itu disimpan per mahasiswa beserta masa berlakunya. Perwalian yang sudah berakhir tidak lagi memberi akses. Data perwalian disiapkan bagian akademik, sehingga penelusuran berhenti di sana. Kebutuhan yang muncul: **melihat daftar mahasiswa bimbingan (K-14)**.

### B. Capaian CPL mahasiswa yang sudah dihitung

Capaian dibuat sistem dari nilai Released (K-13 Dosen Pengampu), pemetaan CPMK ke CPL (K-09), dan bobot mata kuliah (K-05 Kaprodi). Ambang pembanding berasal dari K-06 Kaprodi. Dosen Wali tidak mengubah satu pun data tersebut. Kebutuhan yang muncul: **melihat capaian CPL mahasiswa bimbingan (K-15)**.

Berbeda dengan Dosen Pengampu yang membaca capaian per kelas, Dosen Wali membaca **capaian gabungan lintas mata kuliah**. Pada contoh ini, CPL-01 2020IF001 di kelas 2020-IF001-A bernilai 92,70, sedangkan gabungan dari seluruh mata kuliah yang sudah dihitung bernilai **92,08**.

### 2.1 Penelusuran Data dari Informasi yang Dibaca

Tabel: obe_student_advisor

| id | student_id | advisor_id | starts_on | ends_on |
|---|---|---|---|---|
| ADV1 | S001 | U04 | 2020-08-01 | 2021-07-31 |

Tabel: obe_achievement (satu dari beberapa kelas ditampilkan)

| id | run_id | target_id | student_id | value |
|---|---|---|---|---|
| ACH1CPL1S001 | RUN1 | TP1CPL1 | S001 | 92.70 |

**Penjelasan:** Selama 2020-08-01 sampai 2021-07-31, U04 adalah wali S001 (2020IF001). Baris capaian dibuat sistem dari kelas-kelas yang diikuti S001. Halaman detail menggabungkannya menjadi satu nilai per CPL.

| Tabel yang ditelusuri | Data yang diperlukan | Aktor / sumber |
|---|---|---|
| obe_student_advisor | student_id, advisor_id, starts_on, ends_on | Data dasar (bagian akademik); **berhenti** |
| obe_student | nim, cohort_id, user_id | Data dasar; **berhenti** |
| obe_achievement (scope Student) | student_id, target_id, run_id, value | Sistem |
| obe_achievement_source | score_id, cpmk_cpl_map_id | Sistem; menuju data Dosen Pengampu |
| obe_score (Released) | nilai sah | Dosen Pengampu (K-12, K-13); **berhenti** |
| obe_cpmk_cpl_map | kontribusi CPMK ke CPL | Dosen Pengampu (K-09); **berhenti** |
| obe_course_cpl_map | bobot mata kuliah ke CPL | Kaprodi (K-05); **berhenti** |
| obe_outcome_target | ambang | Kaprodi (K-06); **berhenti** |
| obe_imported_cpl_measurement | capaian dari workbook impor (jalur kedua) | Impor workbook; **berhenti** |

Hubungan dengan akar data: obe_student.cohort_id menuju obe_cohort, lalu ke kurikulum dan program studi. obe_achievement.target_id menuju obe_outcome_target, lalu ke CPL dan kurikulum. Kedua cabang bertemu pada program studi (obe_program).

**Hasil penurunan:** tidak ada tabel yang diisi Dosen Wali. Ditemukan dua kebutuhan baca. Pemberian saran akademik berada di luar sistem.

## 3. Hasil Penurunan Kebutuhan

| Kode | Kebutuhan Dosen Wali | Alasan Kebutuhan |
|---|---|---|
| K-14 | Melihat daftar mahasiswa bimbingan | Dosen Wali harus mengetahui mahasiswa mana yang menjadi tanggung jawabnya. Hanya mahasiswa dengan perwalian berlaku yang boleh dibaca. |
| K-15 | Melihat capaian CPL mahasiswa bimbingan | Dosen Wali memerlukan capaian setiap CPL dan perbandingannya dengan ambang untuk memutuskan perlu tidaknya saran akademik. |

### 3.1 Bukti Kebutuhan pada Basis Data

| Kode | Tabel | Data Utama |
|---|---|---|
| K-14 | obe_student_advisor | student_id, advisor_id, starts_on, ends_on |
| K-14 | obe_student | nim, cohort_id, status |
| K-15 | obe_achievement | student_id, target_id, value, status |
| K-15 | obe_achievement_source | score_id, cpmk_cpl_map_id, coefficient |
| K-15 | obe_imported_cpl_measurement | student_id, cpl_id, value, coverage_percent (jalur impor) |

Kedua kebutuhan hanya **membaca**. Tidak ada baris yang dibuat atau diubah.

## 4. Ketergantungan Antar-Kebutuhan

| Kebutuhan | Prasyarat | Alasan Ketergantungan |
|---|---|---|
| K-14 | Data perwalian (data dasar) | Daftar bimbingan diambil dari hubungan wali–mahasiswa yang masih berlaku. |
| K-15 | K-14; K-13 Dosen Pengampu; perhitungan sistem; K-05 dan K-06 Kaprodi | Capaian hanya dapat dibaca untuk mahasiswa bimbingan dan baru tersedia setelah nilai dirilis dan dihitung. |

**Urutan logis:**
1. Kaprodi menyelesaikan K-01 sampai K-06, dan bagian akademik mencatat perwalian.
2. Dosen Pengampu menyelesaikan K-07 sampai K-13 pada kelas yang diikuti mahasiswa.
3. Sistem menghitung capaian.
4. Dosen Wali membuka daftar bimbingan (K-14) lalu capaian mahasiswa (K-15).
5. Bila ada CPL di bawah ambang, Dosen Wali memberi saran akademik di luar sistem.

K-14 dapat dilakukan kapan saja selama perwalian berlaku. K-15 baru berisi angka setelah langkah 3.

## 5. Contoh Konkret Hasil Penurunan

Contoh melanjutkan data pada analisis Kaprodi dan Dosen Pengampu.

| Kebutuhan | Contoh Hasil |
|---|---|
| Data dasar perwalian | Dosen Wali Demo (U04) menjadi wali 2020IF001 (S001) dari 2020-08-01 sampai 2021-07-31 |
| Data dari Dosen Pengampu dan sistem | CPL-01 2020IF001 di kelas 2020-IF001-A = 92,70 (Achieved); kelas lain menyumbang nilai CPL-01 masing-masing |
| K-14 | Selama masa perwalian, 2020IF001 tampil di daftar bimbingan U04. Setelah 31 Juli 2021, ia tidak tampil lagi. |
| K-15 | Halaman detail 2020IF001 menampilkan CPL-01 = 92,08, CPL-02 = 90,79, CPL-03 = 89,29. Ketiganya di atas ambang 70, sehingga tidak ada saran khusus. |

## 6. Simulasi Pembacaan Data

Aksi Dosen Wali tidak mengubah basis data. Bagian ini menunjukkan data yang **dibaca** pada setiap aksi.

### 6.1 Keadaan Awal — Data yang Sudah Tersedia

Tabel: obe_student_advisor

| id | student_id | advisor_id | starts_on | ends_on |
|---|---|---|---|---|
| ADV1 | S001 | U04 | 2020-08-01 | 2021-07-31 |
| ADV61 | S061 | U04 | 2026-08-01 | — |

Tabel: obe_achievement (scope Student, CPL-01, S001; sebagian)

| run_id | kelas | value | status |
|---|---|---|---|
| RUN1 | 2020-IF001-A | 92.70 | Achieved |
| … | 2020-IF002-A | 94.90 | Achieved |
| … | 2020-IF003-A | 91.10 | Achieved |

**Penjelasan:** Baris perwalian disiapkan bagian akademik. Baris capaian dibuat sistem dari nilai Dosen Pengampu. Keduanya bukan hasil aksi Dosen Wali.

### 6.2 Aksi 1 (K-14) — Melihat Daftar Mahasiswa Bimbingan

Aturan pembacaan: advisor_id = U04, starts_on ≤ tanggal hari ini, dan ends_on kosong atau ≥ tanggal hari ini.

| Tanggal dibuka | Mahasiswa yang tampil |
|---|---|
| 15 Januari 2021 | 2020IF001 (ADV1 berlaku) |
| 10 Desember 2026 | 2026IF001 (ADV61 berlaku); 2020IF001 tidak tampil karena ADV1 sudah berakhir |

**Perubahan data:** tidak ada.

### 6.3 Aksi 2 (K-15) — Melihat Capaian CPL Mahasiswa Bimbingan

| CPL | Nilai gabungan | Ambang | Keterangan |
|---|---|---|---|
| CPL-01 | 92,08 | 70 | Di atas ambang |
| CPL-02 | 90,79 | 70 | Di atas ambang |
| CPL-03 | 89,29 | 70 | Di atas ambang |

**Perubahan data:** tidak ada.

### 6.4 Di Luar Sistem — Memberi Saran Akademik

Bila salah satu CPL di bawah ambang, Dosen Wali memberi saran, misalnya memilih mata kuliah pendukung CPL tersebut pada semester berikutnya. Saran tidak dicatat di sistem.

### 6.5 Keadaan Akhir Basis Data

| Tabel | Perubahan |
|---|---|
| Semua tabel | Tidak ada; jumlah baris sama dengan keadaan awal |

Ini adalah temuan, bukan kekosongan: seluruh kebutuhan Dosen Wali bersifat membaca.

### 6.6 Hubungan Data yang Dibaca

| Aksi | Kolom | Mengacu ke Data |
|---|---|---|
| 1 | advisor_id | Akun Dosen Wali |
| 1 | student_id | Mahasiswa (data dasar) |
| 2 | student_id | Mahasiswa bimbingan dari aksi 1 |
| 2 | target_id | Target dan ambang CPL (K-06 Kaprodi) |
| 2 | run_id | Perhitungan kelas (sistem) |

## 7. Batasan Penurunan Kebutuhan

| Hal | Alasan / Batasan |
|---|---|
| Mencatat perwalian | Wewenang bagian akademik (data dasar). |
| Memberi saran akademik | Berlangsung di luar sistem. |
| Mengubah nilai atau capaian | Bukan wewenang Dosen Wali. |
| Melihat temuan CQI | Bersifat internal mutu; ditolak untuk Dosen Wali. |
| Melihat nilai teman sekelas | Ditolak; Dosen Wali melihat RPS kelas tanpa tabel nilai. |

## 8. Catatan yang Perlu Dikonfirmasi

1. **Penomoran.** K-14 dan K-15 adalah nomor sementara, karena GPM belum dianalisis. Bila GPM dianalisis lebih dahulu dan memakai nomor tersebut, nomor wali digeser.
2. **Angka gabungan berbeda dari angka kelas.** Halaman detail memakai model poin dengan pembagian bilangan bulat. Akibatnya, untuk mahasiswa 2026IF001 setelah UAT, CPL-01 tampil 92,25, sedangkan snapshot kelas K66 bernilai 92,70. Perlu diputuskan angka mana yang menjadi acuan pembacaan.
3. **Hak akses data impor (H01).** Sudah diperbaiki (commit `99a9b63`); pemeriksa kebocoran pada 10 Des melaporkan tidak ada data di luar cakupan. Data perwalian mahasiswa workbook kini aman untuk dimasukkan.
4. **Daftar mahasiswa dengan CPL di bawah ambang** sudah tersedia sebagai kolom status dan filter pada daftar bimbingan (bagian 9). Ini mendukung keputusan "ada CPL di bawah ambang?" tanpa menambah kebutuhan baru.
5. **Data demo.** Di basis data acuan, 10 bimbingan aktif (angkatan 2026) belum punya capaian, dan 185 mahasiswa workbook belum punya wali. Untuk demo, jalankan UAT Dosen Pengampu sampai langkah Hitung terlebih dahulu.

## 9. Realisasi di Aplikasi

Kedua kebutuhan tersedia. Penanda ambang CPL ditambahkan pada 10 Desember 2026 (trace: `docs/implementation/2026-12-10-dosen-wali.md`).

| Kebutuhan | Cara di aplikasi |
|---|---|
| K-14 | Login `wali`, lalu menu **Mahasiswa & CPL**: daftar mahasiswa bimbingan dengan perwalian berlaku, pencarian NIM atau nama, kolom **Status CPL**, dan filter **Hanya mahasiswa dengan CPL di bawah ambang** |
| K-15 | Klik mahasiswa untuk membuka radar CPL, nilai per CPL, cakupan, dan mata kuliah pembentuk. Ringkasan **Perlu perhatian** dan lencana ambang menandai CPL di bawah ambang. |

Pembatasan sudah berjalan: mahasiswa di luar bimbingan menghasilkan halaman tidak ditemukan (404), dan menu CQI tertutup (403).
