# Reanalisis OBELIKS — kode, kebutuhan semua aktor, dan artefak

Tanggal: **10 Desember 2026, Asia/Jakarta**. Baseline Git: **2a74461**, ditambah perubahan lokal, termasuk dua dokumen alur/BPMN yang muncul saat audit berlangsung dan ikut diperiksa. Ini laporan observasi dan rekomendasi; bukan persetujuan kebutuhan baru atau perubahan aturan akademik.

## 1. Kesimpulan yang perlu dibaca lebih dahulu

Aplikasi telah berkembang dari portal yang banyak bergantung pada Django Admin menjadi aplikasi dengan **alur tulis Kaprodi dan Dosen Pengampu**. Impor kerangka kurikulum, impor target CPL, impor RPS, pengajuan, verifikasi GPM, impor nilai, dan rilis nilai sudah mempunyai jalur pengguna. Mengulang kesimpulan November bahwa semua peran hanya membaca sekarang keliru.

Namun, **alur antaraktor belum utuh untuk data baru**. Ada tiga sambungan penting: penyiapan data akademik masih memerlukan superuser, GPM belum dapat mengembalikan RPS, dan detail mahasiswa bergantung pada target CPMK yang tidak dibuat oleh alur impor baru. Masalah terakhir berhasil direproduksi dalam audit ini: perhitungan selesai dan tiga hasil CPL tersimpan, tetapi detail mahasiswa menghasilkan nol kelompok CPL setelah rumusan CPMK direvisi.

Dokumentasinya juga belum merupakan satu baseline yang konsisten. Kebutuhan, keputusan MVP, use case lama, brief diagram, activity, dan handoff bertanggal sama dapat menggambarkan tahap berbeda. **Tanggal terbaru saja tidak cukup untuk menentukan dokumen mana yang berlaku.**

Paket bukti:

- [Inventaris 103 artefak](ARTIFACT-INVENTORY.md), dengan [hash dan heading](artifact-inventory.json).
- [Snapshot schema, jumlah data, pemeriksaan integritas, dan manifest sumber](snapshot.json).
- [Hasil pemeriksaan lintas peran](access-probe.json).
- [Reproduksi hasil CPL yang tidak tampil di profil](probe_rps_profile.py) dan [hasil eksekusi](profile-probe.json).
- [Ringkasan verifikasi](verification.json).

## 2. Batas audit dan cara membaca bukti

Audit menelusuri aplikasi berjalan di `obe-django`: URL, view, permission, importer, service perhitungan, model, Admin, template, tes, UAT, SRS, kebutuhan per aktor, ICONIX, serta handoff. Dokumen `architecture/` dan `obeliks-v2/` diperiksa sebagai konteks desain yang berbeda. Proyek chat, tenis, dan seluruh implementasi GIBS/React Studio tidak diaudit ulang sebagai aplikasi tersendiri.

Inventaris gambar/PDF mencatat sumber dan hash; **tidak berarti setiap gambar telah diperiksa visual atau dirender ulang**. Audit diagram berfokus pada kontrak alur, status, aktor, serta sumber teksnya. Tidak ada inspeksi deployment/DB remote, load test, uji offline, atau penerimaan pengguna lewat browser dalam audit ini.

Ada tiga tingkat bukti:

| Label | Arti |
|---|---|
| Terverifikasi | Dijalankan dalam audit ini: tes, probe, hash, atau query read-only |
| Terlihat di kode | Jalur statis ditemukan; bukan klaim seluruh kombinasi runtime telah diuji |
| Dilaporkan sebelumnya | Tercatat dalam laporan executor/UAT; tidak dijalankan ulang di browser dalam audit ini |

Kode produk, aturan domain, dokumen kebutuhan milik room lain, dan DB acuan tidak diubah. Artefak audit baru ditempatkan terpisah di folder ini. Tidak dilakukan commit, push, reset, migrasi DB acuan, atau penyalinan workbook nyata.

## 3. Baseline kode dan database terbaru

### 3.1 Perubahan sejak handoff 15 November

| Bagian | Kondisi sekarang |
|---|---|
| Repository | Root `research-system` sudah memiliki Git; `obe-django` berada di repo tersebut. Jangan mengikuti instruksi lama untuk membuat repo bersarang lagi. |
| Kaprodi | Modul baru `kaprodi_import.py`, `kaprodi_views.py`, enam rute kurikulum, dua template halaman, dan 12 tes termasuk H01 |
| Dosen | Modul `dosen_import.py`, aksi kelas, template Excel, pengajuan RPS, rilis kelas, dan enam tes alur dosen |
| Service | `check_rps_complete`, `submit_rps`, `release_class_scores`, serta pembatasan sumber impor ditambahkan/diperbarui |
| Tes | **33 → 39 → 51**; audit ini menjalankan 51 tes dan semuanya lolos |
| Schema | Model dan migrasi tetap sama dibanding manifest November; `makemigrations --check --dry-run` menghasilkan `No changes detected` |
| H01 | Pembatasan impor ditambahkan dalam commit `99a9b63`; reproduksi lama kini menghasilkan nol baris di luar cakupan |
| v2 | Masih discovery; ADR HTMX berstatus **Proposed**, belum bukti aplikasi HTMX/React baru sudah dibangun |

Perubahan sumber terhadap manifest November mencakup importer/view Kaprodi dan Dosen, service/view bersama, URL/context processor, tes, CSS, template kelas/kurikulum/base, serta UAT. `models.py`, `permissions.py`, dan `admin.py` tetap sama dalam perbandingan hash tersebut.

