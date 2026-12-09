# Brief: sequence diagram UC-02 — Kelola mata kuliah kurikulum

Versi 2 · 20 November 2026 · disusun menurut `../MASTER-CONTEXT-SEQUENCE.md` (v2). Versi lama disimpan di `README-v1.md` dan tidak dipakai lagi.

Bagian 1–7 dan 9 adalah hasil analisis. **Agen ilustrator cukup mengikuti bagian 8.** Jangan menambah, menghapus, atau mengganti nama apa pun; kalau ada yang tidak jelas, kembalikan ke agen analisis.

---

## Bagian 1 — Identitas diagram

| Butir | Isi |
|---|---|
| Use case | UC-02 Kelola mata kuliah kurikulum, dua langkah: **daftarkan mata kuliah** dan **tempatkan mata kuliah pada kurikulum** |
| Aktor | Kaprodi |
| Kebutuhan | K-02 Mendaftarkan mata kuliah (langkah 1), K-03 Memetakan mata kuliah ke kurikulum (langkah 2) |
| Robustness sumber | Robustness diagram 2 (`../brief-robustness-UC02/README.md`); gambar langkah 2 di `referensi-robustness-2-langkah2.png` |
| Hasil yang diharapkan | Satu mata kuliah baru tersimpan, lalu mata kuliah itu tersimpan sebagai bagian kurikulum pada semester tertentu. Kaprodi melihat hasil masing-masing di halaman daftarnya. |
| Prasyarat | Kaprodi sudah masuk ke sistem dan berwenang atas program studinya. Program studi sudah terdaftar. Kurikulum tujuan sudah ada (UC-01). |
| Di luar lingkup | Mengubah atau menghapus mata kuliah dan penempatan. Spesifikasi UC-02 hanya memuat penambahan. |

## Bagian 2 — Dasar domain

**Istilah** (glosarium master context 5.1): program studi, mata kuliah, penempatan mata kuliah, kurikulum, anggaran poin.

**Aturan bisnis yang dijalankan**

| ID | Aturan | Sumber | Status |
|---|---|---|---|
| R-05 | Mata kuliah dimiliki satu program studi | [B] [I] | pasti |
| R-06 | Kode mata kuliah tidak boleh kembar dalam satu program studi | [I] | **perlu konfirmasi** |
| R-07 | SKS mata kuliah menentukan pembagian anggaran poin | [P] [B] | pasti. Tidak dijalankan di diagram ini, tetapi menjadi alasan SKS wajib diisi. |
| R-08 | Satu mata kuliah ditempatkan paling banyak sekali dalam satu kurikulum, pada semester tertentu | [B] [I] | penempatan pada semester pasti; "paling banyak sekali" **perlu konfirmasi** |
| — | Program studi, kode, nama, dan SKS wajib diisi; kurikulum, mata kuliah, dan semester wajib diisi | [I] | pasti |

**Selisih implementasi yang menyangkut use case ini** (tidak digambar sebagai rancangan)

| ID | Di `obe-django` | Di rancangan |
|---|---|---|
| S-01 | Kedua form hanya ada di Django Admin dan hanya bisa dibuka superuser | Kaprodi punya Form Mata Kuliah dan Form Penempatan Mata Kuliah sendiri |
| S-UC02-a | Program studi, kurikulum, dan mata kuliah diisi lewat kolom ID | Kaprodi memilih dari daftar |
| S-UC02-b | Bila penyimpanan gagal, Django menampilkan halaman galat umum | Form ditampilkan ulang dengan pesan galat |

## Bagian 3 — Daftar lifeline

| ID | Nama | Jenis | Tanggung jawab | Justifikasi |
|---|---|---|---|---|
| L1 | Kaprodi | Aktor | Mengisi data mata kuliah dan penempatan, menerima hasilnya | Aktor UC-02. Satu lifeline walau di robustness digambar dua kali. |
| L2 | Form Mata Kuliah | Boundary | Menerima isian mata kuliah, memeriksa kelengkapan isian, meneruskan permintaan ke entity, menampilkan galat | Boundary masukan langkah 1 di robustness 2 |
| L3 | Form Penempatan Mata Kuliah | Boundary | Menerima isian penempatan, memeriksa kelengkapan isian, meneruskan permintaan ke entity, menampilkan galat | Boundary masukan langkah 2 di robustness 2 |
| L4 | Program | Entity | Menjawab apakah program studi terdaftar | Entity yang dibaca control Validasi isian mata kuliah |
| L5 | Course | Entity | Memeriksa keunikan kode, membuat dan menyimpan mata kuliah baru (langkah 1); menjawab apakah mata kuliah ada (langkah 2) | Entity di kedua langkah robustness 2. Satu lifeline walau di robustness digambar dua kali. |
| L6 | Curriculum | Entity | Menjawab apakah kurikulum ada | Entity yang dibaca control Validasi isian penempatan |
| L7 | CurriculumCourse | Entity | Memeriksa keunikan penempatan, membuat dan menyimpan penempatan baru | Entity yang dibaca dan ditulis di langkah 2 robustness 2 |
| L8 | Daftar Mata Kuliah | Boundary | Menampilkan mata kuliah yang baru tersimpan beserta konfirmasi | Boundary keluaran langkah 1 |
| L9 | Daftar Mata Kuliah Kurikulum | Boundary | Menampilkan penempatan yang baru tersimpan beserta konfirmasi | Boundary keluaran langkah 2 |

