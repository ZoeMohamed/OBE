# Kontrak 6 Use Case OBELIKS

| | |
|---|---|
| Status | **Draf kontrak, menunggu persetujuan Pak Edy (pembimbing 1)** |
| Dibuat | 10 Desember 2026, setelah bimbingan dengan pembimbing 2 |
| Dipakai untuk | (1) bahan diskusi dengan Pak Edy; (2) acuan agen dokumentasi yang menyusun diagram ICONIX dan Bab 3–4 |
| Gambar use case | [use-case-6.png](use-case-6.png) (sumber: [use-case-6.svg](use-case-6.svg), skrip [sumber/gambar_use_case.py](sumber/gambar_use_case.py)) |
| Aplikasi | `obe-django/` (Django). Semua halaman di dokumen ini sudah bisa dibuka |

Dokumen ini menetapkan **lingkup akhir aplikasi**: 6 use case, 4 aktor, dan asumsi yang menyertainya. Kalau ada dokumen lama yang bertentangan dengan dokumen ini, **dokumen ini yang berlaku**. Contohnya rancangan 13 use case, form per entity, dan langkah GPM.

---

## 1. Ringkasan dalam satu paragraf

OBELIKS mengukur ketercapaian CPL mahasiswa. Rantainya: **nilai asesmen → CPMK → CPL → dibandingkan dengan ambang**. Aplikasi existing belum punya form input bagi Kaprodi dan Dosen, dan SIAP tidak punya format kerangka kurikulum. Karena itu, semua data masuk lewat **unggah Excel**:
- Kaprodi mengunggah kurikulum.
- Dosen Pengampu mengunggah RPS dan nilai, lalu merilis nilai.
- Sistem menghitung capaian.
- Kaprodi, Dosen Pengampu, Dosen Wali, dan Mahasiswa melihat hasilnya sebagai radar, matriks, dan jejak capaian. Bedanya hanya cakupan data yang boleh dilihat.

---

## 2. Sumber keputusan

> **Baseline rinci:** [../baseline-bimbingan-20261210/README.md](../baseline-bimbingan-20261210/README.md) berisi 58 arahan dosen (AR-01..AR-58) dengan kutipan asli transkrip, menit rekaman, dan status. K1–K17 di bawah adalah ringkasannya.

Transkrip bimbingan tidak disimpan di repo. Menit di bawah merujuk ke rekaman milik pengguna.

| No | Keputusan | Sumber |
|---|---|---|
| K1 | Use case diringkas menjadi 6: Mengelola Kurikulum, Mengelola RPS, Mengelola Nilai, Melihat Radar CPL (per mahasiswa), Melihat Matriks CPL, dan Melihat Jejak Capaian (include dari Radar) | Bimbingan bagian 2b, 7:26–11:13 |
| K2 | Login, halaman Perkuliahan, dan radar agregat **tidak** dijadikan use case | 2b, 9:27–10:36 dan 11:41 |
| K3 | Kurikulum, RPS, dan nilai diasumsikan berasal dari aplikasi lain dalam bentuk Excel | 2b, 20:21–20:28 |
| K4 | RPS yang diunggah dianggap sudah terverifikasi. Verifikator direncanakan sebagai aplikasi terpisah | 2a, 13:19–15:19 |
| K5 | CQI **tidak dihapus**, tetapi disembunyikan sementara di seluruh alur | 2a, 10:57–11:12; diperjelas pengguna 10 Des |
| K6 | Beranda Kaprodi hanya berisi tombol fitur. Dashboard lama menjadi menu **Radar CPL** | 2a, 3:11–4:50 |
| K7 | Nama menu: Kurikulum (paling atas), Radar CPL, Radar Mahasiswa, Matriks CPL, dan Perkuliahan (sebelumnya "Kelas dan RPS") | 2a, 4:42 dan 11:40; 2b, 3:00–5:09 |
| K8 | Kaprodi boleh melihat detail RPS, tetapi tidak punya tombol Hitung capaian | 2a, 5:09 dan 6:22–6:35 |
| K9 | Perkuliahan disaring per tahun ajaran dan ganjil/genap, dengan pilihan awal periode sekarang | 2a, 9:58–10:33 dan 12:16 |
| K10 | Di Jejak Capaian, nilai di bawah ambang diberi warna | 2a, 16:00–16:41 |
| K11 | Excel Kaprodi digabung menjadi satu berkas (kerangka dan target) | Bimbingan bagian 1 ("Dijadiin satu semua") |
| K12 | Excel RPS dibuat satu sheet, dengan dropdown untuk kolom kode dan sel lain dikunci | Bagian 1 |
| K13 | Excel Nilai dipisah dari Excel RPS: satu tab, kolom mengikuti tabel nilai (`obe_score`) | Bagian 1 |
| K14 | Nama, kolom, dan aturan template **mengikuti database** | Bagian 1 ("Sesuai database aja") |
| K15 | Dosen Wali hanya melihat. Detail RPS hanya untuk Dosen Pengampu (dan Kaprodi, lihat K8) | Bagian 1 |
| K16 | Diagram dibuat dari database dan kode yang sudah ada, dengan acuan buku Rosenberg. Diagram dibuat sesedikit mungkin, tetapi pemetaannya harus jelas (milestone) | 2b, 6:59–7:13 dan 13:33–16:02 |
| K17 | Kontrak dikirim ke Pak Edy hari ini, dengan urutan: sepakati isi tulisan → tunjukkan program (bukan kode) → ACC → selesaikan laporan | 2b, 20:05–22:28 |