### 3.2 DB acuan lokal

DB yang dibaca: `obe-django/db.sqlite3`, ukuran **14.626.816 byte**, mtime **20 November 2026, 10:04:41 WIB**. SHA-256:

```text
b5ae1208b4445ed56fdf39bea7c02e0211f3deb9ef4b2ed90013ebeb9bdf5340
```

| Objek | Jumlah |
|---|---:|
| Tabel seluruh DB / tabel aplikasi obe | 71 / 61 |
| Kurikulum / angkatan | 3 / 8 |
| Mahasiswa / kelas | 260 / 200 |
| RPS / nilai asesmen | 74 / 1.869 |
| CalculationRun / Achievement | 64 / 3.374 |
| CQI | 239 |
| ImportedCourseResult | 4.985 |
| ImportedCplMeasurement / ImportedCplSource | 3.453 / 5.748 |

Jumlah baris seluruh tabel OBE sama dengan snapshot November. Perbedaan jumlah yang ditemukan hanya `django_session`, 205 → 206. Ini **bukan bukti seluruh isi baris domain identik**: perbandingan tersebut memakai jumlah, bukan perbandingan setiap nilai kolom. Hash DB memang berbeda dari snapshot November.

`integrity_check = ok`, pelanggaran FK = 0. Tidak ditemukan mismatch kelas score/enrollment, pemetaan lintas kurikulum pada pemeriksaan yang tersedia, source nilai non-Released, hasil tanpa source/member, ataupun target ganda pada data acuan.

Pemeriksaan jumlah bobot CPMK menghasilkan 144 kelompok outgoing yang bukan 1 dan satu kelompok incoming yang bukan 1. **Jangan otomatis membetulkannya menjadi 1**: jumlah bobot mentah bukan selalu invariant domain. Query ini hanya penanda untuk diperiksa bersama aturan normalisasi, bukan vonis kerusakan data.

## 4. Peta aplikasi yang benar-benar berjalan

```mermaid
flowchart TD
    K[Kaprodi: impor kerangka dan target CPL] --> M[Curriculum, Course, CPL, mapping, target]
    M --> A[Operator Admin: angkatan, kelas, pengampu, peserta, perwalian]
    A --> D[Dosen: impor RPS Draft]
    D --> S[Ajukan RPS Submitted]
    S --> G[GPM: verifikasi menjadi Verified]
    G --> N[Dosen: impor nilai Draft lalu rilis]
    N --> H[Hitung capaian: tombol terpisah]
    H --> O[Snapshot Achievement dan source]
    O --> R[Dashboard, matriks, trace]
    O --> P[Detail mahasiswa: bergantung pada hasil CPMK]
    H --> Q[CQI otomatis jika target kelas gagal]
    Q --> QA[Kelola tindakan dan penutupan melalui Admin]
    X[Workbook historis] --> I[ImportedDataset dan tabel impor]
    I --> R
    I --> P
```

Panah di atas menunjukkan ketergantungan; tidak semua langkah otomatis. Rilis nilai **belum memanggil perhitungan**. Diagram ini juga tidak menyatakan sambungan detail mahasiswa sudah benar untuk CPMK baru; lihat F-01.

| Lapisan | Lokasi utama | Tanggung jawab |
|---|---|---|
| Routing | [config/urls.py](../../../config/urls.py) | Halaman Django, unduh template, POST aksi; bukan REST API umum |
| Scope baca | [permissions.py](../../../obe/permissions.py) | Program, penugasan kelas, perwalian berlaku, dan diri sendiri |
| Kaprodi | [kaprodi_views.py](../../../obe/kaprodi_views.py), [kaprodi_import.py](../../../obe/kaprodi_import.py) | Dua workbook, Periksa/Impor, halaman kurikulum |
| Dosen | [dosen_import.py](../../../obe/dosen_import.py), [views.py](../../../obe/views.py) `class_action` | RPS/nilai Excel, aksi transisi kelas |
| Transaksi akademik | [services.py](../../../obe/services.py) | Submit, verify, release, calculate, close CQI, audit |
| Baca capaian | `services.py` dan `views.py` | Profil, radar, matriks, filter dan agregasi |
| Master/operator | [admin.py](../../../obe/admin.py) | Admin khusus superuser; pembatasan hasil resmi dan record terkunci |
| Histori impor | [importers.py](../../../obe/importers.py), management commands | Jalur historis terpisah dari asesmen resmi |
| Tampilan | [templates/obe](../../../templates/obe), [static/obe](../../../static/obe) | Django Templates dan JavaScript grafik |

Stack lokal tetap Django + SQLite + Django Templates + openpyxl. PostgreSQL tersedia sebagai konfigurasi opsional. Audit tidak menemukan alasan untuk memperlakukan folder React Studio atau desain GIBS sebagai frontend/backend aktif dari aplikasi Django ini.

## 5. Status kebutuhan dan kewenangan semua aktor

### 5.1 Kaprodi — K-01 sampai K-06