**Tanpa control class.** Sama dengan UC-01: pemeriksaan isian milik form, pemeriksaan dan penyimpanan data milik entity. Tidak ada tindakan yang mengoordinasikan beberapa objek sekaligus.

## Bagian 4 — Daftar pesan

Pesan bernomor adalah pemanggilan. Baris bertanda "—" di kolom No. adalah return message (KV-6), digambar karena hasilnya menentukan guard.

**Langkah 1 — Daftarkan mata kuliah**

| No. | Dari | Ke | Operasi | Parameter | Jenis | Kondisi | Aturan |
|---|---|---|---|---|---|---|---|
| 1 | Kaprodi | Form Mata Kuliah | isi formulir, tekan Simpan | program, kode, nama, SKS | aksi aktor | — | — |
| 2 | Form Mata Kuliah | Form Mata Kuliah | `validasi_isian()` | — | ke diri sendiri | — | kelengkapan isian [I] |
| 3 | Form Mata Kuliah | Program | `cek_terdaftar(program) {kelas}` | program | sinkron, tingkat kelas | — | R-05 |
| — | Program | Form Mata Kuliah | `terdaftar: ya/tidak` | — | return | — | — |
| 4 | Form Mata Kuliah | Course | `cek_kode_unik(program, kode) {kelas}` | program, kode | sinkron, tingkat kelas | — | R-06 |
| — | Course | Form Mata Kuliah | `unik: ya/tidak` | — | return | — | — |
| 5 | Form Mata Kuliah | Course | `«create» buat(program, kode, nama, sks)` | empat parameter | pembuatan objek | isian valid | R-05, R-07 |
| 6 | Form Mata Kuliah | Course | `simpan()` | — | sinkron | isian valid | KV-1 |
| — | Course | Form Mata Kuliah | `tersimpan: ya/tidak` | — | return | isian valid | — |
| 7 | Form Mata Kuliah | Daftar Mata Kuliah | `tampilkan(mata_kuliah)` | mata kuliah baru | sinkron | tersimpan | — |
| 8 | Daftar Mata Kuliah | Kaprodi | tampilkan konfirmasi | — | sinkron | tersimpan | — |
| 9 | Form Mata Kuliah | Kaprodi | tampilkan ulang form dengan pesan galat | — | sinkron | gagal simpan | KV-8 |
| 10 | Form Mata Kuliah | Kaprodi | tampilkan ulang form dengan pesan galat | — | sinkron | isian tidak valid | KV-8 |

**Langkah 2 — Tempatkan mata kuliah pada kurikulum**

| No. | Dari | Ke | Operasi | Parameter | Jenis | Kondisi | Aturan |
|---|---|---|---|---|---|---|---|
| 11 | Kaprodi | Form Penempatan Mata Kuliah | pilih kurikulum dan mata kuliah, isi semester, tekan Simpan | kurikulum, mata kuliah, semester | aksi aktor | — | — |
| 12 | Form Penempatan Mata Kuliah | Form Penempatan Mata Kuliah | `validasi_isian()` | — | ke diri sendiri | — | kelengkapan isian [I] |
| 13 | Form Penempatan Mata Kuliah | Curriculum | `cek_ada(kurikulum) {kelas}` | kurikulum | sinkron, tingkat kelas | — | R-08 |
| — | Curriculum | Form Penempatan Mata Kuliah | `ada: ya/tidak` | — | return | — | — |
| 14 | Form Penempatan Mata Kuliah | Course | `cek_ada(mata_kuliah) {kelas}` | mata kuliah | sinkron, tingkat kelas | — | R-08 |
| — | Course | Form Penempatan Mata Kuliah | `ada: ya/tidak` | — | return | — | — |
| 15 | Form Penempatan Mata Kuliah | CurriculumCourse | `cek_penempatan_unik(kurikulum, mata_kuliah) {kelas}` | kurikulum, mata kuliah | sinkron, tingkat kelas | — | R-08 |
| — | CurriculumCourse | Form Penempatan Mata Kuliah | `unik: ya/tidak` | — | return | — | — |
| 16 | Form Penempatan Mata Kuliah | CurriculumCourse | `«create» buat(kurikulum, mata_kuliah, semester)` | tiga parameter | pembuatan objek | isian valid | R-08 |
| 17 | Form Penempatan Mata Kuliah | CurriculumCourse | `simpan()` | — | sinkron | isian valid | KV-1 |
| — | CurriculumCourse | Form Penempatan Mata Kuliah | `tersimpan: ya/tidak` | — | return | isian valid | — |
| 18 | Form Penempatan Mata Kuliah | Daftar Mata Kuliah Kurikulum | `tampilkan(penempatan)` | penempatan baru | sinkron | tersimpan | — |
| 19 | Daftar Mata Kuliah Kurikulum | Kaprodi | tampilkan konfirmasi | — | sinkron | tersimpan | — |
| 20 | Form Penempatan Mata Kuliah | Kaprodi | tampilkan ulang form dengan pesan galat | — | sinkron | gagal simpan | KV-8 |
| 21 | Form Penempatan Mata Kuliah | Kaprodi | tampilkan ulang form dengan pesan galat | — | sinkron | isian tidak valid | KV-8 |

