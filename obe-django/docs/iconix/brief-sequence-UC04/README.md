# Brief: sequence diagram UC-04 — Petakan CPL–mata kuliah beserta bobot

Versi 2 · 20 November 2026 · disusun menurut `../MASTER-CONTEXT-SEQUENCE.md` (v2). Versi lama disimpan di `README-v1.md` dan tidak dipakai lagi.

Bagian 1–7 dan 9 adalah hasil analisis. **Agen ilustrator cukup mengikuti bagian 8.** Jangan menambah, menghapus, atau mengganti nama apa pun; kalau ada yang tidak jelas, kembalikan ke agen analisis.

---

## Bagian 1 — Identitas diagram

| Butir | Isi |
|---|---|
| Use case | UC-04 Petakan CPL–mata kuliah beserta bobot, dua langkah: **usulkan bobot** dan **setujui bobot** |
| Aktor | Kaprodi |
| Kebutuhan | K-05 Menetapkan bobot kontribusi CPL |
| Robustness sumber | Robustness diagram UC-04 (`../brief-robustness-UC04/README.md`) |
| Hasil yang diharapkan | Satu pemetaan mata kuliah–CPL tersimpan berstatus usulan, lalu disetujui sehingga berstatus Approved. Kaprodi melihat hasilnya di Daftar Bobot CPL. |
| Prasyarat | Kaprodi sudah masuk ke sistem dan berwenang atas program studinya. Mata kuliah sudah ditempatkan pada kurikulum (UC-02) dan CPL sudah ada (UC-03). |
| Di luar lingkup | Mengubah bobot yang sudah Approved (perlu versi baru, lihat R-15) dan memakai bobot untuk menghitung capaian (UC-09). |

## Bagian 2 — Dasar domain

**Istilah** (glosarium master context 5.1): bobot kontribusi, CPL, penempatan mata kuliah (di diagram disebut **mata kuliah kurikulum**).

Di diagram, **pemetaan** berarti satu objek `CourseCplMap`, dan **bobot** berarti besar angkanya. Pembedaan ini mengikuti teks UC-04 ("Sistem menyimpan pemetaan berstatus usulan", "Kaprodi mengisi bobot kontribusi").

**Aturan bisnis yang dijalankan**

| ID | Aturan | Sumber | Status |
|---|---|---|---|
| R-11 | Bobot ditetapkan untuk pasangan mata kuliah-dalam-kurikulum dan CPL | [B] [I] | pasti |
| R-12 | Bobot harus lebih besar dari nol | [I] | **perlu konfirmasi** |
| R-13 | Satu pasangan mata kuliah dan CPL hanya sekali per versi | [I] | **perlu konfirmasi** |
| R-14 | Bobot diusulkan lalu disetujui | [B] [I] | pasti |
| R-15 | Bobot yang sudah disetujui tidak diubah | [I] | **perlu konfirmasi**, sejalan dengan R-03 |
| — | Alasan wajib diisi bersama bobot | [B] UC-04 langkah 2 | pasti |
| — | Versi wajib diisi | [I] | pasti untuk implementasi; siapa yang mengisi masih pertanyaan terbuka |
| — | Pengusul dan penyetuju dicatat | rancangan, dari S-02 | **perlu konfirmasi** |

**Selisih implementasi yang menyangkut use case ini** (tidak digambar sebagai rancangan)

| ID | Di `obe-django` | Di rancangan |
|---|---|---|
| S-01 | Kedua form hanya ada di Django Admin dan hanya bisa dibuka superuser | Kaprodi punya Form Bobot CPL–Mata Kuliah dan Form Persetujuan Bobot sendiri |
| S-02 | Pengusul dan penyetuju tidak dicatat | Pengusul diisi saat pemetaan dibuat, penyetuju saat disetujui, keduanya dari akun Kaprodi yang masuk |
| S-07 | Tidak ada perintah setujui; status diubah dengan mengetik "Approved" di kolom status | Persetujuan adalah tindakan sendiri, `setujui()` |
| S-UC04-a | Status awal diketik bebas oleh pengguna | Sistem menetapkan status awal usulan |
| S-UC04-b | Pemetaan yang sudah Approved tampil hanya-baca tanpa tombol Simpan; kiriman paksa ditolak dengan galat 403 | Form ditampilkan ulang dengan pesan galat |
| S-UC04-c | Bila penyimpanan gagal, Django menampilkan halaman galat umum | Form ditampilkan ulang dengan pesan galat |

## Bagian 3 — Daftar lifeline