**Dampak ke keputusan lama** di [../KEPUTUSAN-MVP.md](../KEPUTUSAN-MVP.md):
- D-13 (dua template Kaprodi) **diganti oleh K11**.
- D-06 (UC-14 Sahkan kurikulum ditunda) tetap berlaku dan sejalan dengan K1.
- D-12 (hasil impor langsung sah) tetap berlaku.

---

## 3. Batas sistem dan asumsi

| Kode | Asumsi | Akibatnya di aplikasi |
|---|---|---|
| A-1 | Data kurikulum, RPS, dan nilai dibuat di luar OBELIKS lalu diunggah sebagai Excel | Tidak ada form tambah/ubah/hapus per tabel sebagai use case |
| A-2 | Sistem memeriksa berkas sebelum menyimpan: nama sheet, nama kolom, isian wajib, angka, dan kode yang dirujuk harus ada | Satu kesalahan menggagalkan seluruh berkas, dan tidak ada data yang tersimpan |
| A-3 | RPS yang diunggah dianggap sudah diverifikasi oleh aplikasi verifikator di luar sistem | Saat Ajukan, RPS langsung `Verified` oleh akun sistem "Aplikasi Verifikator" (AR-33). Lihat catatan di UC2 |
| A-4 | Data akademik (mahasiswa, kelas, pengampu, peserta, perwalian) tersedia dari SIAP | Saat ini diimpor lewat berkas "Data Akademik" (dulu "data dasar", AR-58; lihat Q2) |
| A-5 | CQI disembunyikan sementara. Rekomendasi AI dan Django Admin di luar lingkup | Kode dan data CQI tetap ada. Menu dan halaman `/cqi/` tidak tampil bagi aktor (404), dan bisa dimunculkan lagi dengan setelan `OBE_SHOW_CQI=1`. Menu Administrasi hanya untuk superuser |
| A-6 | Kurikulum yang sudah diimpor tidak diubah. Perubahan dilakukan lewat versi baru (D-14) | Impor ulang dengan versi yang sama ditolak |

---

## 4. Aktor, menu, dan cakupan data

| Aktor | Akun demo | Menu yang tampil | Data yang boleh dilihat |
|---|---|---|---|
| Kaprodi | `kaprodi` | Beranda, Kurikulum, Radar CPL, Radar Mahasiswa, Matriks CPL, Perkuliahan | Semua mahasiswa dan kelas di program studinya |
| Dosen Pengampu | `dosen` | Radar CPL, Radar Mahasiswa, Matriks CPL, Perkuliahan | Kelas yang dia ampu dan peserta kelas tersebut |
| Dosen Wali | `wali` | Radar CPL, Radar Mahasiswa, Matriks CPL | Mahasiswa bimbingan yang perwaliannya aktif |
| Mahasiswa | `mahasiswa` | Radar Mahasiswa (milik sendiri) | Dirinya sendiri |

Password akun demo tidak ditulis di sini. Lihat [../../../uat/UAT-kaprodi.md](../../../uat/UAT-kaprodi.md) atau tanyakan ke pengguna. Akun `gpm` masih ada di database, tetapi perannya keluar dari lingkup (K4).

Kode pembatas akses: `obe/permissions.py` (`students_for`, `classes_for`, `achievements_for`, `role_codes`) dan menu di `obe/context_processors.py`.

---

## 5. Diagram use case

![Use case OBELIKS](use-case-6.png)

| Use case | Kaprodi | Dosen Pengampu | Dosen Wali | Mahasiswa |
|---|:-:|:-:|:-:|:-:|
| UC1 Mengelola Kurikulum | ✓ | | | |
| UC2 Mengelola RPS | | ✓ | | |
| UC3 Mengelola Nilai | | ✓ | | |
| UC4 Melihat Radar CPL Mahasiswa | ✓ | ✓ | ✓ | ✓ |
| UC5 Melihat Matriks CPL | ✓ | ✓ | ✓ | |
| UC6 Melihat Jejak Capaian | «include» dari UC4 | | | |

Relasi «include» hanya satu, yaitu UC4 → UC6. Login tidak digambar (K2).

---

## 6. Spesifikasi use case

Formatnya mengikuti Rosenberg: alur utama (*basic course*) dan alur alternatif (*alternate course*). Kolom "Layar" menjadi dasar GUI storyboard.

### UC1. Mengelola Kurikulum

| | |
|---|---|
| Aktor | Kaprodi |
| Tujuan | Menyiapkan kerangka kurikulum yang menjadi dasar semua perhitungan: mata kuliah, CPL, pemetaan mata kuliah ke CPL, serta ambang dan target CPL |
| Prasyarat | Kaprodi sudah login. Program studi sudah ada |
| Pemicu | Ada kurikulum baru, atau versi baru dari kurikulum yang sudah ada |

**Alur utama**
1. Kaprodi membuka menu **Kurikulum**. Sistem menampilkan daftar kurikulum.
2. Kaprodi menekan **Unduh template**. Sistem memberikan berkas Excel berisi sheet Petunjuk dan baris contoh dummy, dengan dropdown dan batas angka.
3. Kaprodi mengisi template di luar sistem, lalu mengunggahnya dan menekan **Periksa**.
4. Sistem membaca berkas dan memeriksa aturannya (lihat tabel aturan di bawah), lalu menampilkan ringkasan tanpa menyimpan apa pun.
5. Kaprodi menekan **Impor**. Sistem menyimpan kurikulum (`Approved`), mata kuliah, CPL (`Active`), pemetaan CPL (`Approved`), dan target CPL, lalu menautkan angkatan yang tertulis di kolom `angkatan` (AR-27).
6. Sistem menampilkan detail kurikulum: mata kuliah, CPL, bobot, angkatan, dan target.