## Bagian 5 — Pemetaan robustness ke sequence

| Control robustness | Realisasi operasi | Pemilik | Alasan desain |
|---|---|---|---|
| Validasi isian mata kuliah | 2 `validasi_isian()` | Form Mata Kuliah | Kelengkapan dan tipe isian adalah urusan antarmuka (KV-5) |
| Validasi isian mata kuliah | 3 `cek_terdaftar(program) {kelas}` | Program | Pertanyaan tentang data program studi dijawab oleh Program. Sama dengan UC-01. |
| Periksa aturan mata kuliah | 4 `cek_kode_unik(program, kode) {kelas}` | Course | Keunikan kode adalah aturan bisnis mata kuliah (R-06). Tingkat kelas karena membandingkan dengan semua mata kuliah program studi itu (KV-3). |
| Simpan mata kuliah | 5 `«create» buat(…)`, 6 `simpan()` | Course | Mata kuliah membentuk dan menyimpan dirinya sendiri (KV-4, KV-1) |
| Simpan mata kuliah | 7 `tampilkan(mata_kuliah)` | Daftar Mata Kuliah | Sambungan "berhasil" di robustness menjadi perpindahan ke halaman daftar |
| Validasi isian penempatan | 12 `validasi_isian()` | Form Penempatan Mata Kuliah | Kelengkapan dan tipe isian (KV-5) |
| Validasi isian penempatan | 13 `cek_ada(kurikulum) {kelas}` | Curriculum | Keberadaan kurikulum dijawab oleh Curriculum |
| Validasi isian penempatan | 14 `cek_ada(mata_kuliah) {kelas}` | Course | Keberadaan mata kuliah dijawab oleh Course |
| Periksa aturan penempatan | 15 `cek_penempatan_unik(kurikulum, mata_kuliah) {kelas}` | CurriculumCourse | Aturan "paling banyak sekali per kurikulum" milik penempatan (R-08). Tingkat kelas karena membandingkan dengan semua penempatan (KV-3). |
| Simpan penempatan | 16 `«create» buat(…)`, 17 `simpan()` | CurriculumCourse | Penempatan membentuk dan menyimpan dirinya sendiri (KV-4, KV-1) |
| Simpan penempatan | 18 `tampilkan(penempatan)` | Daftar Mata Kuliah Kurikulum | Sambungan "berhasil" di robustness menjadi perpindahan ke halaman daftar |

Keenam control robustness terealisasi; tidak ada control yang hilang.

## Bagian 6 — Keterlacakan

| Langkah use case | Pesan | Kebutuhan | Aturan dan sumbernya | Implementasi di `obe-django` (pelengkap) |
|---|---|---|---|---|
| 1 | 1 | K-02 | — | Halaman tambah `course` di Django Admin; hanya superuser (S-01); program diisi lewat kolom ID (S-UC02-a) |
| 2 | 2–3 | K-02 | kelengkapan isian [I]; R-05 [B] [I] | `DomainForm.is_valid()` dan `clean()` (`obe/admin.py`, `class DomainForm`), termasuk pencarian kolom relasi `program` |
| 3 | 4 | K-02 | R-06 [I] | `validate_unique()` di dalam `is_valid()`; `unique_together = (program, code)` (`obe/models.py`, `class Course`) |
| 4 | 5–6 | K-02 | R-05, R-07 | `DomainAdmin.save_model()`: `full_clean()` lalu `save()`, di dalam `transaction.atomic` |
| 5 | 7–8 | K-02 | — | `response_add()`: arahkan ke halaman daftar dengan pesan berhasil |
| A1 | 9 | K-02 | — | Belum ada; galat simpan menghasilkan halaman galat umum (S-UC02-b) |
| A2, A3 | 10 | K-02 | R-05, R-06 | Form ditampilkan ulang dengan pesan galat bawaan Django Admin |
| 6 | 11 | K-03 | — | Halaman tambah `curriculum_course` di Django Admin; kurikulum dan mata kuliah diisi lewat kolom ID (S-UC02-a) |
| 7 | 12–14 | K-03 | kelengkapan isian [I] | `is_valid()`, termasuk pencarian kolom relasi `curriculum` dan `course` |
| 8 | 15 | K-03 | R-08 [I] | `validate_unique()`; `unique_together = (curriculum, course)` (`obe/models.py`, `class CurriculumCourse`) |
| 9 | 16–17 | K-03 | R-08 | `save_model()`: `full_clean()` lalu `save()` |
| 10 | 18–19 | K-03 | — | `response_add()` |
| A4 | 20 | K-03 | — | Belum ada (S-UC02-b) |
| A5, A6 | 21 | K-03 | R-08 | Form ditampilkan ulang dengan pesan galat bawaan Django Admin |

## Bagian 7 — Catatan desain