| ID | Nama | Jenis | Tanggung jawab | Justifikasi |
|---|---|---|---|---|
| L1 | Kaprodi | Aktor | Mengusulkan dan menyetujui pemetaan, menerima hasilnya | Aktor UC-04. Satu lifeline walau di robustness digambar dua kali. |
| L2 | Form Bobot CPL–Mata Kuliah | Boundary | Menerima isian usulan, memeriksa kelengkapan isian, meneruskan permintaan ke entity, menampilkan galat | Boundary masukan langkah 1 |
| L3 | Form Persetujuan Bobot | Boundary | Menerima pilihan pemetaan yang disetujui, meneruskan permintaan ke entity, menampilkan galat | Boundary masukan langkah 2 |
| L4 | CurriculumCourse | Entity | Menjawab apakah mata kuliah kurikulum ada | Entity yang dibaca control Validasi isian bobot |
| L5 | Cpl | Entity | Menjawab apakah CPL ada | Entity yang dibaca control Validasi isian bobot |
| L6 | CourseCplMap | Entity | Memeriksa bobot dan keunikan pasangan, membuat dan menyimpan pemetaan (langkah 1); memeriksa status, menyetujui, dan menyimpan pemetaan (langkah 2) | Entity yang dibaca dan ditulis di kedua langkah. Satu lifeline walau di robustness digambar dua kali. |
| L7 | Daftar Bobot CPL | Boundary | Menampilkan pemetaan yang baru tersimpan atau disetujui beserta konfirmasi | Boundary keluaran kedua langkah. Satu lifeline walau di robustness digambar dua kali. |

**Tanpa control class.** Persetujuan hanya menyentuh satu objek (`CourseCplMap`), jadi tidak ada koordinasi lintas objek yang membutuhkan control class.

## Bagian 4 — Daftar pesan

Pesan bernomor adalah pemanggilan. Baris bertanda "—" di kolom No. adalah return message (KV-6), digambar karena hasilnya menentukan guard.

**Langkah 1 — Usulkan bobot CPL pada mata kuliah**

| No. | Dari | Ke | Operasi | Parameter | Jenis | Kondisi | Aturan |
|---|---|---|---|---|---|---|---|
| 1 | Kaprodi | Form Bobot CPL–Mata Kuliah | pilih mata kuliah kurikulum dan CPL, isi bobot, versi, dan alasan, tekan Simpan | mata kuliah kurikulum, CPL, bobot, versi, alasan | aksi aktor | — | — |
| 2 | Form Bobot CPL–Mata Kuliah | Form Bobot CPL–Mata Kuliah | `validasi_isian()` | — | ke diri sendiri | — | kelengkapan isian [B] [I] |
| 3 | Form Bobot CPL–Mata Kuliah | CurriculumCourse | `cek_ada(mata_kuliah_kurikulum) {kelas}` | mata kuliah kurikulum | sinkron, tingkat kelas | — | R-11 |
| — | CurriculumCourse | Form Bobot CPL–Mata Kuliah | `ada: ya/tidak` | — | return | — | — |
| 4 | Form Bobot CPL–Mata Kuliah | Cpl | `cek_ada(cpl) {kelas}` | CPL | sinkron, tingkat kelas | — | R-11 |
| — | Cpl | Form Bobot CPL–Mata Kuliah | `ada: ya/tidak` | — | return | — | — |
| 5 | Form Bobot CPL–Mata Kuliah | CourseCplMap | `cek_bobot_positif(bobot) {kelas}` | bobot | sinkron, tingkat kelas | — | R-12 |
| — | CourseCplMap | Form Bobot CPL–Mata Kuliah | `positif: ya/tidak` | — | return | — | — |
| 6 | Form Bobot CPL–Mata Kuliah | CourseCplMap | `cek_pasangan_unik(mata_kuliah_kurikulum, cpl, versi) {kelas}` | tiga parameter | sinkron, tingkat kelas | — | R-13 |
| — | CourseCplMap | Form Bobot CPL–Mata Kuliah | `unik: ya/tidak` | — | return | — | — |
| 7 | Form Bobot CPL–Mata Kuliah | CourseCplMap | `«create» buat(mata_kuliah_kurikulum, cpl, bobot, versi, alasan, pengusul)` | enam parameter | pembuatan objek | isian valid | R-14 (status awal usulan); S-02 |
| 8 | Form Bobot CPL–Mata Kuliah | CourseCplMap | `simpan()` | — | sinkron | isian valid | KV-1 |
| — | CourseCplMap | Form Bobot CPL–Mata Kuliah | `tersimpan: ya/tidak` | — | return | isian valid | — |
| 9 | Form Bobot CPL–Mata Kuliah | Daftar Bobot CPL | `tampilkan(pemetaan)` | pemetaan baru | sinkron | tersimpan | — |
| 10 | Daftar Bobot CPL | Kaprodi | tampilkan konfirmasi | — | sinkron | tersimpan | — |
| 11 | Form Bobot CPL–Mata Kuliah | Kaprodi | tampilkan ulang form dengan pesan galat | — | sinkron | gagal simpan | KV-8 |
| 12 | Form Bobot CPL–Mata Kuliah | Kaprodi | tampilkan ulang form dengan pesan galat | — | sinkron | isian tidak valid | KV-8 |

**Langkah 2 — Setujui bobot**