**Alur alternatif**
- 4a. Ada isian yang salah. Sistem menolak seluruh berkas dan menuliskan baris serta kolom yang salah. Kaprodi memperbaiki berkas lalu kembali ke langkah 3.
- 4b. Kode dan versi kurikulum sudah ada. Sistem menolak berkas dan meminta versi dinaikkan (A-6).
- 4c. Ada CPL yang belum punya baris bobot. Sistem tetap mengizinkan impor, tetapi menampilkan peringatan.
- 6a. Kaprodi mengubah ambang atau target langsung di web (halaman Edit target).
- 4d. Angkatan di kolom `angkatan` sudah punya mahasiswa atau kelas di kurikulum lain. Seluruh berkas ditolak (termasuk dalam galat 4a).
- 6b. Kaprodi menautkan angkatan berikutnya lewat tombol Tautkan angkatan di detail kurikulum.

**Aturan isi template kerangka** (sesuai `obe/kaprodi_import.py`)

| Sheet | Kolom | Tabel database | Aturan |
|---|---|---|---|
| Kurikulum | kode, versi, anggaran_poin, angkatan (opsional) | `obe_curriculum`; angkatan → `obe_cohort.curriculum` | Tepat satu baris. Versi bilangan bulat ≥ 1. Anggaran poin > 0 (kosong = 144). Angkatan: tahun, dipisah titik koma |
| MataKuliah | kode, nama, sks, semester | `obe_course`, `obe_curriculum_course` | Kode unik. SKS > 0. Semester 1–8. Kode lama dipakai ulang jika nama dan SKS-nya sama |
| CPL | kode, pernyataan | `obe_cpl` | Kode unik. Pernyataan wajib |
| Pemetaan_CPL (dulu "Bobot") | kode_mk, kode_cpl, kontribusi, alasan | `obe_course_cpl_map` (`contribution`, `rationale`) | Kode dipilih dari dropdown. Kontribusi > 0 dan **≤ 1** (AR-21). **Alasan wajib**. Setiap pasangan hanya sekali |
| Target (berkas yang sama) | kode_cpl, periode, ambang, target | `obe_outcome_target` (`threshold`, `target_percent`) | Kode dan periode dipilih dari dropdown. Satu CPL per periode hanya sekali |
| Daftar_Periode | periode | `obe_period` | Rujukan untuk dropdown, tidak dibaca saat impor |

Catatan: kolom `alasan` ada di sheet Pemetaan_CPL dan tersimpan di `obe_course_cpl_map.rationale`, jadi sudah sesuai database. Di bimbingan bagian 1 sempat dikira salah. Berkas lama yang masih memakai sheet `Bobot` tetap diterima.

| Komponen | Isi |
|---|---|
| Layar | `/kurikulum/` (daftar), `/kurikulum/impor/` (unggah dan periksa), `/kurikulum/<id>/` (detail), `/kurikulum/<id>/target/edit/` (edit target), `/kurikulum/konversi-workbook/` (ubah workbook asesmen ke template) |
| Kode | `obe/kaprodi_views.py`, `obe/kaprodi_import.py` (`import_curriculum_workbook`, `import_target_workbook`), `obe/workbook_convert.py` |
| Template | `templates/obe/curriculum_list.html`, `curriculum_detail.html`, `target_edit.html` |
| Entity | Program, Curriculum, Course, CurriculumCourse, Cpl, CourseCplMap, OutcomeTarget, Period, FormulaPolicy, Cohort |
| Contoh berkas | `uat/template-contoh/A-kerangka-kurikulum.xlsx` (kerangka dan target dalam satu berkas) |

### UC2. Mengelola RPS

| | |
|---|---|
| Aktor | Dosen Pengampu |
| Tujuan | Menyimpan RPS kelas: pertemuan, CPMK, hubungan CPMK ke CPL, asesmen dan bobotnya, serta asesmen mana yang mengukur CPMK mana |
| Prasyarat | UC1 selesai (CPL dan pemetaan CPL mata kuliah sudah ada). Dosen ditugaskan di kelas tersebut |

**Alur utama**
1. Dosen membuka **Perkuliahan**. Sistem menampilkan kelas yang diampu, dikelompokkan per mata kuliah, untuk periode sekarang.
2. Dosen memilih kelas. Sistem menampilkan halaman kelas beserta langkah-langkahnya.
3. Dosen menekan **Unduh template RPS**. Sistem memberikan Excel yang sudah berisi daftar CPL mata kuliah dari Kaprodi.
4. Dosen mengisi lalu mengunggah berkas. Sistem memeriksa dan menyimpan RPS sebagai `Draft`.
5. Dosen menekan **Ajukan**. Sistem langsung mengubah status RPS menjadi `Verified` atas nama "Aplikasi Verifikator" (asumsi A-3, AR-33), sehingga nilai bisa diunggah.

**Alur alternatif**
- 4a. Berkas salah, misalnya kode CPL tidak dikenal, atau jumlah bobot asesmen tidak sama dengan 1. Seluruh berkas ditolak dan sistem menampilkan daftar kesalahan.
- 4b. Dosen menyusun RPS di browser (`/classes/<id>/rps/edit/`), bukan dengan Excel. Fitur ini ada, tetapi bukan alur utama.