1. **Satu diagram, dua langkah.** UC-02 adalah satu use case, jadi digambar sebagai satu sequence dengan dua pemisah langkah. Langkah 2 dimulai oleh Kaprodi (pesan 11), bukan oleh Daftar Mata Kuliah.
2. **Operasi rancangan.** Semua operasi di bagian 4 adalah rancangan untuk `obeliks-v2` dan **belum ada di kode**. Untuk class diagram:
   - Form Mata Kuliah: `validasi_isian()`
   - Form Penempatan Mata Kuliah: `validasi_isian()`
   - Program: `cek_terdaftar(program)` `{static}` (sudah tercatat dari UC-01)
   - Course: `cek_kode_unik(program, kode)` `{static}`, `cek_ada(mata_kuliah)` `{static}`, `buat(program, kode, nama, sks)` «create», `simpan()`
   - Curriculum: `cek_ada(kurikulum)` `{static}` (ditambahkan ke operasi dari UC-01)
   - CurriculumCourse: `cek_penempatan_unik(kurikulum, mata_kuliah)` `{static}`, `buat(kurikulum, mata_kuliah, semester)` «create», `simpan()`
   - Daftar Mata Kuliah: `tampilkan(mata_kuliah)`
   - Daftar Mata Kuliah Kurikulum: `tampilkan(penempatan)`
3. **Penyederhanaan yang dipakai.**
   - KV-4: lifeline Course dan CurriculumCourse digambar sejak atas walaupun objek barunya dibuat di pesan 5 dan 16.
   - Pemeriksaan sebenarnya berhenti pada kegagalan pertama. Di diagram, pemeriksaan tiap langkah digabung menjadi satu `alt` dengan guard gabungan, sama dengan UC-01.
4. **Lifeline Course dipakai di dua peran.** Di langkah 1 ia menerima mata kuliah baru; di langkah 2 ia hanya menjawab apakah mata kuliah ada. Tetap satu lifeline karena satu kelas.
5. **Pesan 7 dan 18 berjalan dari boundary ke boundary**, dengan alasan yang sama seperti pesan 7 di UC-01.
6. **Teks use case di margin** adalah versi yang diperhalus dari `02-spesifikasi-use-case.md`, yang hanya berisi dua kalimat. `02-spesifikasi` perlu diperbarui agar sama.
7. **Asumsi yang perlu konfirmasi:**
   - R-06, kode mata kuliah unik dalam satu program studi. Hanya bersumber dari implementasi.
   - R-08, satu mata kuliah paling banyak sekali dalam satu kurikulum. Bagian "paling banyak sekali" hanya bersumber dari implementasi.
8. **Pertanyaan terbuka** (tidak dimasukkan ke diagram):
   - Apakah mata kuliah yang ditempatkan harus milik program studi yang sama dengan kurikulumnya? Dokumen dan implementasi sama-sama tidak memeriksanya.
   - Apakah mata kuliah boleh ditempatkan pada kurikulum yang sudah aktif? R-03 melarang mengubah kurikulum aktif, tetapi implementasi tetap menerima penempatan baru. Masalahnya sama dengan S-06 untuk CPL.
   - Apakah SKS harus lebih dari nol dan semester dibatasi (misalnya 1–8)? Tidak ada di dokumen maupun implementasi.

---

## Bagian 8 — Instruksi penggambaran

### 8.1 Hasil yang diminta

- Satu diagram, kanvas putih, kira-kira **2200 × 2110 px** (potret).
- Ekspor **PNG** dengan nama `04-sequence-UC02.png`, dan simpan file sumbernya dengan nama yang sama.
- Simpan di `obe-django/docs/iconix/`.

### 8.2 Notasi

Sama dengan sequence UC-01 (`../brief-sequence-UC01/README.md` bagian 8.2), ditambah pemisah langkah.

| Elemen | Bentuk |
|---|---|
| Kepala lifeline | Simbol robustness: aktor (stick figure), boundary (⊢○), entity (○ dengan garis mendatar di bawah). Nama di bawah simbol, Arial/Helvetica 12 px tebal. **Tanpa baris kedua.** Lingkaran entity sekitar 110 × 80 px supaya "CurriculumCourse" muat. |
| Lifeline | Garis tegak putus-putus |
| Pesan sinkron | Garis utuh, kepala panah segitiga terisi |
| Pesan pembuatan objek (pesan 5 dan 16) | Garis utuh, kepala panah terisi, label diawali `«create»` |
| Return message | Garis putus-putus, kepala panah terbuka (bentuk V) |
| Pesan ke diri sendiri (pesan 2 dan 12) | Keluar ke kanan sekitar 40 px, turun sekitar 30 px, kembali ke lifeline yang sama |
| Fragmen `alt` | Persegi panjang dengan label `alt` di kotak kecil bersudut terpotong di pojok kiri atas. Bagian-bagian dipisah garis putus-putus mendatar; syarat dalam kurung siku di pojok kiri atas tiap bagian. |
| Pemisah langkah | Dua garis mendatar rapat (jarak 4 px) selebar semua lifeline, dengan kotak label di tengahnya berisi judul langkah, 12 px tebal |