| No. | Dari | Ke | Operasi | Parameter | Jenis | Kondisi | Aturan |
|---|---|---|---|---|---|---|---|
| 13 | Kaprodi | Form Persetujuan Bobot | pilih pemetaan, tekan Setujui | pemetaan | aksi aktor | — | — |
| 14 | Form Persetujuan Bobot | CourseCplMap | `cek_belum_disetujui()` | — | sinkron | — | R-15 |
| — | CourseCplMap | Form Persetujuan Bobot | `belum disetujui: ya/tidak` | — | return | — | — |
| 15 | Form Persetujuan Bobot | CourseCplMap | `setujui(penyetuju)` | penyetuju | sinkron | belum Approved | R-14; S-02, S-07 |
| 16 | Form Persetujuan Bobot | CourseCplMap | `simpan()` | — | sinkron | belum Approved | KV-1 |
| — | CourseCplMap | Form Persetujuan Bobot | `tersimpan: ya/tidak` | — | return | belum Approved | — |
| 17 | Form Persetujuan Bobot | Daftar Bobot CPL | `tampilkan(pemetaan)` | pemetaan yang disetujui | sinkron | tersimpan | — |
| 18 | Daftar Bobot CPL | Kaprodi | tampilkan konfirmasi | — | sinkron | tersimpan | — |
| 19 | Form Persetujuan Bobot | Kaprodi | tampilkan ulang form dengan pesan galat | — | sinkron | gagal simpan | KV-8 |
| 20 | Form Persetujuan Bobot | Kaprodi | tampilkan ulang form dengan pesan galat | — | sinkron | sudah Approved | KV-8 |

`pengusul` dan `penyetuju` diisi sistem dari akun Kaprodi yang sedang masuk, bukan diketik.

## Bagian 5 — Pemetaan robustness ke sequence

| Control robustness | Realisasi operasi | Pemilik | Alasan desain |
|---|---|---|---|
| Validasi isian bobot | 2 `validasi_isian()` | Form Bobot CPL–Mata Kuliah | Kelengkapan dan tipe isian adalah urusan antarmuka (KV-5) |
| Validasi isian bobot | 3 `cek_ada(mata_kuliah_kurikulum) {kelas}` | CurriculumCourse | Keberadaan mata kuliah kurikulum dijawab oleh CurriculumCourse |
| Validasi isian bobot | 4 `cek_ada(cpl) {kelas}` | Cpl | Keberadaan CPL dijawab oleh Cpl |
| Periksa aturan bobot | 5 `cek_bobot_positif(bobot) {kelas}` | CourseCplMap | Nilai yang diizinkan adalah aturan bisnis entity (KV-5, R-12). Tingkat kelas karena objek pemetaannya belum dibuat. |
| Periksa aturan bobot | 6 `cek_pasangan_unik(mata_kuliah_kurikulum, cpl, versi) {kelas}` | CourseCplMap | Keunikan pasangan adalah aturan pemetaan (R-13). Tingkat kelas karena membandingkan dengan semua pemetaan (KV-3). |
| Simpan usulan bobot | 7 `«create» buat(…)`, 8 `simpan()` | CourseCplMap | Pemetaan membentuk dirinya dengan status awal usulan, lalu menyimpan dirinya (KV-4, KV-1) |
| Simpan usulan bobot | 9 `tampilkan(pemetaan)` | Daftar Bobot CPL | Sambungan "berhasil" di robustness menjadi perpindahan ke halaman daftar |
| Periksa status bobot | 14 `cek_belum_disetujui()` | CourseCplMap | Status adalah milik pemetaan itu sendiri. Operasi tingkat objek, dikirim ke pemetaan yang dipilih. |
| Simpan persetujuan | 15 `setujui(penyetuju)` | CourseCplMap | Perubahan status adalah aturan bisnis pemetaan (R-14). Dipisah dari pengusulan sesuai S-07. |
| Simpan persetujuan | 16 `simpan()` | CourseCplMap | KV-1 |
| Simpan persetujuan | 17 `tampilkan(pemetaan)` | Daftar Bobot CPL | Sambungan "berhasil" di robustness |

Kelima control robustness terealisasi; tidak ada control yang hilang.

## Bagian 6 — Keterlacakan

| Langkah use case | Pesan | Kebutuhan | Aturan dan sumbernya | Implementasi di `obe-django` (pelengkap) |
|---|---|---|---|---|
| 1 | 1 | K-05 | — | Halaman tambah `course_cpl_map` di Django Admin; hanya superuser (S-01); status diketik pengguna (S-UC04-a) |
| 2 | 2–4 | K-05 | kelengkapan isian [B] [I]; R-11 [B] [I] | `DomainForm.is_valid()` dan `clean()` (`obe/admin.py`, `class DomainForm`), termasuk pencarian kolom relasi `curriculum_course` dan `cpl` |
| 3 | 5 | K-05 | R-12 [I] | `CheckConstraint course_cpl_map_check_0` (`contribution > 0`, `obe/models.py`, `class CourseCplMap`), diperiksa `full_clean()` saat validasi form |
| 3 | 6 | K-05 | R-13 [I] | `validate_unique()`; `unique_together = (curriculum_course, cpl, version)` |
| 4 | 7–8 | K-05 | R-14 [B] [I] | `DomainAdmin.save_model()`: `full_clean()` lalu `save()`, di dalam `transaction.atomic`. Pengusul tidak dicatat (S-02). |
| 5 | 9–10 | K-05 | — | `response_add()`: arahkan ke halaman daftar dengan pesan berhasil |
| A1 | 11 | K-05 | — | Belum ada (S-UC04-c) |
| A2, A3 | 12 | K-05 | R-11, R-12, R-13 | Form ditampilkan ulang dengan pesan galat bawaan Django Admin |
| 6 | 13 | K-05 | — | Membuka halaman ubah baris yang sama; tidak ada tombol Setujui (S-07) |
| 7 | 14 | K-05 | R-15 [I] | `DomainAdmin.frozen()`: `course_cpl_map` termasuk `VERSIONED`, sehingga baris berstatus `Approved` dikunci |
| 8 | 15–16 | K-05 | R-14 | Pengguna mengetik `Approved` di kolom status, lalu `save_model()`. Penyetuju tidak dicatat (S-02). |
| 9 | 17–18 | K-05 | — | `response_change()`: arahkan ke halaman daftar dengan pesan berhasil |
| A4 | 19 | K-05 | — | Belum ada (S-UC04-c) |
| A5 | 20 | K-05 | R-15 | `get_readonly_fields()` dan `has_change_permission()`: form hanya-baca tanpa tombol Simpan (S-UC04-b) |