**Catatan status `Verified`:** database melarang pembuat RPS memverifikasi RPS-nya sendiri (constraint `rps_check_0`). Karena itu verifikasi dicatat atas nama akun sistem `SYS-VERIFIKATOR` ("Aplikasi Verifikator"), yang dibuat otomatis saat pertama dipakai (`services.submit_and_verify_rps`). Pemeriksaan kelengkapan RPS tetap sama, dan riwayatnya tercatat di `obe_approval`. Alur GPM lama tetap ada di kode dan bisa diaktifkan lagi dengan `OBE_AUTO_VERIFY_RPS=0`.

Template RPS berupa **satu sheet `RPS_Kelas`** (K12). Setiap bagian diawali penanda `[Nama]`. Sel isian berwarna kuning, sel lain dikunci, dan kolom kode memakai dropdown.

| Bagian | Kolom | Tabel | Dropdown |
|---|---|---|---|
| [Daftar_CPL] | kode_cpl, pernyataan, bobot_mk_dari_kaprodi | Rujukan (dibaca saja) | — |
| [RPS] | judul | `obe_rps` | — |
| [Pertemuan] | minggu, materi, metode, menit | `obe_rps_meeting` | minggu terisi dan dikunci |
| [CPMK] | kode, pernyataan, ranah_bloom, level_bloom | `obe_cpmk`, `obe_rps_cpmk` | ranah (saran), level 1–6 |
| [CPMK_CPL] | kode_cpmk, kode_cpl, kontribusi, alasan | `obe_cpmk_cpl_map` | kode_cpmk dari [CPMK], kode_cpl dari [Daftar_CPL] |
| [Asesmen] | kode, nama, jenis, bobot, skor_maks, batas_waktu | `obe_assessment` (`course_weight` 0–1, `max_score` > 0) | jenis (saran), bobot 0–1 |
| [Asesmen_CPMK] | kode_asesmen, kode_cpmk, bobot | `obe_assessment_cpmk_map` (`weight` 0–1) | kode_asesmen dari [Asesmen], kode_cpmk dari [CPMK] |

Berkas RPS format lama (satu sheet per bagian) masih diterima.

| Komponen | Isi |
|---|---|
| Layar | `/classes/` (Perkuliahan), `/classes/<id>/` (halaman kelas), `/classes/<id>/template/rps/` |
| Kode | `obe/dosen_import.py` (`import_rps_workbook`, `build_rps_template`), `obe/services.py` (`submit_rps`, `verify_rps`), `obe/views.py` (`classes`, `class_detail`, `class_action`) |
| Entity | ClassSection, TeachingAssignment, Rps, RpsMeeting, Cpmk, RpsCpmk, CpmkCplMap, Assessment, AssessmentCpmkMap, CourseCplMap (dibaca) |
| Contoh berkas | `uat/template-contoh/D-rps-kelas.xlsx` |

### UC3. Mengelola Nilai

| | |
|---|---|
| Aktor | Dosen Pengampu |
| Tujuan | Memasukkan nilai asesmen, merilisnya, dan menghitung capaian kelas |
| Prasyarat | RPS kelas berstatus `Verified` (UC2). Target CPL periode itu sudah ada (UC1) |

**Alur utama**
1. Di halaman kelas, dosen menekan **Unduh template nilai**.
2. Dosen mengisi nilai per mahasiswa per asesmen, lalu mengunggahnya. Sistem menyimpan nilai sebagai `Draft`.
3. Dosen menekan **Rilis**. Status nilai menjadi `Released` dan terkunci.
4. Dosen menekan **Hitung capaian**. Sistem menghitung capaian setiap mahasiswa dan kelas (lihat bagian 7).

**Alur alternatif**
- 2a. Berkas berasal dari ekspor SIAP atau sheet mata kuliah di workbook. Sistem mengenali formatnya, mencocokkan kolom ke asesmen, dan melaporkan NIM yang dilewati.
- 2b. Nilai yang sudah `Released` tidak diubah oleh unggahan ulang.
- 4a. Ada mahasiswa yang nilainya belum lengkap atau belum dirilis. Mahasiswa itu dilewati. Jika tidak ada mahasiswa yang valid, perhitungan dibatalkan.
- 4b. Kaprodi tidak punya tombol Hitung capaian (K8). Server juga menolaknya.

| Komponen | Isi |
|---|---|
| Layar | `/classes/<id>/` (bagian Nilai dan Capaian), `/classes/<id>/template/nilai/`, `/classes/<id>/nilai/edit/` (isi di browser, alternatif) |
| Kode | `obe/dosen_import.py` (`import_score_workbook`, `build_score_template`), `obe/services.py` (`release_class_scores`, `calculate_class`) |
| Entity | Enrollment, Assessment, Score (`status` Draft → Released, `graded_by`), CalculationRun, Achievement, AchievementSource, OutcomeTarget, FormulaPolicy |
| Contoh berkas | `uat/template-contoh/E1-nilai-template.xlsx`, `E2-nilai-ekspor-siap.xlsx` |

Template nilai berupa **satu tab `Nilai`** (K13): kolom `nim, nama, kode_asesmen, asesmen, skor_maks, nilai`. Satu baris berisi satu nilai (`obe_score.raw_score`). Hanya kolom `nilai` yang bisa diisi, dan Excel membatasinya 0 sampai skor_maks. Format lama (kolom A1/A2) masih diterima.