Gaya: hitam putih, garis 1,5 px, tanpa isi warna, tanpa bayangan, tanpa activation bar. Label pesan Arial/Helvetica 11 px, di atas garis, dengan latar putih. Nomor pesan ditulis di depan label, contoh `4. cek_kode_unik(program, kode) {kelas}`. Return message tidak bernomor.

### 8.3 Lifeline (9 objek, kiri ke kanan)

| ID | Simbol | Nama | x |
|---|---|---|---|
| L1 | Aktor | Kaprodi | 480 |
| L2 | Boundary | Form Mata Kuliah | 680 |
| L3 | Boundary | Form Penempatan ↵ Mata Kuliah | 880 |
| L4 | Entity | Program | 1080 |
| L5 | Entity | Course | 1280 |
| L6 | Entity | Curriculum | 1480 |
| L7 | Entity | CurriculumCourse | 1680 |
| L8 | Boundary | Daftar Mata Kuliah | 1880 |
| L9 | Boundary | Daftar Mata Kuliah ↵ Kurikulum | 2080 |

Kepala lifeline sejajar di y ≈ 110. Lifeline berakhir di y ≈ 2060.

### 8.4 Teks use case di margin kiri

Kolom x = 30 sampai 400, Arial/Helvetica 11 px, rata kiri. Judul "Alur utama", "Alur alternatif", dan "Alur utama (lanjutan)" dicetak tebal.

| Teks (tulis persis) | Sejajar dengan pesan |
|---|---|
| **Alur utama** | di atas teks nomor 1 |
| 1. Kaprodi membuka Form Mata Kuliah, mengisi program studi, kode, nama, dan SKS, lalu menekan Simpan. | 1 |
| 2. Sistem memeriksa kelengkapan isian dan memastikan program studi terdaftar. | 2–3 |
| 3. Sistem memeriksa bahwa kode mata kuliah belum dipakai di program studi itu. | 4 |
| 4. Sistem membuat mata kuliah baru, lalu menyimpannya. | 5–6 |
| 5. Sistem menampilkan Daftar Mata Kuliah beserta konfirmasi. | 7–8 |
| **Alur alternatif** | di atas teks A1 |
| A1. Penyimpanan gagal (langkah 4): form ditampilkan ulang dengan pesan galat. | 9 |
| A2. Isian tidak lengkap atau program studi tidak terdaftar (langkah 2): form ditampilkan ulang dengan pesan galat. | 10 |
| A3. Kode mata kuliah sudah dipakai (langkah 3): form ditampilkan ulang dengan pesan galat. | 10, di bawah A2 |
| **Alur utama (lanjutan)** | di atas teks nomor 6 |
| 6. Kaprodi membuka Form Penempatan Mata Kuliah, memilih kurikulum dan mata kuliah, mengisi semester, lalu menekan Simpan. | 11 |
| 7. Sistem memeriksa kelengkapan isian dan memastikan kurikulum dan mata kuliah ada. | 12–14 |
| 8. Sistem memeriksa bahwa mata kuliah belum ditempatkan di kurikulum itu. | 15 |
| 9. Sistem membuat penempatan baru, lalu menyimpannya. | 16–17 |
| 10. Sistem menampilkan Daftar Mata Kuliah Kurikulum beserta konfirmasi. | 18–19 |
| **Alur alternatif** | di atas teks A4 |
| A4. Penyimpanan gagal (langkah 9): form ditampilkan ulang dengan pesan galat. | 20 |
| A5. Isian tidak lengkap, atau kurikulum atau mata kuliah tidak ada (langkah 7): form ditampilkan ulang dengan pesan galat. | 21 |
| A6. Mata kuliah sudah ditempatkan di kurikulum itu (langkah 8): form ditampilkan ulang dengan pesan galat. | 21, di bawah A5 |

### 8.5 Pesan (urut dari atas ke bawah)

Tanda `↵` berarti pindah baris. Nilai y perkiraan; jarak antarpesan boleh disesuaikan asal urutannya sama.

**Pemisah "Langkah 1 — Daftarkan mata kuliah" di y ≈ 170**

| # | Dari | Ke | Jenis | Label (tulis persis) | y |
|---|---|---|---|---|---|
| 1 | Kaprodi | Form Mata Kuliah | sinkron | 1. isi program studi, kode, nama, ↵ SKS; tekan Simpan | 220 |
| 2 | Form Mata Kuliah | Form Mata Kuliah | ke diri sendiri | 2. validasi_isian() | 275 |
| 3 | Form Mata Kuliah | Program | sinkron | 3. cek_terdaftar(program) {kelas} | 340 |
| — | Program | Form Mata Kuliah | return | terdaftar: ya/tidak | 380 |
| 4 | Form Mata Kuliah | Course | sinkron | 4. cek_kode_unik(program, kode) {kelas} | 440 |
| — | Course | Form Mata Kuliah | return | unik: ya/tidak | 480 |
| 5 | Form Mata Kuliah | Course | pembuatan objek | 5. «create» buat(program, kode, nama, sks) | 560 |
| 6 | Form Mata Kuliah | Course | sinkron | 6. simpan() | 620 |
| — | Course | Form Mata Kuliah | return | tersimpan: ya/tidak | 660 |
| 7 | Form Mata Kuliah | Daftar Mata Kuliah | sinkron | 7. tampilkan(mata_kuliah) | 740 |
| 8 | Daftar Mata Kuliah | Kaprodi | sinkron | 8. tampilkan konfirmasi | 795 |
| 9 | Form Mata Kuliah | Kaprodi | sinkron | 9. tampilkan ulang form ↵ dengan pesan galat | 875 |
| 10 | Form Mata Kuliah | Kaprodi | sinkron | 10. tampilkan ulang form ↵ dengan pesan galat | 980 |