| Kebutuhan | Implementasi aktual | Batas |
|---|---|---|
| K-01 Kurikulum | Sheet Kurikulum → `Curriculum` | Kode+versi yang sudah ada ditolak; belum menautkan angkatan |
| K-02 Mata kuliah | Sheet MataKuliah → `Course` | Reuse kode dalam program jika nama dan SKS sesuai |
| K-03 Penempatan MK | Sheet MataKuliah → `CurriculumCourse` | Semester 1–8; bukan pembukaan kelas |
| K-04 CPL | Sheet CPL → `Cpl` | Dibuat versi 1 berstatus Active dalam versi kurikulum baru |
| K-05 Bobot | Sheet Bobot → `CourseCplMap` | Bobot positif, pasangan unik, alasan wajib; CPL tanpa pengukur hanya warning |
| K-06 Ambang/target | Workbook Target → `OutcomeTarget` | Per CPL+periode; rentang 0–100; target lama ditolak, bukan ditimpa |

Sesuai D-11–D-15: impor kerangka menghasilkan `Curriculum=Approved`, `Cpl=Active`, `CourseCplMap=Approved`. **Tidak ada tahap Sahkan kurikulum terpisah dalam MVP ini.** Periksa menjalankan transaksi lalu rollback, termasuk auditnya; bukan menyimpan draft atau tiket pratinjau yang kemudian diterapkan. Impor memvalidasi berkas yang dikirim saat itu lagi.

Template kerangka mempunyai empat sheet data, ditambah Petunjuk. ProfilLulusan dan PetaProfil dalam draf UC-13 lama **tidak ikut importer ini**. Ini perbedaan lingkup yang harus dinyatakan di dokumentasi, bukan diam-diam diimplementasikan.

Formula target dipilih otomatis oleh `formula_for`: kebijakan program dengan `effective_from <= awal periode`, lalu yang paling baru. Pengguna tidak memilih formula di Excel. Audit target mengacu pada kurikulum; ID formula ada di snapshot audit karena satu AuditLog hanya boleh mempunyai satu acuan.

### 5.2 Dosen Pengampu — K-07 sampai K-13

| Kebutuhan | Implementasi aktual | Batas |
|---|---|---|
| K-07 RPS | Impor membuat versi RPS baru Draft | Template mengambil RPS terbaru kelas yang sama |
| K-08 CPMK | Reuse CPMK bila rumusan/Bloom sama; selain itu versi baru | Versi baru belum mempunyai target CPMK otomatis; F-01 |
| K-09 CPMK–CPL | Hanya bobot MK–CPL Approved milik kelas | Bukan pemetaan ke CPL bebas |
| K-10 Asesmen | Impor asesmen dan mapping; jumlah bobot diperiksa | Rubrik otomatis satu kriteria; bukan editor rubrik umum |
| K-11 Ajukan | `submit_rps`: Draft → Submitted | Hanya versi terbaru; tidak ada jalur pengembalian GPM |
| K-12 Nilai | Impor skor untuk RPS Verified terbaru | Sel kosong dilewati; skor Released dilewati dan tetap terkunci |
| K-13 Rilis | `release_class_scores` → `release_score` | Atomik; tidak sekaligus menghitung capaian |

Import RPS, submit, dan verify memakai pemeriksaan kelengkapan. RPS harus mempunyai 16 pertemuan, rantai CPMK–CPL–asesmen, bobot asesmen dan mapping asesmen valid, serta rubrik Published lengkap. Pemeriksaan struktur tidak sama dengan penilaian kualitas akademik rumusan oleh GPM.

RPS terbaru yang ditampilkan dan RPS Verified yang dipakai menilai dapat berbeda. Template kelas sudah menampilkan informasi versi resmi ketika keduanya berbeda. Jangan menyederhanakan semua diagram menjadi satu record RPS tanpa versi.

### 5.3 GPM

GPM dapat membaca kurikulum programnya, membaca kelas dan capaian, memverifikasi RPS Submitted, serta memicu hitung capaian. `verify_rps` menolak pembuat yang memverifikasi RPS sendiri. GPM tidak memperoleh kewenangan impor kerangka/target hanya karena dapat membuka menu kurikulum.

Kebutuhan GPM belum mempunyai analisis tersendiri yang setara dengan tiga dokumen aktor lainnya. Verifikasi sudah berjalan, tetapi UC/robustness/sequence GPM belum tersusun sebagai paket resmi. Pengembalian RPS, antrean review, pencatatan tindak lanjut, dan penutupan CQI lewat portal belum tersedia lengkap.

`close_cqi` memang ada dan mempunyai syarat evidence, aksi Completed, verifier berbeda, serta hasil efektif pada periode berikutnya. Saat ini jalurnya aksi Admin superuser. **Service yang tersedia tidak sama dengan fitur yang dapat dijalankan akun GPM biasa.**

### 5.4 Dosen Wali — K-14 dan K-15 sementara

Dokumen baru `analisis-kebutuhan-dosen-wali.md` sudah ada: daftar bimbingan dan detail capaian; tidak ada input nilai atau pencatatan saran akademik. Saran berada di luar sistem. Nomor K-14/K-15 masih dinyatakan sementara oleh dokumennya.

`students_for` membatasi perwalian memakai tanggal mulai/akhir. Daftar mahasiswa memiliki pencarian dan pagination 20. Detail menggunakan queryset terotorisasi sehingga mahasiswa di luar cakupan tidak ditemukan. Portal CQI tertutup bagi akun wali yang tidak memiliki peran tambahan.

DB acuan mempunyai 10 bimbingan aktif untuk identitas wali demo; matriks workbook menampilkan nol karena tidak ada bimbingan aktif yang cocok dengan sumber tersebut. Data kosong di sini tidak otomatis berarti permission rusak. Tetapi keberhasilan scope belum menjamin isi profil benar: F-01 dan F-04 memengaruhi wali juga.