### UC4. Melihat Radar CPL Mahasiswa

| | |
|---|---|
| Aktor | Kaprodi, Dosen Pengampu, Dosen Wali, Mahasiswa |
| Tujuan | Melihat capaian setiap CPL untuk satu mahasiswa dan mengetahui CPL mana yang di bawah ambang |
| Prasyarat | Ada capaian, baik dari UC3 maupun dari workbook historis |

**Alur utama**
1. Aktor membuka **Radar Mahasiswa**. Sistem menampilkan daftar mahasiswa sesuai cakupan aktor (bagian 4). Bagi mahasiswa, menu ini langsung membuka radarnya sendiri.
2. Aktor memilih satu mahasiswa. Sistem menampilkan grafik radar CPL dan tabel nilai per CPL. CPL yang di bawah ambang ditandai.
3. Aktor memilih satu CPL atau mata kuliah untuk melihat asal nilainya. Langkah ini masuk ke **UC6**.

**Alur alternatif**
- 1a. Aktor menyaring daftar dengan "hanya yang perlu perhatian" (ada CPL di bawah ambang).
- 2b. Aktor memilih "Capaian sampai semester N". Sistem menampilkan capaian kumulatif dari semester 1 sampai N, relatif terhadap angkatan mahasiswa (AR-52, AR-55).
- 2a. Aktor membuka mahasiswa di luar cakupannya. Sistem menampilkan "tidak ditemukan" (404).

| Komponen | Isi |
|---|---|
| Layar | `/students/` (daftar), `/students/<nim>/cpl/` (radar satu mahasiswa) |
| Kode | `obe/views.py` (`students`, `student_cpl_detail`), `obe/services.py` (`build_student_cpl_profile`, `build_imported_student_profile`, `annotate_cpl_thresholds`, `student_attention`) |
| Entity | Student, StudentAdvisor, Enrollment, Achievement, OutcomeTarget, ImportedCplMeasurement (jalur workbook) |

Menu **Radar CPL** (`/radar/`) menampilkan radar gabungan per angkatan dan periode. Menu ini tetap ada, tetapi bukan use case (K2).

### UC5. Melihat Matriks CPL

| | |
|---|---|
| Aktor | Kaprodi, Dosen Pengampu, Dosen Wali |
| Tujuan | Melihat capaian per mata kuliah × CPL, untuk menemukan mata kuliah yang capaiannya rendah pada CPL tertentu |

**Alur utama**
1. Aktor membuka **Matriks CPL**.
2. Aktor memilih angkatan. Filter lain terkunci sampai angkatan dipilih.
3. Sistem menampilkan tabel mata kuliah × CPL, dengan nilai minimal (ambang) sebagai pembanding.

**Alur alternatif**
- 2a. Angkatan yang dipilih tidak punya data di sumber yang aktif. Sistem menjelaskan cakupan sumber datanya, bukan menampilkan tabel kosong.

| Komponen | Isi |
|---|---|
| Layar | `/matriks/` |
| Kode | `obe/views.py` (`matrix`, `_cpl_context`) |
| Entity | Course, CurriculumCourse, Cpl, CourseCplMap, Achievement, ImportedCourseResult, ImportedCourseCplMap |

### UC6. Melihat Jejak Capaian («include» dari UC4)

| | |
|---|---|
| Aktor | Mengikuti UC4 |
| Tujuan | Menelusuri asal satu angka capaian: CPL ← CPMK ← asesmen ← skor |

**Alur utama**
1. Dari radar mahasiswa, aktor memilih satu capaian.
2. Sistem menampilkan tabel: mahasiswa, CPMK, asesmen, skor, koefisien, dan hasil individu. Skor dan hasil yang di bawah ambang tampil **merah** (K10).

**Alur alternatif**
- 2a. Capaian berasal dari workbook historis. Sumber ini tidak memuat rincian CPMK dan asesmen, jadi jejak hanya tersedia untuk capaian hasil perhitungan resmi (UC3).

| Komponen | Isi |
|---|---|
| Layar | `/achievement/<id>/` |
| Kode | `obe/views.py` (`trace`) |
| Entity | Achievement, AchievementSource, Score, Assessment, AssessmentCpmkMap, RpsCpmk, Cpmk, CpmkCplMap, OutcomeTarget |

---

## 7. Cara sistem menghitung capaian (UC3, langkah 4)

Sumber: `calculate_class` di `obe/services.py`.

1. Setiap skor diubah ke skala 0–100: `skor / skor_maks × 100`.
2. Untuk satu mahasiswa dan satu CPL, sistem mencari semua jalur **asesmen → CPMK → CPL** di RPS yang terverifikasi.
3. Setiap jalur mendapat koefisien:
   `bobot asesmen di MK × bobot asesmen ke CPMK (dinormalkan) × kontribusi CPMK ke CPL × bobot MK ke CPL (dinormalkan)`.
4. Capaian CPL mahasiswa = jumlah (koefisien × skor 0–100). Jika ≥ ambang, statusnya `Achieved`. Jika tidak, `Not Achieved`.
5. Capaian kelas = persentase mahasiswa yang mencapai ambang, dibandingkan dengan **target %**.

**Ambang** (`threshold`) mirip KKM untuk satu mahasiswa. **Target %** (`target_percent`) adalah persentase mahasiswa yang diharapkan mencapai ambang.

