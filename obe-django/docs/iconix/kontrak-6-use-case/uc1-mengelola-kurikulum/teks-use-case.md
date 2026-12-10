# Teks Use Case UC1 — Mengelola Kurikulum

| | |
|---|---|
| Kode | UC1 |
| Aktor | Kaprodi |
| Tujuan | Menyiapkan kerangka kurikulum yang menjadi dasar semua perhitungan: mata kuliah, CPL, pemetaan mata kuliah ke CPL, ambang dan target CPL, serta angkatan pemakai kurikulum |
| Pemicu | Ada kurikulum baru, atau versi baru dari kurikulum yang sudah ada |
| Sumber | Kontrak 6 use case §6 UC1 (`../README.md`), baseline arahan AR-01..AR-58 (`../../baseline-bimbingan-20261210/README.md`), dan kode `obe/kaprodi_*.py` per 10 Des 2026 malam |
| Format | Rosenberg: alur utama (*basic course*) dan alur alternatif (*alternate course*). Setiap kalimat bernomor agar bisa ditelusuri di robustness, sequence, dan `jejak-uc1.md` |

## Cara membaca

- Nomor kalimat = `langkah.urutan` (contoh 4.2). Alur alternatif memakai huruf: 4a.1 berarti kalimat pertama alternatif "a" dari langkah 4.
- Nama yang dipakai di diagram ditulis persis sama di kalimat: **boundary** berbahasa Indonesia (Halaman …, Form …) dan **entity** berbahasa Inggris sesuai kode (Curriculum, Cpl, …). Lihat glosarium di bawah.
- Label sumber di akhir kalimat:
  - **[B]** tertulis di dokumen kebutuhan/kontrak use case (`../README.md` §3 dan §6);
  - **[P AR-xx]** arahan pembimbing, kodenya dari baseline bimbingan 10 Des 2026;
  - **[D]** konsep OBE umum;
  - **[I]** hanya ada di kode, perlu konfirmasi bila dijadikan aturan bisnis.

## Glosarium nama di diagram

| Nama di teks dan diagram | Jenis | Artinya |
|---|---|---|
| Halaman Beranda | boundary | Beranda Kaprodi berisi tombol fitur (`/`) |
| Halaman Daftar Kurikulum | boundary | Menu Kurikulum (`/kurikulum/`) |
| Berkas Template Kurikulum | boundary | Excel kerangka + target + angkatan, satu berkas (AR-24) |
| Form Unggah Kurikulum | boundary | Isian program studi, berkas, tombol Periksa dan Impor di halaman Kurikulum |
| Pesan Hasil Periksa/Impor | boundary | Kotak pesan hijau/merah/kuning di atas halaman setelah Periksa atau Impor |
| Halaman Detail Kurikulum | boundary | `/kurikulum/<id>/` |
| Form Edit Target | boundary | `/kurikulum/<id>/target/edit/` |
| Form Tautkan Angkatan | boundary | Isian tahun masuk + tombol Tautkan angkatan di Halaman Detail Kurikulum |
| Program | entity | Program studi (`obe_program`) |
| Curriculum | entity | Kurikulum berversi (`obe_curriculum`) |
| Course | entity | Mata kuliah (`obe_course`) |
| CurriculumCourse | entity | Penempatan mata kuliah di kurikulum + semester (`obe_curriculum_course`) |
| Cpl | entity | Capaian pembelajaran lulusan (`obe_cpl`) |
| CourseCplMap | entity | Pemetaan/bobot mata kuliah ke CPL (`obe_course_cpl_map`, kolom `contribution`, `rationale`) |
| OutcomeTarget | entity | Ambang (`threshold`) dan target % (`target_percent`) per CPL per periode |
| Period | entity | Periode akademik, mis. 2026/2027 GANJIL |
| FormulaPolicy | entity | Kebijakan formula program yang menjadi acuan target |
| Cohort | entity | Angkatan (tahun masuk) yang memakai kurikulum |

## Prasyarat

- **P1** Kaprodi sudah login dan memegang peran Kaprodi pada Program yang akan diisi. [B] [P AR-09]
- **P2** Program sudah terdaftar. [B]
- **P3** Period dan FormulaPolicy program studi sudah tersedia, karena sheet Target merujuk keduanya. [I]

Login dan pemeriksaan hak akses bukan use case (AR-09). Di sequence, pemeriksaan hak hanya ditulis sebagai catatan.

## Alur utama

**Langkah 1. Kaprodi membuka menu Kurikulum.**