## Bagian 7 — Catatan desain

1. **Satu diagram, dua langkah.** Mengusulkan dan menyetujui adalah dua tindakan terpisah dalam satu use case. Langkah 2 dimulai oleh Kaprodi (pesan 13), bukan oleh Daftar Bobot CPL.
2. **Operasi rancangan.** Semua operasi di bagian 4 adalah rancangan untuk `obeliks-v2` dan **belum ada di kode**. Untuk class diagram:
   - Form Bobot CPL–Mata Kuliah: `validasi_isian()`
   - Form Persetujuan Bobot: tidak punya operasi sendiri di diagram ini
   - CurriculumCourse: `cek_ada(mata_kuliah_kurikulum)` `{static}` (ditambahkan ke operasi dari UC-02)
   - Cpl: `cek_ada(cpl)` `{static}`
   - CourseCplMap: `cek_bobot_positif(bobot)` `{static}`, `cek_pasangan_unik(mata_kuliah_kurikulum, cpl, versi)` `{static}`, `buat(mata_kuliah_kurikulum, cpl, bobot, versi, alasan, pengusul)` «create», `simpan()`, `cek_belum_disetujui()`, `setujui(penyetuju)`
   - Daftar Bobot CPL: `tampilkan(pemetaan)`
   - Atribut baru di CourseCplMap untuk class diagram: `pengusul` dan `penyetuju` (S-02).
3. **Penyederhanaan yang dipakai.**
   - KV-4: lifeline CourseCplMap digambar sejak atas walaupun pemetaan baru dibuat di pesan 7.
   - Pemeriksaan langkah 1 sebenarnya berhenti pada kegagalan pertama. Di diagram, digabung menjadi satu `alt` dengan guard gabungan, sama dengan UC-01.
4. **Lifeline CourseCplMap dipakai di dua peran.** Di langkah 1 ia pemetaan baru; di langkah 2 ia pemetaan yang dipilih Kaprodi. Tetap satu lifeline karena satu kelas.
5. **Langkah 2 tanpa `validasi_isian()`.** Kaprodi hanya memilih pemetaan dan menekan Setujui, tidak mengisi apa pun. Robustness langkah 2 juga tidak punya control validasi isian.
6. **Pesan 9 dan 17 berjalan dari boundary ke boundary**, dengan alasan yang sama seperti pesan 7 di UC-01.
7. **Label robustness sudah disesuaikan** (brief robustness UC-04 versi 2). Garis #14 kini "pilih bobot, tekan Setujui", dan garis #1 menyebut versi, sama dengan pesan 1 dan 13 di sini.
8. **Teks use case di margin** adalah versi yang diperhalus dari `02-spesifikasi-use-case.md`. `02-spesifikasi` perlu diperbarui agar sama.
9. **Asumsi yang perlu konfirmasi:** R-12 (bobot > 0), R-13 (pasangan unik per versi), R-15 (Approved tidak diubah), serta pencatatan pengusul dan penyetuju.
10. **Pertanyaan terbuka** (tidak dimasukkan ke diagram):
    - Apakah CPL dan mata kuliah kurikulum harus berasal dari kurikulum yang sama? Secara domain seharusnya ya, tetapi dokumen dan implementasi tidak memeriksanya.
    - Siapa yang menentukan versi: Kaprodi mengetiknya, atau sistem menetapkannya?
    - Apakah ada batas atas bobot atau syarat jumlah bobot per CPL?

---

## Bagian 8 — Instruksi penggambaran

### 8.1 Hasil yang diminta

- Satu diagram, kanvas putih, kira-kira **1950 × 2070 px** (potret).
- Ekspor **PNG** dengan nama `04-sequence-UC04.png`, dan simpan file sumbernya dengan nama yang sama.
- Simpan di `obe-django/docs/iconix/`.

### 8.2 Notasi

Sama dengan sequence UC-02 (`../brief-sequence-UC02/README.md` bagian 8.2), termasuk pemisah langkah. Lingkaran entity sekitar 110 × 80 px supaya "CurriculumCourse" dan "CourseCplMap" muat. **Tanpa baris kedua di bawah nama lifeline.**

Gaya: hitam putih, garis 1,5 px, tanpa isi warna, tanpa bayangan, tanpa activation bar. Label pesan Arial/Helvetica 11 px, di atas garis, dengan latar putih. Nomor pesan ditulis di depan label. Return message tidak bernomor.