**Contoh** (data demo, lihat [../alur-end-to-end-3-aktor.md](../alur-end-to-end-3-aktor.md)):
- Mahasiswa 2020IF001 di kelas 2020-IF001-A.
- CPMK-1 = 94 × 0,5 + 92 × 0,5 = 93. CPMK-2 = 90.
- CPL-01 = 93 × 0,90 + 90 × 0,10 = **92,70** → `Achieved`.
- Gabungan seluruh mata kuliah yang dibaca wali: CPL-01 = 92,08. Angka ini memakai model berbeda (lihat Q5).

---

## 8. Pemetaan milestone ICONIX (untuk agen dokumentasi)

Rosenberg menghubungkan setiap use case ke robustness, sequence, dan kelas domain, dengan review di setiap milestone:
- **Requirements Review**: use case, GUI storyboard, domain model
- **Preliminary Design Review**: robustness
- **Critical Design Review**: sequence dan class diagram
- **Delivery**: kode dan tes

| UC | GUI storyboard (layar) | Robustness: boundary | Robustness: control | Entity utama | Sequence | Kode | Tes |
|---|---|---|---|---|---|---|---|
| UC1 | Beranda → Daftar Kurikulum → Berkas Template → Unggah & Periksa → Impor → Detail Kurikulum (19 layar, [storyboard](uc1-mengelola-kurikulum/storyboard.md)) | Halaman Beranda, Halaman Daftar Kurikulum, Berkas Template Kurikulum, Form Unggah Kurikulum, Pesan Hasil Periksa/Impor, Halaman Detail Kurikulum, Form Edit Target, Form Tautkan Angkatan | Tampilkan daftar kurikulum, Sediakan template, Baca berkas, Periksa kerangka, Periksa target, Simpan kurikulum, Cari CPL tanpa pemetaan, Batalkan penyimpanan, Tampilkan ringkasan/galat, Tampilkan detail kurikulum, Tampilkan target, Ubah target, Tautkan angkatan | Program, Curriculum, Course, CurriculumCourse, Cpl, CourseCplMap, OutcomeTarget, Period, FormulaPolicy, Cohort | [SD-1 utama](uc1-mengelola-kurikulum/sequence-uc1-utama.png), [SD-1 alternatif](uc1-mengelola-kurikulum/sequence-uc1-alternatif-6a-6b.png) ✅ | `kaprodi_views.py`, `kaprodi_import.py` | `KaprodiFlowTests`, `EditTargetTests`, `KonversiWorkbookTests` |
| UC2 | Perkuliahan → Halaman Kelas → Unggah RPS | Halaman Perkuliahan, Halaman Kelas, Form Unggah RPS | Sediakan template RPS, Periksa & simpan RPS, Ajukan RPS | Rps, Cpmk, RpsCpmk, CpmkCplMap, Assessment, AssessmentCpmkMap | SD-2 | `dosen_import.py`, `services.py`, `views.py` | `DosenFlowTests`, `DosenEditorTests` |
| UC3 | Halaman Kelas (Nilai) → Unggah Nilai → Rilis → Hasil | Halaman Kelas, Form Unggah Nilai, Tabel Hasil | Simpan nilai Draft, Rilis nilai, Hitung capaian | Score, CalculationRun, Achievement, AchievementSource | SD-3 | `dosen_import.py`, `services.py` | `DosenFlowTests`, `ImporNilaiLuarTests`, `MahasiswaNilaiSayaTests` |
| UC4 | Radar Mahasiswa (daftar) → Radar satu mahasiswa | Daftar Mahasiswa, Halaman Radar Mahasiswa | Saring sesuai hak akses, Susun profil CPL, Tandai di bawah ambang | Student, StudentAdvisor, Achievement, OutcomeTarget | SD-4 | `views.py`, `services.py`, `permissions.py` | `DosenWaliTests`, `OBETests` |
| UC5 | Matriks CPL | Halaman Matriks CPL | Saring angkatan/periode, Susun matriks | Course, Cpl, CourseCplMap, Achievement | SD-5 | `views.py` (`matrix`) | `OBETests`, `ImportedDashboardTests` |
| UC6 | Jejak Capaian | Halaman Jejak Capaian | Telusuri sumber capaian, Tandai di bawah ambang | Achievement, AchievementSource, Score, Assessment, Cpmk | SD-6 | `views.py` (`trace`) | `KontrakEnamUseCaseTests` |

Hasilnya: 6 robustness dan 6 sequence. UC4–UC6 hanya membaca, jadi diagramnya pendek. Untuk ICONIX, ingat bahwa control **bukan kelas**.

---

## 9. Yang dihapus dari rancangan lama

| Rancangan lama | Sekarang | Alasan |
|---|---|---|
| Form tambah/ubah/hapus per entity (±13 use case Kaprodi) | Satu unggahan Excel (UC1) | A-1, K1 |
| Aktivasi atau persetujuan kurikulum (UC-14) | Hasil impor langsung sah | D-06, D-12 |
| Verifikasi RPS oleh GPM sebagai use case | Asumsi A-3; di aplikasi otomatis oleh "Aplikasi Verifikator" | K4, AR-33 |
| CQI sebagai fitur yang tampil | Disembunyikan sementara (kode tetap ada) | K5 |
| "Melihat Perkuliahan", "Melihat Radar CPL gabungan", "Login" sebagai use case | Fitur tambahan, tidak dijadikan use case | K2 |
| Tabel "alasan kebutuhan" di laporan | Tidak dipakai | Bimbingan bagian 1 |
| Dua Excel Kaprodi (kerangka dan target) | Satu Excel | K11 |