- **1.1** Kaprodi menekan tombol Kurikulum di Halaman Beranda. [B] [P AR-16, AR-17, AR-48]
- **1.2** Sistem menampilkan Halaman Daftar Kurikulum: setiap Curriculum milik Program yang dikelola Kaprodi beserta jumlah mata kuliah, CPL, dan bobotnya, serta Form Unggah Kurikulum. [B] [I jumlah]

**Langkah 2. Kaprodi mengunduh template.**

- **2.1** Kaprodi menekan Unduh template di Halaman Daftar Kurikulum. [B]
- **2.2** Sistem menyediakan Berkas Template Kurikulum berisi sheet Petunjuk, Kurikulum, MataKuliah, CPL, Pemetaan_CPL, Target, dan Daftar_Periode. [B] [P AR-20, AR-24]
- **2.3** Sistem mengisi sheet Daftar_Periode dari Period, memberi contoh Target pada Period yang sedang berjalan, lalu memasang daftar pilihan (dropdown) dan batas angka. [P AR-19, AR-30] [I]

**Langkah 3. Kaprodi mengisi template dan menekan Periksa.**

- **3.1** Kaprodi mengisi Berkas Template Kurikulum di luar sistem, termasuk kolom angkatan bila angkatan pemakai kurikulum sudah diketahui. [B] [P AR-10, AR-15, AR-27]
- **3.2** Kaprodi memilih Program dan berkas pada Form Unggah Kurikulum, lalu menekan Periksa. [B]

**Langkah 4. Sistem memeriksa berkas dan menampilkan ringkasan tanpa menyimpan.**

- **4.1** Sistem membaca berkas: harus .xlsx, paling besar 5 MB, dan setiap sheet wajib memiliki judul kolom sesuai template. [B] [P AR-35] [I 5 MB]
- **4.2** Sistem memeriksa kerangka: Curriculum tepat satu baris, versi bilangan bulat ≥ 1, anggaran poin > 0 (kosong = 144), dan angkatan (boleh kosong) berupa tahun; Course berkode unik, SKS > 0, semester 1–8; Cpl berkode unik dan berpernyataan; CourseCplMap merujuk kode di sheet MataKuliah dan CPL, kontribusi > 0 dan ≤ 1, alasan wajib, setiap pasangan hanya sekali. [B] [P AR-19, AR-21, AR-22, AR-27]
- **4.3** Sistem mencocokkan setiap kode mata kuliah dengan Course yang sudah terdaftar di Program; Course lama dipakai ulang bila nama dan SKS-nya sama. [B]
- **4.4** Sistem memeriksa sheet Target: kode_cpl ada di sheet CPL, periode dikenal sebagai Period, ambang dan target 0–100, satu Cpl per Period hanya sekali, dan ada FormulaPolicy yang berlaku pada awal Period itu; baris tanpa periode dilewati. [B] [P AR-23, AR-24] [D] [I FormulaPolicy]
- **4.5** Sistem menyimpan Curriculum berstatus Approved, Course baru, CurriculumCourse, Cpl berstatus Active, CourseCplMap berstatus Approved, dan OutcomeTarget. [B]
- **4.6** Sistem menautkan setiap tahun di kolom angkatan ke Curriculum ini sebagai Cohort, dengan aturan yang sama seperti alternatif 6b. [P AR-27]
- **4.7** Karena Kaprodi menekan Periksa, sistem membatalkan seluruh penyimpanan dan penautan sehingga tidak ada data yang tersimpan. [B] [I]
- **4.8** Sistem menampilkan Pesan Hasil Periksa/Impor berisi ringkasan jumlah (mata kuliah baru dan dipakai ulang, CPL, bobot, target, angkatan) di Halaman Daftar Kurikulum. [B]

**Langkah 5. Kaprodi menekan Impor dan sistem menyimpan.**

- **5.1** Kaprodi memilih berkas yang sama lagi pada Form Unggah Kurikulum, lalu menekan Impor. [B] [I]
- **5.2** Sistem menjalankan langkah 4.1–4.6 sekali lagi tanpa membatalkan penyimpanan, lalu menampilkan Pesan Hasil Periksa/Impor "Impor berhasil". [B]

**Langkah 6. Sistem menampilkan detail kurikulum.**

- **6.1** Sistem menampilkan Halaman Detail Kurikulum berisi Curriculum, CurriculumCourse beserta Course, Cpl, matriks CourseCplMap beserta alasannya, Cohort yang tertaut, dan OutcomeTarget. [B]

## Alur alternatif

**4a. Ada isian yang salah**