**Pemisah "Langkah 2 — Tempatkan mata kuliah pada kurikulum" di y ≈ 1080**

| # | Dari | Ke | Jenis | Label (tulis persis) | y |
|---|---|---|---|---|---|
| 11 | Kaprodi | Form Penempatan Mata Kuliah | sinkron | 11. pilih kurikulum dan mata kuliah, ↵ isi semester; tekan Simpan | 1130 |
| 12 | Form Penempatan Mata Kuliah | Form Penempatan Mata Kuliah | ke diri sendiri | 12. validasi_isian() | 1185 |
| 13 | Form Penempatan Mata Kuliah | Curriculum | sinkron | 13. cek_ada(kurikulum) {kelas} | 1250 |
| — | Curriculum | Form Penempatan Mata Kuliah | return | ada: ya/tidak | 1290 |
| 14 | Form Penempatan Mata Kuliah | Course | sinkron | 14. cek_ada(mata_kuliah) {kelas} | 1350 |
| — | Course | Form Penempatan Mata Kuliah | return | ada: ya/tidak | 1390 |
| 15 | Form Penempatan Mata Kuliah | CurriculumCourse | sinkron | 15. cek_penempatan_unik(kurikulum, mata_kuliah) {kelas} | 1450 |
| — | CurriculumCourse | Form Penempatan Mata Kuliah | return | unik: ya/tidak | 1490 |
| 16 | Form Penempatan Mata Kuliah | CurriculumCourse | pembuatan objek | 16. «create» buat(kurikulum, mata_kuliah, semester) | 1570 |
| 17 | Form Penempatan Mata Kuliah | CurriculumCourse | sinkron | 17. simpan() | 1630 |
| — | CurriculumCourse | Form Penempatan Mata Kuliah | return | tersimpan: ya/tidak | 1670 |
| 18 | Form Penempatan Mata Kuliah | Daftar Mata Kuliah Kurikulum | sinkron | 18. tampilkan(penempatan) | 1750 |
| 19 | Daftar Mata Kuliah Kurikulum | Kaprodi | sinkron | 19. tampilkan konfirmasi | 1805 |
| 20 | Form Penempatan Mata Kuliah | Kaprodi | sinkron | 20. tampilkan ulang form ↵ dengan pesan galat | 1885 |
| 21 | Form Penempatan Mata Kuliah | Kaprodi | sinkron | 21. tampilkan ulang form ↵ dengan pesan galat | 1990 |

Banyak pesan melintasi lifeline lain di antaranya (misalnya 4, 8, 14, 15, 19). Itu benar; jangan dibelokkan.

### 8.6 Fragmen (empat `alt`, dua pasang bersarang)

**Langkah 1, `alt` luar**
- Bingkai y ≈ 515 sampai y ≈ 1015, x ≈ 440 sampai x ≈ 2160.
- Bagian atas (pesan 5 sampai 9), syarat: `[isian lengkap, program terdaftar, dan kode belum dipakai]`
- Garis pemisah putus-putus di y ≈ 935.
- Bagian bawah (pesan 10), syarat: `[isian tidak lengkap, program tidak terdaftar, atau kode sudah dipakai]`

**Langkah 1, `alt` dalam**, di dalam bagian atas `alt` luar
- Bingkai y ≈ 690 sampai y ≈ 905, x ≈ 460 sampai x ≈ 2140.
- Bagian atas (pesan 7–8), syarat: `[tersimpan]`
- Garis pemisah putus-putus di y ≈ 830.
- Bagian bawah (pesan 9), syarat: `[gagal simpan]`

**Langkah 2, `alt` luar**
- Bingkai y ≈ 1525 sampai y ≈ 2025, x ≈ 440 sampai x ≈ 2160.
- Bagian atas (pesan 16 sampai 20), syarat: `[isian lengkap, kurikulum dan mata kuliah ada, dan mata kuliah belum ditempatkan]`
- Garis pemisah putus-putus di y ≈ 1945.
- Bagian bawah (pesan 21), syarat: `[isian tidak lengkap, kurikulum atau mata kuliah tidak ada, atau mata kuliah sudah ditempatkan]`

**Langkah 2, `alt` dalam**, di dalam bagian atas `alt` luar langkah 2
- Bingkai y ≈ 1700 sampai y ≈ 1915, x ≈ 460 sampai x ≈ 2140.
- Bagian atas (pesan 18–19), syarat: `[tersimpan]`
- Garis pemisah putus-putus di y ≈ 1840.
- Bagian bawah (pesan 20), syarat: `[gagal simpan]`