---

## 10. Status implementasi (per 10 Desember 2026)

**Sudah berjalan dan teruji** (101 tes lolos; setiap halaman dicek dengan akun asli):

| No | Hal | Bukti |
|---|---|---|
| 1 | Keenam use case bisa dijalankan di aplikasi | Halaman di bagian 6 |
| 2 | Beranda Kaprodi berisi tombol fitur. Radar CPL ada di `/radar/` | `templates/obe/home_kaprodi.html`, `KontrakEnamUseCaseTests` |
| 3 | Nama menu dan menu per aktor sesuai K7 dan bagian 4 | `templates/obe/base.html`, `obe/context_processors.py` |
| 3a | CQI disembunyikan di seluruh alur: menu, halaman `/cqi/`, dan unduhan bukti CQI. Superuser tetap bisa membuka. Dimunculkan lagi dengan `OBE_SHOW_CQI=1` | `config/settings.py`, `views.cqi_list`, `views.evidence_download`, `test_cqi_disembunyikan_tanpa_dihapus` |
| 4 | Kaprodi tidak bisa Hitung capaian (tombol hilang dan server menolak) | `class_action`, `class_detail.html` |
| 5 | Perkuliahan per mata kuliah, dengan filter tahun ajaran dan semester | `views.classes`, `templates/obe/classes.html` |
| 6 | Warna merah di Jejak Capaian | `views.trace`, `templates/obe/trace.html` |
| 7 | Excel Kaprodi satu berkas: kerangka dan target (K11). Sheet `Pemetaan_CPL` mengikuti database (K14) dan memakai dropdown | `kaprodi_import.py`, `TemplateExcelBaruTests` |
| 8 | Excel RPS satu sheet, dengan dropdown dan sel terkunci (K12) | `dosen_import.build_rps_template`, `_read_sections` |
| 9 | Excel Nilai satu tab mengikuti `obe_score` (K13) | `dosen_import.build_score_template`, `_long_cells` |
| 10 | Contoh berkas dibuat ulang dan diuji dari awal sampai akhir (A → C → D → E1/E2 → rilis → hitung → F) | `uat/template-contoh/`, `uat/buat_template_contoh.py` |
| 11 | Dosen Wali tidak bisa membuka halaman kelas atau RPS, termasuk lewat alamat langsung (404). Radar dan matriks mahasiswa bimbingan tetap terbaca (K15) | `permissions.class_pages_for`, `test_wali_boundaries` |

Kode sebelum perubahan 10 Desember dicadangkan di `backups/kode-sebelum-kontrak-6uc-20261210/`. Perubahan ini belum di-commit.

**Ditambahkan 10 Des malam (keputusan pengguna atas arahan yang perlu keputusan):**

| No | Hal | Bukti |
|---|---|---|
| 12 | AR-21: kontribusi pemetaan CPL dibatasi 0–1. Konverter workbook menormalkan bobot mentah (dibagi bobot terbesar) | `kaprodi_import._parse_frame`, `workbook_convert`, `KeputusanArTests` |
| 13 | AR-27: kolom opsional `angkatan` di sheet Kurikulum langsung menautkan angkatan saat impor | `kaprodi_import._cohort_years`, `KeputusanArTests` |
| 14 | AR-33: Ajukan RPS → langsung Verified oleh "Aplikasi Verifikator" | `services.submit_and_verify_rps`, `config/settings.py` (`OBE_AUTO_VERIFY_RPS`) |
| 15 | AR-52/AR-55: filter "Capaian sampai semester N" (kumulatif) di Radar Mahasiswa | `services.student_semesters`, `views.student_cpl_detail` |
| 16 | AR-58: "data dasar" diganti "Data Akademik" | `curriculum_detail.html`, `akademik_import.py`, berkas `C-data-akademik-kelas.xlsx` |

Tes: 101 lolos. Cadangan kode sebelum langkah ini: `backups/kode-sebelum-keputusan-ar-20261210/`.

**Data demo (disetujui pengguna, 10 Des):** kelas K66–K70 di `db.sqlite3` dijalankan lewat alur resmi aplikasi: RPS versi 2 (otomatis Verified), 30 nilai per kelas (Released), lalu hitung. Hasilnya, 10 mahasiswa bimbingan wali angkatan 2026 punya capaian, 4 di antaranya di bawah ambang (2026IF003, IF004, IF007, IF010). Skrip: `/private/tmp/claude-501/s/851663462386/scratchpad/wali/isi_wali.py`.

**Keputusan pengguna 11 Des (atas temuan room 1):**
- Penautan angkatan dari Excel termasuk **alur utama** UC1 (langkah 5). Galat angkatan masuk 4a/4d.
- Impor Target CPL terpisah di detail kurikulum **dipertahankan**, untuk menambah target periode baru. Kalimat petunjuk template sudah diperbaiki.
- Tombol **Edit kerangka disembunyikan** (A-1, AR-27). Rute `curriculum_edit` tetap ada.
- Pola UC1 dipakai untuk UC2–UC6, dengan robustness dipecah menjadi gambar alur utama dan alternatif.

**Belum dikerjakan:**

| No | Pekerjaan | Keputusan |
|---|---|---|
| 6 | Validasi tipe data per kolom yang lebih lengkap (opsional) | 2a, 14:38 |
| — | Artefak ICONIX (storyboard, robustness, sequence, class diagram) | Room 1–4 |