### 8.3 Lifeline (7 objek, kiri ke kanan)

| ID | Simbol | Nama | x |
|---|---|---|---|
| L1 | Aktor | Kaprodi | 480 |
| L2 | Boundary | Form Bobot ↵ CPL–Mata Kuliah | 700 |
| L3 | Boundary | Form Persetujuan ↵ Bobot | 920 |
| L4 | Entity | CurriculumCourse | 1140 |
| L5 | Entity | Cpl | 1360 |
| L6 | Entity | CourseCplMap | 1580 |
| L7 | Boundary | Daftar Bobot CPL | 1800 |

Kepala lifeline sejajar di y ≈ 110. Lifeline berakhir di y ≈ 2020.

### 8.4 Teks use case di margin kiri

Kolom x = 30 sampai 400, Arial/Helvetica 11 px, rata kiri. Judul "Alur utama", "Alur alternatif", dan "Alur utama (lanjutan)" dicetak tebal.

| Teks (tulis persis) | Sejajar dengan pesan |
|---|---|
| **Alur utama** | di atas teks nomor 1 |
| 1. Kaprodi membuka Form Bobot CPL–Mata Kuliah, memilih mata kuliah kurikulum dan CPL, mengisi bobot, versi, dan alasan, lalu menekan Simpan. | 1 |
| 2. Sistem memeriksa kelengkapan isian dan memastikan mata kuliah kurikulum dan CPL ada. | 2–4 |
| 3. Sistem memeriksa bahwa bobot lebih dari nol dan pasangan mata kuliah dan CPL belum ada di versi itu. | 5–6 |
| 4. Sistem membuat pemetaan baru berstatus usulan, lalu menyimpannya. | 7–8 |
| 5. Sistem menampilkan Daftar Bobot CPL beserta konfirmasi. | 9–10 |
| **Alur alternatif** | di atas teks A1 |
| A1. Penyimpanan gagal (langkah 4): form ditampilkan ulang dengan pesan galat. | 11 |
| A2. Isian tidak lengkap, atau mata kuliah kurikulum atau CPL tidak ada (langkah 2): form ditampilkan ulang dengan pesan galat. | 12 |
| A3. Bobot tidak lebih dari nol, atau pasangan sudah ada di versi itu (langkah 3): form ditampilkan ulang dengan pesan galat. | 12, di bawah A2 |
| **Alur utama (lanjutan)** | di atas teks nomor 6 |
| 6. Kaprodi membuka Form Persetujuan Bobot, memilih pemetaan, lalu menekan Setujui. | 13 |
| 7. Sistem memastikan pemetaan belum Approved. | 14 |
| 8. Sistem mengubah status pemetaan menjadi Approved dan mencatat penyetujunya, lalu menyimpannya. | 15–16 |
| 9. Sistem menampilkan Daftar Bobot CPL beserta konfirmasi. | 17–18 |
| **Alur alternatif** | di atas teks A4 |
| A4. Penyimpanan gagal (langkah 8): form ditampilkan ulang dengan pesan galat. | 19 |
| A5. Pemetaan sudah Approved (langkah 7): form ditampilkan ulang dengan pesan galat. | 20 |

### 8.5 Pesan (urut dari atas ke bawah)

Tanda `↵` berarti pindah baris. Nilai y perkiraan; jarak antarpesan boleh disesuaikan asal urutannya sama.

**Pemisah "Langkah 1 — Usulkan bobot CPL pada mata kuliah" di y ≈ 170**

| # | Dari | Ke | Jenis | Label (tulis persis) | y |
|---|---|---|---|---|---|
| 1 | Kaprodi | Form Bobot CPL–Mata Kuliah | sinkron | 1. pilih mata kuliah kurikulum dan CPL; ↵ isi bobot, versi, alasan; tekan Simpan | 220 |
| 2 | Form Bobot CPL–Mata Kuliah | Form Bobot CPL–Mata Kuliah | ke diri sendiri | 2. validasi_isian() | 280 |
| 3 | Form Bobot CPL–Mata Kuliah | CurriculumCourse | sinkron | 3. cek_ada(mata_kuliah_kurikulum) {kelas} | 345 |
| — | CurriculumCourse | Form Bobot CPL–Mata Kuliah | return | ada: ya/tidak | 385 |
| 4 | Form Bobot CPL–Mata Kuliah | Cpl | sinkron | 4. cek_ada(cpl) {kelas} | 440 |
| — | Cpl | Form Bobot CPL–Mata Kuliah | return | ada: ya/tidak | 480 |
| 5 | Form Bobot CPL–Mata Kuliah | CourseCplMap | sinkron | 5. cek_bobot_positif(bobot) {kelas} | 535 |
| — | CourseCplMap | Form Bobot CPL–Mata Kuliah | return | positif: ya/tidak | 575 |
| 6 | Form Bobot CPL–Mata Kuliah | CourseCplMap | sinkron | 6. cek_pasangan_unik(mata_kuliah_kurikulum, ↵ cpl, versi) {kelas} | 630 |
| — | CourseCplMap | Form Bobot CPL–Mata Kuliah | return | unik: ya/tidak | 670 |
| 7 | Form Bobot CPL–Mata Kuliah | CourseCplMap | pembuatan objek | 7. «create» buat(mata_kuliah_kurikulum, cpl, ↵ bobot, versi, alasan, pengusul) | 760 |
| 8 | Form Bobot CPL–Mata Kuliah | CourseCplMap | sinkron | 8. simpan() | 825 |
| — | CourseCplMap | Form Bobot CPL–Mata Kuliah | return | tersimpan: ya/tidak | 865 |
| 9 | Form Bobot CPL–Mata Kuliah | Daftar Bobot CPL | sinkron | 9. tampilkan(pemetaan) | 945 |
| 10 | Daftar Bobot CPL | Kaprodi | sinkron | 10. tampilkan konfirmasi | 1000 |
| 11 | Form Bobot CPL–Mata Kuliah | Kaprodi | sinkron | 11. tampilkan ulang form ↵ dengan pesan galat | 1080 |
| 12 | Form Bobot CPL–Mata Kuliah | Kaprodi | sinkron | 12. tampilkan ulang form ↵ dengan pesan galat | 1185 |