### 8.7 Catatan

Tidak ada catatan di diagram ini.

### 8.8 Larangan

1. **Tepat 9 lifeline.** Jangan menambah lifeline "Admin", "DomainForm", "Controller", "Sistem", "Database", "Server", atau "Validator".
2. **Jangan menulis keterangan teknologi di bawah nama lifeline**, seperti `(DomainForm)` atau `(halaman daftar)`.
3. **Jangan menggambar Kaprodi atau Course dua kali.**
4. **Tulis nama operasi persis**, termasuk akhiran `{kelas}` dan awalan `«create»`.
5. **Jangan memakai nama method Django** seperti `is_valid()`, `clean()`, `full_clean()`, `validate_unique()`, `get()`, `save()`, atau `save_model()`.
6. **Kaprodi hanya bertukar pesan dengan boundary**, yaitu pesan 1, 8, 9, 10, 11, 19, 20, dan 21.
7. **Jangan menambah pesan dari Daftar Mata Kuliah ke Form Penempatan Mata Kuliah.** Langkah 2 dimulai oleh Kaprodi (pesan 11).
8. **Jangan menambah aturan** seperti "SKS > 0", "semester 1–8", atau "mata kuliah harus dari program studi yang sama". Itu masih pertanyaan terbuka.
9. **Jangan menambah langkah login atau cek hak akses.**
10. **Jangan mengarang kalimat pesan galat.** Pakai "tampilkan ulang form dengan pesan galat".
11. **Jangan menambah return message selain tujuh yang ada di bagian 8.5.**
12. **Jangan memberi warna** dan jangan memberi judul besar di kanvas. Cukup dua pemisah langkah.

### 8.9 Cek sebelum menyerahkan

- [ ] 9 lifeline: 1 aktor, 4 boundary, 4 entity, urutan kiri ke kanan sesuai 8.3, tanpa baris kedua di bawah nama.
- [ ] 21 pesan bernomor 1–21 dan 7 return message tanpa nomor, urut dari atas ke bawah.
- [ ] Pesan 2 dan 12 berupa pesan ke diri sendiri.
- [ ] Pesan 5 dan 16 berlabel `«create»`; pesan 3, 4, 13, 14, dan 15 berakhiran `{kelas}`.
- [ ] Return message bergaris putus-putus dengan kepala panah terbuka.
- [ ] 2 pemisah langkah dengan judul yang benar.
- [ ] 4 fragmen `alt`: di tiap langkah, yang dalam berada di bagian atas yang luar, masing-masing dengan dua syarat.
- [ ] Teks use case di margin kiri, sejajar dengan pesannya.
- [ ] "CurriculumCourse" terbaca utuh di dalam lingkarannya.
- [ ] Tidak ada nama kelas atau method Django di gambar.
- [ ] PNG terbaca jelas saat diperbesar 100%.

### 8.10 Referensi (PlantUML)

Kalau kamu memakai PlantUML, mulai dari kode ini. Teks use case ditaruh sebagai catatan di kiri Kaprodi. Kalau kamu memakai alat gambar lain, pakai kode ini hanya untuk mengecek urutan pesan.