---

## 11. Pertanyaan terbuka untuk Pak Edy

| Kode | Pertanyaan | Usulan |
|---|---|---|
| Q1 | Apakah Bapak setuju dengan 6 use case dan asumsi A-1 sampai A-6? | Setuju (ini inti kontrak) |
| Q2 | Data akademik (mahasiswa, kelas, pengampu, peserta, perwalian) masuk use case mana? | Jadikan asumsi A-4 (dari SIAP), diimpor Kaprodi sebagai bagian UC1 |
| Q3 | Ambang lulus CPL 60 atau 70? | 70. Database demo saat ini memuat keduanya |
| Q4 | ~~Apakah bobot pemetaan CPL perlu batas atas?~~ | **Sudah diputuskan pengguna: 0–1** (AR-21). Cukup diinformasikan ke Pak Edy |
| Q5 | Angka acuan di laporan: 92,70 (perhitungan resmi per kelas) atau 92,25 (model poin bulat)? | 92,70 |
| Q6 | Apakah GUI storyboard perlu untuk keenam use case? | Ya, satu lembar per use case dari tangkapan layar |

---

## 12. Agenda diskusi dengan Pak Edy (±15 menit)

1. **Sepakati isi tulisan (5 menit).** Tunjukkan gambar use case (bagian 5) dan asumsi (bagian 3). Minta jawaban Q1.
2. **Tunjukkan program, bukan kode (7 menit).** Urutannya UC1 → UC2/UC3 → UC4/UC6 → UC5. Halaman yang dipakai:

   | Langkah | Akun | Halaman |
   |---|---|---|
   | UC1 | `kaprodi` | `/` → `/kurikulum/` → unggah `A-kerangka-kurikulum.xlsx` → **Periksa saja** → `/kurikulum/CUR1/` |
   | UC2 dan UC3 | `dosen` | `/classes/` (ganti filter ke Genap) → `/classes/K66/` |
   | UC4 dan UC6 | `kaprodi` | `/achievement/019742d5-3901-49b1-9130-01581cdae406/` (ada 4 angka merah) |
   | UC4 dan UC6 | `wali` | `/students/?perhatian=1` (4 mahasiswa perlu perhatian) → `/students/2026IF007/cpl/` (semua CPL merah) → klik jejak capaian |
   | UC4 dan UC6 | `mahasiswa` | `/students/2020IF001/cpl/` |
   | UC5 | salah satu staf | `/matriks/` |

3. **Pertanyaan Q2–Q6 (3 menit).**
4. **Penutup.** Minta ACC untuk daftar sidang minggu ini (target sidang 28–29 Desember), lalu sepakati jadwal bimbingan berikutnya. Minimal 8 bimbingan.

Jalankan server: `cd obe-django && source .venv/bin/activate && python manage.py runserver`, lalu buka http://127.0.0.1:8000.

---

## 13. Instruksi untuk agen dokumentasi

**Tugas:** menyusun artefak ICONIX dan Bab 3–4 berdasarkan dokumen ini.

**Urutan kerja:**
1. Domain model, dari `obe/models.py`. Pakai hanya entity yang muncul di bagian 6.
2. GUI storyboard: satu per use case, dari layar di bagian 6.
3. Teks use case: salin dan rapikan bagian 6.
4. Robustness ×6.
5. Sequence ×6.
6. Class diagram.
7. Tabel pemetaan milestone (bagian 8).

**Aturan:**
- Acuan metode: Rosenberg & Stephens, *Use Case Driven Object Modeling with UML*. Control bukan kelas. Konvensi KV-1..KV-9 dan label sumber [B]/[P]/[D]/[I] mengikuti skill dan dokumen ICONIX sebelumnya di `docs/iconix/`.
- Nama tabel, kolom, dan status **harus sama dengan database dan kode** (K14). Jika ragu, baca kodenya, jangan menebak.
- Jangan memakai istilah yang dibuat-buat. Pakai nama menu di bagian 4 (K7).
- Jangan ubah `db.sqlite3`. Jika perlu membaca database, pakai `sqlite3 -readonly`. Jangan jalankan perintah `seed_* --reset`, `rebuild_cpl_import`, `replace_domain_seed`, atau perintah apa pun dengan `--apply`.
- Jangan menyalin atau membagikan `~/Downloads/Asesmen_CPL_Anonim.xlsx`, karena itu satu-satunya data nyata.
- Jangan menulis password atau email pengguna di dokumen.
- Jika menemukan perbedaan antara dokumen ini dan kode, **catat sebagai temuan**, jangan diam-diam memilih salah satu.

**Dokumen terkait:**
- [../KEPUTUSAN-MVP.md](../KEPUTUSAN-MVP.md): keputusan D-01..D-16
- [../alur-end-to-end-3-aktor.md](../alur-end-to-end-3-aktor.md): alur 19 aksi dan contoh angka
- [../trace-kebutuhan-vs-kode.md](../trace-kebutuhan-vs-kode.md): gap G-01..G-12
- [../bpmn-alur-end-to-end/README.md](../bpmn-alur-end-to-end/README.md): representasi BPMN
- [../brief-activity-proses-bisnis/acuan-activity-e2e.pdf](../brief-activity-proses-bisnis/acuan-activity-e2e.pdf): activity diagram end-to-end
- `uat/UAT-kaprodi.md`, `uat/UAT-dosen-pengampu.md`, `uat/template-contoh/`: naskah uji dan contoh berkas