**Pemisah "Langkah 2 — Setujui bobot" di y ≈ 1285**

| # | Dari | Ke | Jenis | Label (tulis persis) | y |
|---|---|---|---|---|---|
| 13 | Kaprodi | Form Persetujuan Bobot | sinkron | 13. pilih pemetaan; tekan Setujui | 1335 |
| 14 | Form Persetujuan Bobot | CourseCplMap | sinkron | 14. cek_belum_disetujui() | 1400 |
| — | CourseCplMap | Form Persetujuan Bobot | return | belum disetujui: ya/tidak | 1440 |
| 15 | Form Persetujuan Bobot | CourseCplMap | sinkron | 15. setujui(penyetuju) | 1525 |
| 16 | Form Persetujuan Bobot | CourseCplMap | sinkron | 16. simpan() | 1590 |
| — | CourseCplMap | Form Persetujuan Bobot | return | tersimpan: ya/tidak | 1630 |
| 17 | Form Persetujuan Bobot | Daftar Bobot CPL | sinkron | 17. tampilkan(pemetaan) | 1710 |
| 18 | Daftar Bobot CPL | Kaprodi | sinkron | 18. tampilkan konfirmasi | 1765 |
| 19 | Form Persetujuan Bobot | Kaprodi | sinkron | 19. tampilkan ulang form ↵ dengan pesan galat | 1845 |
| 20 | Form Persetujuan Bobot | Kaprodi | sinkron | 20. tampilkan ulang form ↵ dengan pesan galat | 1950 |

Banyak pesan melintasi lifeline lain di antaranya (misalnya 5–8, 10, 14–16, 18). Itu benar; jangan dibelokkan.

### 8.6 Fragmen (empat `alt`, dua pasang bersarang)

**Langkah 1, `alt` luar**
- Bingkai y ≈ 705 sampai y ≈ 1220, x ≈ 440 sampai x ≈ 1880.
- Bagian atas (pesan 7 sampai 11), syarat: `[isian lengkap, data acuan ada, bobot positif, dan pasangan belum ada]`
- Garis pemisah putus-putus di y ≈ 1140.
- Bagian bawah (pesan 12), syarat: `[isian tidak lengkap, data acuan tidak ada, bobot tidak positif, atau pasangan sudah ada]`

**Langkah 1, `alt` dalam**, di dalam bagian atas `alt` luar
- Bingkai y ≈ 895 sampai y ≈ 1110, x ≈ 460 sampai x ≈ 1860.
- Bagian atas (pesan 9–10), syarat: `[tersimpan]`
- Garis pemisah putus-putus di y ≈ 1035.
- Bagian bawah (pesan 11), syarat: `[gagal simpan]`

**Langkah 2, `alt` luar**
- Bingkai y ≈ 1475 sampai y ≈ 1985, x ≈ 440 sampai x ≈ 1880.
- Bagian atas (pesan 15 sampai 19), syarat: `[belum Approved]`
- Garis pemisah putus-putus di y ≈ 1905.
- Bagian bawah (pesan 20), syarat: `[sudah Approved]`

**Langkah 2, `alt` dalam**, di dalam bagian atas `alt` luar langkah 2
- Bingkai y ≈ 1660 sampai y ≈ 1875, x ≈ 460 sampai x ≈ 1860.
- Bagian atas (pesan 17–18), syarat: `[tersimpan]`
- Garis pemisah putus-putus di y ≈ 1800.
- Bagian bawah (pesan 19), syarat: `[gagal simpan]`

"Data acuan" di guard langkah 1 berarti mata kuliah kurikulum dan CPL.

### 8.7 Catatan (2)

Di sebelah kanan lifeline CourseCplMap, sekitar x 1610–1790, dihubungkan dengan garis putus-putus tipis ke ujung pesannya. Isinya (tulis persis):

- Catatan 1, ke pesan 7 (y ≈ 725–795):
  > Pemetaan baru berstatus usulan.
- Catatan 2, ke pesan 15 (y ≈ 1490–1560):
  > Status menjadi Approved; penyetuju dicatat.

### 8.8 Larangan