### 5.5 Mahasiswa

Mahasiswa membaca dirinya dan RPS kelas yang dapat diaksesnya; tidak mendapat tabel nilai teman atau tombol akademik. Detail memakai profil impor terlebih dahulu bila tersedia, baru profil resmi. Belum ada pemilih sumber pada detail, berbeda dari konteks dashboard.

Belum ditemukan analisis kebutuhan dan paket UC/robustness/sequence khusus mahasiswa. Activity sudah mencakup pembacaan capaian, tetapi itu belum menggantikan kontrak rinci: sumber angka, periode, coverage, hasil belum tersedia, dan penolakan akses.

### 5.6 Sistem, Admin Akademik, dan Pimpinan/Reviewer

- **Sistem:** menghitung, menyimpan snapshot/source, membuat CQI saat target kelas gagal. Pemicu saat ini tombol dari Kaprodi/GPM/Dosen, bukan proses otomatis setelah rilis.
- **Admin Akademik:** disebut dalam SRS sebagai pemilik data dasar. Dalam implementasi sekarang, fungsi operasional ini ditangani Django Admin superuser, bukan portal role akademik khusus.
- **Pimpinan/Reviewer:** aktor bisnis dalam SRS, belum mempunyai workflow/permission khusus yang dapat diperlakukan sebagai fitur selesai.

Permission menggabungkan hak bila satu identitas punya beberapa peran. Matriks hak di atas menggambarkan peran tunggal; jangan menyimpulkan pengguna berperan ganda harus dibatasi hanya sebagai mahasiswa/wali.

## 6. Temuan yang perlu ditangani

### F-01 — Tinggi, direproduksi: hasil CPL ada tetapi profil kosong setelah revisi CPMK

**Pemicu:** dosen mengubah rumusan CPMK dalam workbook, mengimpor versi RPS baru, mengajukan, memperoleh verifikasi, mengisi dan merilis nilai, lalu menghitung.

**Hasil uji pada DB memori:**

| Skenario | Hasil CPL mahasiswa | Hasil CPMK mahasiswa | Kelompok pada profil |
|---|---:|---:|---:|
| CPMK memakai identitas seed lama | 3 | 2 | 3 |
| Rumusan direvisi, CPMK mendapat versi baru | 3 | 0 | 0 |

Kedua run berstatus Completed. Penyebabnya:

1. `dosen_import.py:377` dan sekitarnya membuat identitas CPMK versi baru bila rumusan/Bloom berubah.
2. Impor target Kaprodi hanya membuat target CPL. Import RPS tidak membuat target CPMK baru.
3. `calculate_class` menghitung sasaran yang memiliki `OutcomeTarget`; target CPMK lama tidak cocok dengan CPMK versi baru, tetapi target CPL tetap cocok.
4. `services.py:369`, `build_student_cpl_profile`, memulai pembentukan profil hanya dari Achievement bertarget CPMK. Tanpa itu, hasil CPL yang sebenarnya ada tidak membentuk kelompok profil.

Ini bukan sekadar masalah data demo. Jalur kurikulum/CPMK yang sepenuhnya baru mempunyai ketergantungan tersembunyi yang sama. Reproduksi membuktikan kasus revisi CPMK; kasus kurikulum baru merupakan konsekuensi statis jalur tersebut, bukan klaim UAT terpisah.

**Arah perbaikan untuk dibahas:** definisikan kontrak profil resmi dari hasil CPL dan source yang tersedia, atau pastikan kebutuhan hasil CPMK dipenuhi tanpa menciptakan ambang akademik baru secara arbitrer. Jangan menambah target CPMK diam-diam hanya untuk membuat UI berisi. Tes penerimaan harus mencakup CPMK baru dan revisi rumusan, bukan hanya reuse seed.

### F-02 — Tinggi, gap proses: kurikulum baru belum tersambung ke pelaksanaan akademik

Impor Kaprodi tidak membuat angkatan, kelas, pengampu, peserta, akun, atau perwalian. Jalur Dosen memerlukan semuanya. Saat ini operator superuser dapat menyiapkannya melalui Admin; **alur mandiri Kaprodi → Dosen → Wali tanpa operator belum tersedia**.

Ini mengonfirmasi G-01/G-05 dalam dokumen trace. Usulan K-16 dan impor akademik di dokumen itu **belum merupakan keputusan yang disetujui**. SRS masih menyebut Admin Akademik. Menyerahkan seluruh kewenangan tersebut ke Kaprodi adalah keputusan domain, bukan refactor teknis.

### F-03 — Tinggi untuk siklus revisi: Submitted belum mempunyai jalan kembali

Importer menolak unggah RPS ketika versi terbaru Submitted. `class_action` menyediakan verifikasi, tetapi tidak menyediakan pengembalian beserta catatan. Bila GPM meminta revisi tanpa memverifikasi, dosen tertahan sampai operator membantu.

Activity A28/A29 menggambarkan pengembalian, tetapi fitur itu belum ada. Persetujuan bentuk status dan catatan revisi harus jelas sebelum menganggap diagramnya sebagai keadaan implementasi.

### F-04 — Tinggi, direproduksi: dua cara baca menghasilkan angka berbeda untuk konteks yang sama

Dengan nilai dummy yang sama pada satu kelas/run:

| CPL | Snapshot CPL mahasiswa dalam kelas | Detail mahasiswa |
|---|---:|---:|
| CPL-01 | 92,70 | 92,25 |
| CPL-02 | 91,65 | 91,50 |
| CPL-03 | 90,30 | 90,75 |

Ini bukan sekadar membandingkan nilai kelas dengan agregat banyak MK: probe hanya menghasilkan run baru pada kelas yang sama bagi mahasiswa fixture tersebut. Profil memakai jalur CPMK dan pembagian paket poin bulat; snapshot memakai jalur perhitungan kelas. Lihat `cpl_point_budget`, `build_student_cpl_profile`, dan `calculate_class`.

SRS memerlukan kesesuaian hitungan manual dan sistem. Pilih formula pembacaan resmi bersama pemilik domain, kemudian buat golden case lintas halaman. **Laporan ini tidak menetapkan bahwa angka 92,70 otomatis benar untuk semua kebutuhan.**

### F-05 — Sedang: sumber dan histori laporan belum memiliki satu kontrak pembacaan

`student_cpl_detail` memilih `build_imported_student_profile(...) or build_student_cpl_profile(...)`. Pengguna yang mempunyai dua sumber tidak memilih sumber secara eksplisit pada halaman ini. Profil resmi juga membentuk sebagian hasil dari mapping dan skor saat pembacaan; agregator mengambil bobot Approved terbaru.

Hasil `Achievement` per run tersimpan, tetapi tidak berarti semua tampilan agregat adalah snapshot final lintas-MK yang dibekukan. `input_sha256` run berisi id/status/raw_score/attempt nilai, bukan seluruh RPS, target, dan mapping. Ini batas rekonstruksi/audit yang masih perlu dinyatakan sesuai SRS 10–11.

### F-06 — Sedang: CQI dan pemicu perhitungan belum sesuai alur activity penuh

Rilis dan hitung terpisah. CQI otomatis dimiliki penekan tombol hitung. Bila penekan itu GPM, ia tidak boleh menutup CQI miliknya sendiri. Perhitungan ulang yang gagal juga dapat membuat temuan baru per run; belum ada alur penggabungan temuan yang ditunjukkan portal.

Keputusan apakah hitung otomatis, siapa PIC, dan seberapa jauh CQI masuk MVP masih harus dibedakan dari implementasi saat ini. Jangan mengubah owner hanya karena semua seed lama kebetulan dimiliki dosen.

### F-07 — Sedang, dari kode: validasi target perhitungan lebih luas daripada kelas terkait

`calculate_class` mengambil semua target pada periode dan program, lalu memeriksa kesamaan formula **sebelum** melewati target yang tidak mempunyai jalur ke RPS kelas. Target dari kurikulum/CPMK lain dengan formula berbeda berpotensi menolak kelas yang sebenarnya mempunyai jalur sah. Belum direproduksi dinamis dalam audit ini; perlu tes isolasi antar-kurikulum/formula sebelum multi-versi dipakai luas.

### F-08 — Dokumentasi: baseline lintas artefak tidak selaras

Rincian ada di bagian 8. Dampak praktisnya besar: tim dapat membangun persetujuan kurikulum yang sudah ditunda, menggambar ulang form yang sudah diganti impor, atau memperlakukan usulan K-16 sebagai kewenangan resmi.

### F-09 — Diagram baru: penggabungan cabang BPMN dapat menahan proses