- **4a.1** Pada langkah 4.1–4.6 sistem menemukan satu atau lebih kesalahan, misalnya kolom hilang, isian wajib kosong, angka di luar batas, kode rujukan tidak ada, Course lama dengan nama atau SKS berbeda, atau angkatan yang sudah memakai kurikulum lain dan punya riwayat akademik (README kontrak menyebut galat angkatan ini 4d). [B] [P AR-35]
- **4a.2** Sistem menolak seluruh berkas, tidak menyimpan apa pun, dan menampilkan ulang Halaman Daftar Kurikulum dengan Pesan Hasil Periksa/Impor berisi galat per sheet dan baris (paling banyak 30). [B] [I 30 pesan]
- **4a.3** Kaprodi memperbaiki berkas lalu kembali ke langkah 3.2. [B]

**4b. Kode dan versi kurikulum sudah ada**

- **4b.1** Saat memeriksa kerangka, sistem menemukan Curriculum dengan Program, kode, dan versi yang sama. [B] [P AR-28]
- **4b.2** Sistem menolak berkas dengan pesan galat bahwa versi sudah dipakai dan perubahan dilakukan dengan versi baru. [B] [P AR-28]
- **4b.3** Kaprodi menaikkan versi di sheet Kurikulum lalu kembali ke langkah 3.2. [B]

**4c. Ada CPL tanpa pemetaan**

- **4c.1** Sistem menemukan Cpl yang tidak punya satu pun CourseCplMap. [B]
- **4c.2** Sistem tetap meloloskan Periksa dan Impor, tetapi menambahkan peringatan bahwa Cpl itu "belum diukur mata kuliah mana pun" pada Pesan Hasil Periksa/Impor. [B]

**6a. Kaprodi mengubah ambang atau target di web**

- **6a.1** Kaprodi menekan Edit target di Halaman Detail Kurikulum. [B] [P AR-24]
- **6a.2** Sistem menampilkan Form Edit Target berisi setiap OutcomeTarget kurikulum ini (Period, Cpl, ambang, target). [B]
- **6a.3** Kaprodi mengubah ambang atau target, mengisi alasan, lalu menekan Simpan perubahan. [B] [I alasan]
- **6a.4** Sistem memeriksa bahwa alasan terisi, ambang dan target berupa angka 0–100, dan sedikitnya satu nilai berubah. [D] [I]
- **6a.5** Sistem menyimpan OutcomeTarget yang berubah beserta penetap dan waktunya; nilai lama dicatat di log audit, dan hasil perhitungan yang sudah ada tidak ikut berubah. [I]
- **6a.6** Sistem menampilkan Halaman Detail Kurikulum dengan pesan "n target CPL diperbarui". [I]
- **6a.7** Bila pemeriksaan 6a.4 gagal, sistem menampilkan ulang Form Edit Target dengan pesan galat dan isian terakhir. [I]

**6b. Kaprodi menambah angkatan setelah impor**

- **6b.1** Kaprodi mengisi tahun masuk pada Form Tautkan Angkatan di Halaman Detail Kurikulum, lalu menekan Tautkan angkatan. [B] [P AR-27]
- **6b.2** Sistem memastikan Curriculum sudah sah (Approved) dan tahun masuk 1900–9999. [I]
- **6b.3** Sistem mencari Cohort pada Program dengan tahun masuk itu; bila belum ada, sistem membuat Cohort baru berstatus Active. [I]
- **6b.4** Sistem menautkan Cohort ke Curriculum ini, kecuali Cohort sudah memakai kurikulum lain dan punya riwayat akademik (mahasiswa, kelas, atau data impor). [I] [P AR-27]
- **6b.5** Sistem menampilkan ulang Halaman Detail Kurikulum dengan pesan berhasil, "sudah tertaut", atau pesan galat. [I]

## Hasil

- **Setelah Impor:** satu Curriculum baru berstatus `Approved`, Course baru (atau Course lama dipakai ulang), CurriculumCourse, Cpl berstatus `Active`, CourseCplMap berstatus `Approved`, OutcomeTarget, dan Cohort dari kolom angkatan tersimpan. Jejak impor tercatat di log audit [I].
- **Setelah Periksa:** tidak ada data yang berubah; Kaprodi hanya melihat ringkasan atau daftar galat.
- **Setelah 6a:** OutcomeTarget yang diubah menyimpan nilai baru beserta penetap dan waktunya.
- **Setelah 6b:** Cohort tertaut ke Curriculum.

## Aturan isi berkas (ringkas, sesuai kode 10 Des 2026)