```plantuml
@startuml 04-sequence-UC02
' Sequence diagram -- ICONIX langkah 3
' Use case: UC-02 Kelola mata kuliah kurikulum (K-02 + K-03)
' Rancangan untuk obeliks-v2, mengikuti MASTER-CONTEXT-SEQUENCE v2
skinparam shadowing false
skinparam monochrome true
hide footbox

actor "Kaprodi" as KP
boundary "Form Mata Kuliah" as FM
boundary "Form Penempatan\nMata Kuliah" as FP
entity "Program" as P
entity "Course" as CO
entity "Curriculum" as CU
entity "CurriculumCourse" as CC
boundary "Daftar Mata Kuliah" as DM
boundary "Daftar Mata Kuliah\nKurikulum" as DK

== Langkah 1 — Daftarkan mata kuliah ==

note left of KP
  **Alur utama**
  1. Kaprodi membuka Form Mata Kuliah,
  mengisi program studi, kode, nama, dan SKS,
  lalu menekan Simpan.
end note
KP -> FM : 1. isi program studi, kode, nama,\nSKS; tekan Simpan

note left of KP
  2. Sistem memeriksa kelengkapan isian
  dan memastikan program studi terdaftar.
end note
FM -> FM : 2. validasi_isian()
FM -> P : 3. cek_terdaftar(program) {kelas}
P --> FM : terdaftar: ya/tidak

note left of KP
  3. Sistem memeriksa bahwa kode mata kuliah
  belum dipakai di program studi itu.
end note
FM -> CO : 4. cek_kode_unik(program, kode) {kelas}
CO --> FM : unik: ya/tidak

alt isian lengkap, program terdaftar, dan kode belum dipakai
  note left of KP
    4. Sistem membuat mata kuliah baru,
    lalu menyimpannya.
  end note
  FM -> CO : 5. «create» buat(program, kode, nama, sks)
  FM -> CO : 6. simpan()
  CO --> FM : tersimpan: ya/tidak
  alt tersimpan
    note left of KP
      5. Sistem menampilkan Daftar Mata Kuliah
      beserta konfirmasi.
    end note
    FM -> DM : 7. tampilkan(mata_kuliah)
    DM -> KP : 8. tampilkan konfirmasi
  else gagal simpan
    note left of KP
      **Alur alternatif**
      A1. Penyimpanan gagal (langkah 4): form
      ditampilkan ulang dengan pesan galat.
    end note
    FM -> KP : 9. tampilkan ulang form\ndengan pesan galat
  end
else isian tidak lengkap, program tidak terdaftar, atau kode sudah dipakai
  note left of KP
    A2. Isian tidak lengkap atau program studi
    tidak terdaftar (langkah 2): form ditampilkan
    ulang dengan pesan galat.
    A3. Kode mata kuliah sudah dipakai (langkah 3):
    form ditampilkan ulang dengan pesan galat.
  end note
  FM -> KP : 10. tampilkan ulang form\ndengan pesan galat
end

== Langkah 2 — Tempatkan mata kuliah pada kurikulum ==

note left of KP
  **Alur utama (lanjutan)**
  6. Kaprodi membuka Form Penempatan Mata Kuliah,
  memilih kurikulum dan mata kuliah, mengisi
  semester, lalu menekan Simpan.
end note
KP -> FP : 11. pilih kurikulum dan mata kuliah,\nisi semester; tekan Simpan

note left of KP
  7. Sistem memeriksa kelengkapan isian dan
  memastikan kurikulum dan mata kuliah ada.
end note
FP -> FP : 12. validasi_isian()
FP -> CU : 13. cek_ada(kurikulum) {kelas}
CU --> FP : ada: ya/tidak
FP -> CO : 14. cek_ada(mata_kuliah) {kelas}
CO --> FP : ada: ya/tidak

note left of KP
  8. Sistem memeriksa bahwa mata kuliah belum
  ditempatkan di kurikulum itu.
end note
FP -> CC : 15. cek_penempatan_unik(kurikulum, mata_kuliah) {kelas}
CC --> FP : unik: ya/tidak

alt isian lengkap, kurikulum dan mata kuliah ada, dan mata kuliah belum ditempatkan
  note left of KP
    9. Sistem membuat penempatan baru,
    lalu menyimpannya.
  end note
  FP -> CC : 16. «create» buat(kurikulum, mata_kuliah, semester)
  FP -> CC : 17. simpan()
  CC --> FP : tersimpan: ya/tidak
  alt tersimpan
    note left of KP
      10. Sistem menampilkan Daftar Mata Kuliah
      Kurikulum beserta konfirmasi.
    end note
    FP -> DK : 18. tampilkan(penempatan)
    DK -> KP : 19. tampilkan konfirmasi
  else gagal simpan
    note left of KP
      **Alur alternatif**
      A4. Penyimpanan gagal (langkah 9): form
      ditampilkan ulang dengan pesan galat.
    end note
    FP -> KP : 20. tampilkan ulang form\ndengan pesan galat
  end
else isian tidak lengkap, kurikulum atau mata kuliah tidak ada, atau mata kuliah sudah ditempatkan
  note left of KP
    A5. Isian tidak lengkap, atau kurikulum atau
    mata kuliah tidak ada (langkah 7): form
    ditampilkan ulang dengan pesan galat.
    A6. Mata kuliah sudah ditempatkan di kurikulum
    itu (langkah 8): form ditampilkan ulang
    dengan pesan galat.
  end note
  FP -> KP : 21. tampilkan ulang form\ndengan pesan galat
end
@enduml
```

---

## Bagian 9 — Hasil quality gate

| Butir | Hasil | Catatan |
|---|---|---|
| A. Kebenaran sumber | lolos | Use case, robustness, dan kebutuhan sesuai bagian 1; lingkup dinyatakan |
| B. Kebenaran objek | lolos | 9 lifeline, satu per aktor dan per kelas; Course satu lifeline untuk dua peran; tanpa control class |
| C. Kebenaran operasi | lolos | Keenam control robustness terealisasi (bagian 5); semua operasi ditandai sebagai rancangan |
| D. Kebenaran alur | lolos | Pesan berhasil (7–8, 18–19) hanya setelah `simpan()` mengembalikan tersimpan; tiga alur gagal per langkah tercakup |
| E. Kebenaran UML | lolos | Arah panah, return, pesan ke diri sendiri, dan fragmen bersarang benar |
| F. Konsistensi lintas diagram | lolos dengan catatan | Teks margin lebih rinci dari `02-spesifikasi`; `cek_ada()` di Curriculum perlu ditambahkan ke daftar operasi UC-01 di class diagram |
| G. Dasar domain | lolos dengan catatan | Semua aturan berlabel; R-06 dan sebagian R-08 hanya bersumber [I] |

**Vonis: PASS WITH DOCUMENTED ASSUMPTIONS**

Asumsi yang harus dikonfirmasi sebelum menjadi PASS:

1. R-06, kode mata kuliah unik dalam satu program studi.
2. R-08, satu mata kuliah paling banyak sekali dalam satu kurikulum.
3. Tiga pertanyaan terbuka di bagian 7 butir 8.