1. **Tepat 7 lifeline.** Jangan menambah lifeline "Admin", "DomainForm", "Controller", "Sistem", "Database", "Server", atau "Validator".
2. **Jangan menulis keterangan teknologi di bawah nama lifeline**, seperti `(DomainForm)` atau `(halaman daftar)`.
3. **Jangan menggambar Kaprodi, CourseCplMap, atau Daftar Bobot CPL dua kali.**
4. **Tulis nama operasi persis**, termasuk akhiran `{kelas}` dan awalan `«create»`. Pesan 14, 15, dan 16 **tidak** berakhiran `{kelas}`.
5. **Jangan memakai nama method Django** seperti `is_valid()`, `clean()`, `full_clean()`, `validate_unique()`, `get()`, `save()`, atau `save_model()`.
6. **Jangan menggambar persetujuan sebagai "ubah status" atau "status = Approved".** Pakai `setujui(penyetuju)`.
7. **Kaprodi hanya bertukar pesan dengan boundary**, yaitu pesan 1, 10, 11, 12, 13, 18, 19, dan 20.
8. **Jangan menambah pesan dari Daftar Bobot CPL ke Form Persetujuan Bobot.** Langkah 2 dimulai oleh Kaprodi (pesan 13).
9. **Jangan menambah aturan** seperti "total bobot per CPL = 1", "bobot maksimal 1", atau "CPL harus dari kurikulum yang sama". Itu masih pertanyaan terbuka.
10. **Jangan menambah langkah menghitung capaian.** Itu milik UC-09.
11. **Jangan menambah langkah login atau cek hak akses.**
12. **Jangan mengarang kalimat pesan galat.** Pakai "tampilkan ulang form dengan pesan galat".
13. **Jangan menambah return message selain tujuh yang ada di bagian 8.5.**
14. **Jangan memberi warna** dan jangan memberi judul besar di kanvas. Cukup dua pemisah langkah.

### 8.9 Cek sebelum menyerahkan

- [ ] 7 lifeline: 1 aktor, 3 boundary, 3 entity, urutan kiri ke kanan sesuai 8.3, tanpa baris kedua di bawah nama.
- [ ] 20 pesan bernomor 1–20 dan 7 return message tanpa nomor, urut dari atas ke bawah.
- [ ] Pesan 2 berupa pesan ke diri sendiri. Langkah 2 tidak punya pesan ke diri sendiri.
- [ ] Pesan 7 berlabel `«create»`; pesan 3, 4, 5, dan 6 berakhiran `{kelas}`.
- [ ] Return message bergaris putus-putus dengan kepala panah terbuka.
- [ ] 2 pemisah langkah dengan judul yang benar.
- [ ] 4 fragmen `alt`: di tiap langkah, yang dalam berada di bagian atas yang luar, masing-masing dengan dua syarat.
- [ ] 2 catatan, terhubung ke pesan 7 dan 15.
- [ ] Teks use case di margin kiri, sejajar dengan pesannya.
- [ ] "CurriculumCourse" dan "CourseCplMap" terbaca utuh di dalam lingkarannya.
- [ ] Tidak ada nama kelas atau method Django di gambar.
- [ ] PNG terbaca jelas saat diperbesar 100%.

### 8.10 Referensi (PlantUML)

Kalau kamu memakai PlantUML, mulai dari kode ini. Teks use case ditaruh sebagai catatan di kiri Kaprodi. Kalau kamu memakai alat gambar lain, pakai kode ini hanya untuk mengecek urutan pesan.