| Sheet | Kolom | Tabel | Aturan | Sumber |
|---|---|---|---|---|
| Kurikulum | kode, versi, anggaran_poin, angkatan | `obe_curriculum`, `obe_cohort` | Tepat satu baris. Versi bilangan bulat ≥ 1; kode+versi belum dipakai. Anggaran poin > 0 (kosong = 144). angkatan boleh kosong; isinya tahun, dipisah titik koma (2028;2029) | [B] [P AR-27, AR-28] |
| MataKuliah | kode, nama, sks, semester | `obe_course`, `obe_curriculum_course` | Kode unik di berkas. SKS > 0. Semester 1–8. Kode lama dipakai ulang bila nama dan SKS sama | [B] [P AR-19] |
| CPL | kode, pernyataan | `obe_cpl` | Kode unik. Pernyataan wajib | [B] |
| Pemetaan_CPL (dulu Bobot) | kode_mk, kode_cpl, kontribusi, alasan | `obe_course_cpl_map` | Kode dari dropdown dan harus ada. **Kontribusi > 0 dan ≤ 1.** Alasan wajib. Setiap pasangan sekali | [B] [P AR-20, AR-21, AR-22] |
| Target | kode_cpl, periode, ambang, target | `obe_outcome_target` | kode_cpl ada di sheet CPL; periode dari dropdown; ambang dan target 0–100; satu CPL per periode sekali; baris tanpa periode dilewati | [B] [P AR-23, AR-24] |
| Daftar_Periode | periode | `obe_period` | Rujukan dropdown, tidak dibaca saat impor | [I] |

## Fitur di layar yang sama tetapi di luar teks UC1 (perlu konfirmasi)

Fitur ini ada di kode dan terlihat di tangkapan layar, tetapi **tidak** ada di alur kontrak. Tidak digambar di robustness/sequence UC1 supaya diagram tetap sesedikit mungkin (AR-14).

| Fitur | Kode | Status | Usulan |
|---|---|---|---|
| Tombol **Edit kerangka**: revisi kurikulum lewat formulir web, disimpan sebagai versi baru | `kaprodi_views.curriculum_edit` (kaprodi_views.py:200–226) → `kaprodi_edit.save_curriculum_revision` (kaprodi_edit.py:58–80) | [I] **Disembunyikan** (keputusan pengguna 11 Des 2026): tombolnya tidak tampil lagi di Halaman Detail Kurikulum (`curriculum_detail.html:5`), rute `/kurikulum/<id>/edit/` tetap ada | Perubahan kerangka = impor versi baru (A-1, A-6, AR-27). Tidak digambar |
| **Target CPL**: unduh template target + Periksa/Impor terpisah di detail kurikulum | `kaprodi_views.target_template`, `target_import`; `kaprodi_import.import_target_workbook` (kaprodi_import.py:443–477) | [I] **Dipertahankan** (keputusan pengguna 11 Des 2026) untuk target **periode baru**; Edit target (6a) hanya mengubah target yang sudah ada. Petunjuk template sudah menjelaskannya (kaprodi_import.py:57–58) | Belum masuk teks UC1 (sesedikit mungkin, AR-14). Bila Pak Edy meminta, jadikan alternatif 6c |
| **Data Akademik** (dulu "data dasar"): mahasiswa, kelas, pengampu, peserta, perwalian | `kaprodi_views.basic_template`, `basic_import` | Asumsi A-4, pertanyaan Q2 kontrak | Tetap di luar UC1 sampai Q2 dijawab |
| **Dari workbook**: konversi workbook asesmen prodi ke template | `kaprodi_views.workbook_convert` (kaprodi_views.py:286–304) | Disebut di kontrak §6 (Layar), AR-26 | Cara lain mengisi Berkas Template Kurikulum (langkah 3.1); tidak perlu diagram sendiri |
| Bagian **Kelas** di Halaman Detail Kurikulum | `kaprodi_views._class_rows` | Hanya tampilan | Tidak dimasukkan ke 6.1 |

## Hubungan dengan kontrak §6 UC1 (sudah disamakan 11 Des 2026)

1. Langkah 4 kontrak dipecah menjadi kalimat 4.1–4.8 agar setiap pemeriksaan punya nomor sendiri di tabel jejak.
2. Penautan angkatan dari kolom Excel (langkah 5 kontrak) ditulis sebagai **4.6 di alur utama**, karena tombol Periksa juga menjalankannya lalu membatalkannya (4.7). Keputusan pengguna 11 Des 2026.
3. Galat angkatan (4d di kontrak) digabung ke 4a.1, karena perlakuannya sama: seluruh berkas ditolak.
4. Alternatif 6b = menambah angkatan berikutnya setelah impor (AR-27).
5. Batas kontribusi pemetaan > 0 dan ≤ 1 (AR-21). Template berisi baris contoh dummy (2.3).