Pada brief `bpmn-alur-end-to-end/README.md`, G06 memilih salah satu cabang: langsung ke PG1 atau melalui T14 ke PG1. Namun PG1 didefinisikan sebagai parallel gateway penggabung. Penggabung paralel menunggu setiap aliran masuk, sedangkan G06 hanya mengaktifkan satu pilihan. Jika diterapkan demikian, proses dapat berhenti menunggu cabang yang tidak akan datang. Gunakan exclusive merge untuk pilihan alternatif ini; koreksi bukan hanya dilakukan bila alat menggambar menolak. Semantik tersebut dijelaskan pada dokumentasi [parallel gateway](https://docs.camunda.io/docs/components/modeler/bpmn/parallel-gateways/) dan [exclusive gateway](https://docs.camunda.io/docs/components/modeler/bpmn/exclusive-gateways/) Camunda.

Catatan tambahan pada dua dokumen baru:

- Label proses “to-be, sesuai aplikasi saat ini” masih mencampur rancangan dengan keadaan kini. Pengembalian RPS belum ada; perlu status skenario yang jelas.
- T03 menuliskan kurikulum, MK, CPL, dan bobot sebagai Approved. Status aktual berbeda: Curriculum Approved, Cpl Active, CourseCplMap Approved; Course tidak mempunyai status Approved.
- T10 menggabungkan memeriksa dan memverifikasi, lalu G04 baru menanyakan kelayakan. Pisahkan arti review dan perubahan menjadi Verified agar cabang tidak layak tidak terbaca seolah sudah diverifikasi.
- Panah T12 → T13 belum memperlihatkan aksi menekan Hitung; anotasinya mengakui pemicu manual. Bila tujuan diagram merepresentasikan runtime, tunjukkan pemicu tersebut secara eksplisit.
- `alur-end-to-end-3-aktor.md` mengecualikan pertemuan/rubrik karena tidak menjadi input langsung rumus. Dalam runtime keduanya tetap syarat RPS Verified dan rilis. Beri catatan prasyarat operasional agar simulasi tabel ringkas tidak disalahartikan sebagai dataset lengkap yang siap dijalankan.
- Tahap F pada dokumen baru ditulis “Jalan”, tetapi belum memuat F-01: hasil CPL tidak selalu cukup untuk menghasilkan profil pada implementasi kini.

Saat diperiksa, folder BPMN baru memuat brief README; berkas `.bpmn`/`.drawio`/PNG yang disebut sebagai hasil belum ada. Temuan ini adalah analisis sumber diagram, bukan hasil menjalankan BPMN engine.

## 7. H01 dan hak akses: koreksi kesimpulan lama

Reproduksi November dijalankan kembali secara read-only. Identitas mahasiswa sintetis dengan data workbook mempunyai satu mahasiswa berwenang, menerima satu baris matriks, dan **nol baris di luar cakupan**.

Probe tambahan pada identitas demo saat ini:

| Peran | Mahasiswa yang boleh dibaca, seluruh sumber | Baris matriks impor | Di luar cakupan |
|---|---:|---:|---:|
| Kaprodi | 260 | 185 | 0 |
| GPM | 260 | 185 | 0 |
| Dosen | 70 | 10 | 0 |
| Wali | 10 | 0 | 0 |
| Mahasiswa seed | 1 | 0 | 0 |

Mahasiswa seed tidak sama dengan mahasiswa workbook dalam probe pertama. Nol baris pada identitas seed bukan bukti matriks gagal.

Kesimpulan: **kasus H01 yang dahulu ditemukan sudah tertutup pada jalur dan konteks yang diuji**. Ini bukan sertifikasi semua kombinasi peran/program/filter. Probe memakai RequestFactory dan context hasil render, bukan browser atau sesi production. Handoff yang masih mengatakan mahasiswa saat ini dapat melihat 185 baris harus diberi penanda keadaan sebelum commit perbaikan.

## 8. Audit artefak dan konflik yang harus dipisahkan

### 8.1 Urutan sumber untuk kerja berikutnya

1. SRS bisnis untuk tujuan dan batas akademik umum.
2. Analisis kebutuhan aktor terbaru untuk K-xx dan ketergantungan.
3. Keputusan eksplisit yang disetujui untuk perubahan lingkup MVP.
4. Kode dan hasil tes untuk membuktikan yang sudah berjalan.
5. Use case, robustness, sequence, class, dan activity sebagai rancangan yang harus ditelusuri ke butir di atas.
6. Handoff dan laporan executor sebagai catatan waktu; tidak otomatis mengalahkan keputusan atau bukti yang lebih baru.

Bila sumber berbeda, tulis konflik dan keputusan yang diperlukan. Jangan menganggap implementasi selalu merupakan aturan bisnis final, atau bahwa rancangan lama masih otomatis mengikat.

### 8.2 Register artefak utama

| Artefak | Status dalam audit | Tindak lanjut dokumentasi |
|---|---|---|
| [SRS_OBE_CPL.md](../../../SRS_OBE_CPL.md) | Dasar bisnis lintas aktor; lebih luas daripada MVP impor | Catat keputusan pengecualian seperti PL, pengesahan, CQI; jangan menghapus kebutuhan historis diam-diam |
| [Analisis Kaprodi](../../iconix/analisis-kebutuhan-kaprodi.md) | K-01–K-06 tersedia | Hubungkan ke dua importer dan batas data akademik |
| [Analisis Dosen](../../iconix/analisis-kebutuhan-dosen-pengampu.md) | K-07–K-13 tersedia | Tambahkan ketergantungan tersembunyi target CPMK sebagai temuan, bukan kebutuhan yang otomatis disahkan |
| [Analisis Wali](../../iconix/analisis-kebutuhan-dosen-wali.md) | Baru; K-14/K-15 sementara | Catatan H01 sudah tertinggal; keberhasilan K-15 perlu dibatasi oleh F-01/F-04 |
| [KEPUTUSAN-MVP](../../iconix/KEPUTUSAN-MVP.md) | D-11–D-16 mengarahkan Kaprodi | Antrean T-0–T-4 masih tertulis siap, sementara executor sudah menyelesaikan implementasi/tes; status T-0 juga berubah memakai repo induk |
| [LAPORAN-EXECUTOR](../../iconix/LAPORAN-EXECUTOR.md) | Bukti implementasi Kaprodi terbaru | Bedakan UAT test client oleh executor dan penerimaan pengguna |
| [EVIDENCE-KAPRODI](../../iconix/EVIDENCE-KAPRODI.md) | Peta kebutuhan/rute/data terbaru | Berguna untuk keterlacakan Kaprodi; bukan bukti alur semua aktor dari data kosong |
| [trace-kebutuhan-vs-kode](../../iconix/trace-kebutuhan-vs-kode.md) | Register G-01–G-12 berguna dan H01 sudah diperbarui | Tambahkan F-01; jangan mengangkat usulan K-16/hitung otomatis/ambang 70 menjadi keputusan |
| [00-INDUK dan handoff aktor](../../handoff/2026-12-10/README.md) | Snapshot beberapa room pada hari yang sama | Koreksi 39 tes, belum ada Git, Kaprodi belum dibangun, kebutuhan Wali belum ada, dan H01 masih bocor |
| [ICONIX README](../../iconix/README.md) dan [spesifikasi UC](../../iconix/02-spesifikasi-use-case.md) | Masih menonjolkan 11 UC lama dan operasi Admin | Perbarui register status; jangan memakai penanda (A) lama sebagai keadaan terkini Kaprodi/Dosen |
| [Draf UC-13](../../iconix/draf-UC13-impor-kerangka-kurikulum.md) | Belum sesuai D-12–D-15 | Enam sheet vs empat sheet data; belum aktif/usulan vs langsung sah; penggantian versi lama vs versi baru; pratinjau bertahap vs Periksa/Impor |
| [Draf UC-14](../../iconix/draf-UC14-sahkan-kurikulum.md) | Ditunda oleh D-06 | Jangan menggambarkannya sebagai langkah wajib MVP |
| Brief robustness/sequence UC01–04 dan aktivasi | Desain form/approval terdahulu | Simpan jejak historis; revisi boundary dan status bila dipakai untuk alur impor sekarang |
| [Robustness UC12](../../iconix/brief-robustness-UC12/README.md), [sequence UC12](../../iconix/brief-sequence-UC12/README.md) | Target CPL sudah punya draf, tetapi berbentuk form lama | Selaraskan workbook, formula otomatis, pemeriksaan rentang/duplikat pada importer, dan audit |
| [Class Kaprodi](../../iconix/brief-class-kaprodi/README.md) | Diturunkan dari sequence lama | Entity banyak tetap relevan; boundary serta operasi aktifkan/setujui bukan bukti tombol saat ini |
| [Activity v2](../../iconix/brief-activity-proses-bisnis/README.md) | Rancangan 64 aksi, enam lajur, asumsi terdaftar | Bedakan desired process dari MVP; sesuaikan selisih yang sudah tertutup oleh impor/submit |
| [Alur tiga aktor](../../iconix/alur-end-to-end-3-aktor.md) | Baru terdeteksi saat audit; menyambungkan K-01–K-15 | Tambahkan F-01 serta bedakan input rumus dan prasyarat operasional RPS |
| [Brief BPMN](../../iconix/bpmn-alur-end-to-end/README.md) | Baru; 17 task, belum ada hasil gambar/source BPMN | Koreksi PG1, status T03, pemicu hitung, dan arti review/verifikasi; lihat F-09 |
| RA/RB/UC05 `.puml` dan `.png`, `01-use-case` | Artefak awal dalam inventaris | Jangan memperlakukannya sebagai diagram seluruh actor terbaru |
| [UAT Kaprodi](../../../uat/UAT-kaprodi.md), [UAT Dosen](../../../uat/UAT-dosen-pengampu.md) | Skenario dan dummy tersedia | Tambahkan perjalanan lintas aktor dengan CPMK baru, revisi, dan pembaca akhir |
| README, ARCHITECTURE, TEST_REPORT, TUTORIAL | Sebagian klaim runtime tertinggal | Contoh: Admin antarmuka tulis utama, 55 model, sumber tidak dipilih manual, dan batas agregasi yang tidak mencerminkan seluruh kode kini |
| [Arsitektur root](../../../../architecture/obe-mvp-current-target-flow.md) | Desain GIBS/RPS Studio berbeda | Status APPROVED/RPS induk/legacy adapter di sini bukan lifecycle Django sekarang |
| [v2 ADR](../../../../obeliks-v2/docs/decisions/0001-ui-stack.md) dan handoff November | Discovery/usulan serta snapshot historis | Bukan alasan untuk menyalin ulang aplikasi atau menganggap HTMX sudah terpasang |

Inventaris per berkas tersedia terpisah, termasuk gambar referensi, versi v1, template Excel, dan output render. Script activity dalam `brief-activity-proses-bisnis/sumber/` tercakup pada manifest sumber snapshot.

### 8.3 Koreksi terhadap rekomendasi dokumen trace

- **G-04:** `FormulaPolicy` dipilih berdasarkan tanggal mulai efektif; kode tidak mempunyai pemeriksaan kedaluwarsa di `formula_for`. Periode masa depan tidak otomatis ditolak bila kebijakan sebelumnya masih tersedia. Kekosongan yang pasti adalah tidak ada kebijakan program yang mulai berlaku sebelum/pada awal periode.
- **G-03:** ambang 60 pada sumber historis dan 70 pada konteks lain tidak otomatis bug. Keduanya boleh berbeda bila kebijakan dan label konteksnya memang berbeda. Menyeragamkan semuanya ke 70 memerlukan keputusan akademik.
- **G-12:** dua angka perlu direkonsiliasi, tetapi perubahan rumus tidak boleh diputuskan hanya dengan memilih angka yang tampak lebih cocok pada satu contoh.
- **Usulan K-16:** masih proposal kewenangan akademik. Nomor K-14/K-15 juga sudah digunakan sementara oleh Wali, sedangkan handoff GPM menyarankan mulai K-14. Daftar global perlu dikunci sebelum menerbitkan diagram baru; jangan mendaur ulang nomor diam-diam.
- **Periksa tanpa menyimpan:** benar dari sudut perubahan persisten. Secara implementasi importer menjalankan penulisan dalam transaksi lalu rollback; berbeda dari parser murni tanpa operasi DB.

## 9. Apa yang masih benar dari rancangan sebelumnya

Rantai Curriculum → CPL/MK → RPS/CPMK → asesmen → nilai Released → hasil → pembacaan tetap berguna. Pemisahan sumber historis dan asesmen resmi, kebutuhan provenance, perwalian berlaku, pemisahan penyusun/verifikator, serta prinsip tidak diambil bukan nol tetap relevan.

Yang berubah besar adalah **cara aktor mengisi dan mengesahkan data**, bukan nama entity semata. Satu workbook bisa memenuhi beberapa kebutuhan K sekaligus. Karena itu jumlah kebutuhan, jumlah tombol, dan jumlah use case tidak harus sama.

Misalnya K-01–K-05 dapat ditelusuri ke satu use case impor kerangka dengan validasi per sheet. K-06 berada pada impor target per periode. K-07–K-10 berada pada impor RPS, kemudian K-11 dan K-13 berupa transisi tersendiri. Diagram form per entity lama tidak langsung sesuai dengan pembagian ini.

## 10. Urutan kerja yang direkomendasikan

Ini urutan rekomendasi, **belum instruksi implementasi atau perubahan aturan**.

1. **Bekukan register kebutuhan dan keputusan yang sudah ada.** Tetapkan status aktif/diganti/ditunda untuk UC-01–UC-14; pertahankan nomor historis dan catat konflik K-14/K-15/K-16. Pembekuan ini tidak menambah kebutuhan baru.
2. **Selesaikan kontrak hasil untuk pembaca akhir.** Tentukan angka resmi, sumber, periode, coverage, dan perilaku CPMK baru. Gunakan F-01/F-04 sebagai acceptance case lintas Dosen–Wali–Mahasiswa.
3. **Putuskan operator data akademik.** Admin Akademik/superuser yang terdokumentasi bisa menjadi batas MVP; jika dialihkan ke Kaprodi, tulis keputusan kewenangan dan kebutuhan barunya dahulu.
4. **Lengkapi kontrak GPM untuk siklus RPS.** Verifikasi dan pengembalian, siapa pelakunya, status, komentar, serta dampak ke versi dan nilai lama. Jangan menyamakan review struktural otomatis dengan review akademik.
5. **Selaraskan UC impor Kaprodi dan Dosen.** Setelah teks UC stabil, turunkan robustness → sequence → class. Perbarui activity dan daftar selisih tanpa menghapus asumsi yang belum diputuskan.
6. **Jalankan satu UAT lintas aktor dengan data baru.** Kerangka baru → data akademik → CPMK baru → review → nilai → hitung → wali/mahasiswa → trace. Sertakan penolakan akses, kegagalan impor atomik, revisi RPS, dan hasil lama tetap dapat dijelaskan.
7. **Putuskan batas CQI dan kesiapan operasional.** CQI portal lengkap atau proses melalui operator; lalu uji deployment, backup/restore, PostgreSQL bila dipilih, concurrency, dan volume yang nyata. Kelulusan 51 tes bukan ukuran kapasitas 200 mahasiswa per angkatan.

Untuk melanjutkan robustness, jangan otomatis memilih “UC-05 berikutnya”. Dalam dokumen pengguna, nomor gambar 5 dapat berarti **K-05**, sementara UC-05 lama berarti CPMK. Rekomendasi artefak terdekat adalah menyelaraskan UC impor kerangka/target dan kontrak GPM yang menjadi prasyarat Dosen. Pilih satu unit setelah nomor dan statusnya jelas.

## 11. Verifikasi dan batas klaim selesai

| Pemeriksaan audit ini | Hasil |
|---|---|
| `manage.py test obe -v 1`, DB diarahkan ke memori | 51 tes, OK, 6,633 detik; system check tanpa isu |
| `makemigrations --check --dry-run`, DB memori | No changes detected |
| Snapshot SQLite URI mode=ro + query_only | Integritas OK, FK 0; schema/count tersimpan |
| Reproduksi H01 lama | 1 baris berwenang, 1 baris terlihat, 0 di luar cakupan |
| Probe lima identitas demo pada matriks impor | 0 baris di luar cakupan untuk setiap identitas |
| Probe revisi CPMK pada DB memori | F-01 dan F-04 direproduksi; file hasil disimpan |
| UAT browser pengguna | Tidak dilakukan dalam audit ini |
| DB production dan kapasitas deployment | Tidak diperiksa |

Tes bawaan tetap hijau karena alur Dosen menguji reuse CPMK seed yang sudah mempunyai target. Itu bukti jalur tersebut bekerja, bukan bukti semua CPMK/kurikulum baru tersambung sampai pembaca akhir.

## 12. Handoff singkat untuk tim penerima

Mulai dari laporan ini dan `KEPUTUSAN-MVP.md`, kemudian tiga analisis aktor. Gunakan kode commit 2a74461 **beserta berkas lokal belum committed dalam inventaris audit**; beberapa analisis terbaru belum masuk commit. Jangan menganggap checkout commit saja sudah memuat semua kebutuhan terbaru.

Prioritas masalah yang terbukti adalah profil setelah CPMK baru/revisi serta perbedaan angka lintas pembacaan. Prioritas keputusan adalah operator data akademik, loop revisi GPM, kontrak angka resmi, dan batas CQI. H01 lama telah diperbaiki pada jalur yang diuji. Jangan mengulang pengerjaan Kaprodi yang sudah ada, menghidupkan UC-14 tanpa keputusan, atau mengganti framework untuk menyelesaikan masalah domain/integrasi ini.

Audit ini hanya menambahkan paket bukti di `docs/audit/2026-12-10/`. Dokumen sumber tetap utuh agar keputusan dan pekerjaan room lain dapat ditinjau sebelum sinkronisasi.