```plantuml
@startuml 04-sequence-UC04
' Sequence diagram -- ICONIX langkah 3
' Use case: UC-04 Petakan CPL-mata kuliah beserta bobot (K-05)
' Rancangan untuk obeliks-v2, mengikuti MASTER-CONTEXT-SEQUENCE v2
skinparam shadowing false
skinparam monochrome true
hide footbox

actor "Kaprodi" as KP
boundary "Form Bobot\nCPL–Mata Kuliah" as FB
boundary "Form Persetujuan\nBobot" as FP
entity "CurriculumCourse" as CC
entity "Cpl" as CP
entity "CourseCplMap" as M
boundary "Daftar Bobot CPL" as D

== Langkah 1 — Usulkan bobot CPL pada mata kuliah ==

note left of KP
  **Alur utama**
  1. Kaprodi membuka Form Bobot CPL–Mata Kuliah,
  memilih mata kuliah kurikulum dan CPL, mengisi
  bobot, versi, dan alasan, lalu menekan Simpan.
end note
KP -> FB : 1. pilih mata kuliah kurikulum dan CPL;\nisi bobot, versi, alasan; tekan Simpan

note left of KP
  2. Sistem memeriksa kelengkapan isian dan
  memastikan mata kuliah kurikulum dan CPL ada.
end note
FB -> FB : 2. validasi_isian()
FB -> CC : 3. cek_ada(mata_kuliah_kurikulum) {kelas}
CC --> FB : ada: ya/tidak
FB -> CP : 4. cek_ada(cpl) {kelas}
CP --> FB : ada: ya/tidak

note left of KP
  3. Sistem memeriksa bahwa bobot lebih dari nol
  dan pasangan mata kuliah dan CPL belum ada
  di versi itu.
end note
FB -> M : 5. cek_bobot_positif(bobot) {kelas}
M --> FB : positif: ya/tidak
FB -> M : 6. cek_pasangan_unik(mata_kuliah_kurikulum,\ncpl, versi) {kelas}
M --> FB : unik: ya/tidak

alt isian lengkap, data acuan ada, bobot positif, dan pasangan belum ada
  note left of KP
    4. Sistem membuat pemetaan baru berstatus
    usulan, lalu menyimpannya.
  end note
  FB -> M : 7. «create» buat(mata_kuliah_kurikulum, cpl,\nbobot, versi, alasan, pengusul)
  note right of M
    Pemetaan baru
    berstatus usulan.
  end note
  FB -> M : 8. simpan()
  M --> FB : tersimpan: ya/tidak
  alt tersimpan
    note left of KP
      5. Sistem menampilkan Daftar Bobot CPL
      beserta konfirmasi.
    end note
    FB -> D : 9. tampilkan(pemetaan)
    D -> KP : 10. tampilkan konfirmasi
  else gagal simpan
    note left of KP
      **Alur alternatif**
      A1. Penyimpanan gagal (langkah 4): form
      ditampilkan ulang dengan pesan galat.
    end note
    FB -> KP : 11. tampilkan ulang form\ndengan pesan galat
  end
else isian tidak lengkap, data acuan tidak ada, bobot tidak positif, atau pasangan sudah ada
  note left of KP
    A2. Isian tidak lengkap, atau mata kuliah
    kurikulum atau CPL tidak ada (langkah 2): form
    ditampilkan ulang dengan pesan galat.
    A3. Bobot tidak lebih dari nol, atau pasangan
    sudah ada di versi itu (langkah 3): form
    ditampilkan ulang dengan pesan galat.
  end note
  FB -> KP : 12. tampilkan ulang form\ndengan pesan galat
end

== Langkah 2 — Setujui bobot ==

note left of KP
  **Alur utama (lanjutan)**
  6. Kaprodi membuka Form Persetujuan Bobot,
  memilih pemetaan, lalu menekan Setujui.
end note
KP -> FP : 13. pilih pemetaan; tekan Setujui

note left of KP
  7. Sistem memastikan pemetaan
  belum Approved.
end note
FP -> M : 14. cek_belum_disetujui()
M --> FP : belum disetujui: ya/tidak

alt belum Approved
  note left of KP
    8. Sistem mengubah status pemetaan menjadi
    Approved dan mencatat penyetujunya,
    lalu menyimpannya.
  end note
  FP -> M : 15. setujui(penyetuju)
  note right of M
    Status menjadi Approved;
    penyetuju dicatat.
  end note
  FP -> M : 16. simpan()
  M --> FP : tersimpan: ya/tidak
  alt tersimpan
    note left of KP
      9. Sistem menampilkan Daftar Bobot CPL
      beserta konfirmasi.
    end note
    FP -> D : 17. tampilkan(pemetaan)
    D -> KP : 18. tampilkan konfirmasi
  else gagal simpan
    note left of KP
      **Alur alternatif**
      A4. Penyimpanan gagal (langkah 8): form
      ditampilkan ulang dengan pesan galat.
    end note
    FP -> KP : 19. tampilkan ulang form\ndengan pesan galat
  end
else sudah Approved
  note left of KP
    A5. Pemetaan sudah Approved (langkah 7):
    form ditampilkan ulang dengan pesan galat.
  end note
  FP -> KP : 20. tampilkan ulang form\ndengan pesan galat
end
@enduml
```

---

## Bagian 9 — Hasil quality gate

| Butir | Hasil | Catatan |
|---|---|---|
| A. Kebenaran sumber | lolos | Use case, robustness, dan kebutuhan sesuai bagian 1; lingkup dinyatakan |
| B. Kebenaran objek | lolos | 7 lifeline, satu per aktor dan per kelas; CourseCplMap satu lifeline untuk dua peran; tanpa control class |
| C. Kebenaran operasi | lolos | Kelima control robustness terealisasi (bagian 5); semua operasi ditandai sebagai rancangan |
| D. Kebenaran alur | lolos | Pesan berhasil (9–10, 17–18) hanya setelah `simpan()` mengembalikan tersimpan; persetujuan hanya setelah status dipastikan belum Approved |
| E. Kebenaran UML | lolos | Arah panah, return, pesan ke diri sendiri, dan fragmen bersarang benar |
| F. Konsistensi lintas diagram | lolos dengan catatan | Sesuai robustness UC-04 versi 2; `02-spesifikasi` perlu diperbarui |
| G. Dasar domain | lolos dengan catatan | Semua aturan berlabel; S-02 dan S-07 tidak digambar sebagai rancangan; R-12, R-13, R-15 hanya bersumber [I] |

**Vonis: PASS WITH DOCUMENTED ASSUMPTIONS**

Asumsi yang harus dikonfirmasi sebelum menjadi PASS:

1. R-12, bobot harus lebih dari nol.
2. R-13, satu pasangan mata kuliah dan CPL hanya sekali per versi.
3. R-15, pemetaan yang sudah Approved tidak diubah.
4. Pencatatan pengusul dan penyetuju (S-02).
5. Tiga pertanyaan terbuka di bagian 7 butir 10.
