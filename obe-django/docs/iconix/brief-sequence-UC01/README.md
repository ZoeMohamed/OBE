# Brief: sequence diagram UC-01 — Tambah Kurikulum

Versi 2 · 19 November 2026 · disusun menurut `../MASTER-CONTEXT-SEQUENCE.md` (v2). Versi lama disimpan di `README-v1.md` dan tidak dipakai lagi.

Bagian 1–7 dan 9 adalah hasil analisis. **Agen ilustrator cukup mengikuti bagian 8.** Jangan menambah, menghapus, atau mengganti nama apa pun; kalau ada yang tidak jelas, kembalikan ke agen analisis.

---

## Bagian 1 — Identitas diagram

| Butir | Isi |
|---|---|
| Use case | UC-01 Kelola kurikulum, skenario **Tambah kurikulum** |
| Aktor | Kaprodi |
| Kebutuhan | K-01 Mengelola kurikulum |
| Robustness sumber | Robustness diagram 1, Tambah Kurikulum (`referensi-robustness-1.png`) |
| Hasil yang diharapkan | Satu kurikulum baru tersimpan dengan status belum aktif, dan Kaprodi melihatnya di Daftar Kurikulum |
| Prasyarat | Kaprodi sudah masuk ke sistem dan berwenang atas program studinya. Program studi sudah terdaftar. |
| Di luar lingkup | Langkah 3 UC-01, "Kaprodi mengaktifkan kurikulum". Robustness diagram 1 tidak memuatnya. Langkah itu sudah punya robustness tambahan sendiri (`../brief-robustness-UC01-aktivasi/`); sequence-nya dibuat terpisah. |

## Bagian 2 — Dasar domain

**Istilah** (glosarium master context 5.1): program studi, kurikulum, anggaran poin.

**Aturan bisnis yang dijalankan**

| ID | Aturan | Sumber | Status |
|---|---|---|---|
| R-01 | Kurikulum dimiliki satu program studi | [B] [I] | pasti |
| R-02 | Kombinasi program studi, kode, dan versi kurikulum tidak boleh kembar | [I] | **perlu konfirmasi** |
| R-04 | Anggaran poin baku 144, setara SKS minimum kelulusan | [P] [I] | pasti |
| — | Kurikulum baru berstatus belum aktif | [B] UC-01 langkah 2 | pasti |
| — | Kode, versi, dan anggaran poin wajib diisi | [I] | pasti untuk kode dan versi; anggaran poin punya nilai baku |

R-03 (kurikulum aktif tidak diubah) tidak dijalankan di sini. Aturan itu milik skenario aktivasi yang belum digambar.

**Selisih implementasi yang menyangkut use case ini** (tidak digambar sebagai rancangan)

| ID | Di `obe-django` | Di rancangan |
|---|---|---|
| S-01 | Form hanya ada di Django Admin dan hanya bisa dibuka superuser | Kaprodi punya Form Tambah Kurikulum sendiri |
| S-UC01-a | Kolom status diisi bebas oleh pengguna | Sistem menetapkan status awal belum aktif |
| S-UC01-b | Pemilik kurikulum dipilih manual lewat kolom ID | Pemilik diisi otomatis dari akun Kaprodi yang masuk |
| S-UC01-c | Bila penyimpanan gagal, Django menampilkan halaman galat umum | Form ditampilkan ulang dengan pesan galat |

## Bagian 3 — Daftar lifeline

| ID | Nama | Jenis | Tanggung jawab | Justifikasi |
|---|---|---|---|---|
| L1 | Kaprodi | Aktor | Mengisi data kurikulum dan menerima hasilnya | Aktor UC-01. Satu lifeline walau di robustness digambar dua kali. |
| L2 | Form Tambah Kurikulum | Boundary | Menerima isian, memeriksa kelengkapan isian, meneruskan permintaan ke entity, menampilkan galat | Boundary masukan di robustness 1 |
| L3 | Program | Entity | Menjawab apakah program studi terdaftar | Entity yang dibaca control Validasi isian di robustness 1 |
| L4 | Curriculum | Entity | Memeriksa keunikan kurikulum, membuat dan menyimpan kurikulum baru | Entity yang dibaca dan ditulis di robustness 1 |
| L5 | Daftar Kurikulum | Boundary | Menampilkan kurikulum yang baru tersimpan beserta konfirmasi | Boundary keluaran di robustness 1 |

**Tanpa control class.** Ketiga control robustness bisa dipegang objek yang sudah ada tanpa koordinasi lintas banyak objek: pemeriksaan isian milik form, pemeriksaan dan penyimpanan data milik entity. Control class terpisah tidak menambah tanggung jawab baru.

## Bagian 4 — Daftar pesan

Pesan bernomor adalah pemanggilan. Baris bertanda "—" di kolom No. adalah return message (KV-6), digambar karena hasilnya menentukan guard.

| No. | Dari | Ke | Operasi | Parameter | Jenis | Kondisi | Aturan |
|---|---|---|---|---|---|---|---|
| 1 | Kaprodi | Form Tambah Kurikulum | isi formulir, tekan Simpan | program, kode, versi, anggaran poin | aksi aktor | — | — |
| 2 | Form Tambah Kurikulum | Form Tambah Kurikulum | `validasi_isian()` | — | ke diri sendiri | — | kelengkapan isian [I] |
| 3 | Form Tambah Kurikulum | Program | `cek_terdaftar(program) {kelas}` | program | sinkron, tingkat kelas | — | R-01 |
| — | Program | Form Tambah Kurikulum | `terdaftar: ya/tidak` | — | return | — | — |
| 4 | Form Tambah Kurikulum | Curriculum | `cek_kode_unik(program, kode, versi) {kelas}` | program, kode, versi | sinkron, tingkat kelas | — | R-02 |
| — | Curriculum | Form Tambah Kurikulum | `unik: ya/tidak` | — | return | — | — |
| 5 | Form Tambah Kurikulum | Curriculum | `«create» buat(program, kode, versi, anggaran_poin, pemilik)` | lima parameter | pembuatan objek | isian valid | status awal belum aktif [B]; R-04 |
| 6 | Form Tambah Kurikulum | Curriculum | `simpan()` | — | sinkron | isian valid | KV-1 |
| — | Curriculum | Form Tambah Kurikulum | `tersimpan: ya/tidak` | — | return | isian valid | — |
| 7 | Form Tambah Kurikulum | Daftar Kurikulum | `tampilkan(kurikulum)` | kurikulum baru | sinkron | tersimpan | — |
| 8 | Daftar Kurikulum | Kaprodi | tampilkan konfirmasi | — | sinkron | tersimpan | — |
| 9 | Form Tambah Kurikulum | Kaprodi | tampilkan ulang form dengan pesan galat | — | sinkron | gagal simpan | KV-8 |
| 10 | Form Tambah Kurikulum | Kaprodi | tampilkan ulang form dengan pesan galat | — | sinkron | isian tidak valid | KV-8 |

`pemilik` diisi sistem dari akun Kaprodi yang sedang masuk, bukan diketik. `anggaran_poin` bernilai baku 144 bila Kaprodi tidak mengubahnya.

## Bagian 5 — Pemetaan robustness ke sequence

| Control robustness | Realisasi operasi | Pemilik | Alasan desain |
|---|---|---|---|
| Validasi isian | 2 `validasi_isian()` | Form Tambah Kurikulum | Kelengkapan dan tipe isian adalah urusan antarmuka (KV-5) |
| Validasi isian | 3 `cek_terdaftar(program) {kelas}` | Program | Pertanyaan tentang data program studi dijawab oleh Program. Tingkat kelas karena mencari di antara semua program studi (KV-3). |
| Periksa aturan model | 4 `cek_kode_unik(program, kode, versi) {kelas}` | Curriculum | Keunikan adalah aturan bisnis kurikulum (R-02). Tingkat kelas karena membandingkan dengan semua kurikulum yang ada (KV-3). |
| Simpan | 5 `«create» buat(…)` | Curriculum | Kurikulum membentuk dirinya sendiri, termasuk menetapkan status awal belum aktif (KV-4) |
| Simpan | 6 `simpan()` | Curriculum | Entity menyimpan dirinya sendiri (KV-1) |
| Simpan | 7 `tampilkan(kurikulum)` | Daftar Kurikulum | Sambungan "berhasil" ke Daftar Kurikulum di robustness 1 menjadi perpindahan ke halaman daftar |

Ketiga control robustness terealisasi; tidak ada control yang hilang.

## Bagian 6 — Keterlacakan

| Langkah use case | Pesan | Kebutuhan | Aturan dan sumbernya | Implementasi di `obe-django` (pelengkap) |
|---|---|---|---|---|
| 1 | 1 | K-01 | — | Halaman tambah Django Admin; hanya superuser (S-01) |
| 2 | 2 | K-01 | kelengkapan isian [I] | `DomainForm.is_valid()`, `clean()` (`obe/admin.py`, `class DomainForm`) |
| 2 | 3 | K-01 | R-01 [B] [I] | Validasi kolom relasi `program` di dalam `is_valid()` |
| 3 | 4 | K-01 | R-02 [I] | `validate_unique()` di dalam `is_valid()`; `unique_together = (program, code, version)` (`obe/models.py`, `class Curriculum`) |
| 4 | 5 | K-01 | status awal [B]; R-04 [P] [I] | Objek dibentuk dari isian form; status diisi pengguna (S-UC01-a); `total_points` baku 144 |
| 4 | 6 | K-01 | — | `DomainAdmin.save_model()`: `full_clean()` lalu `save()`, di dalam `transaction.atomic` |
| 5 | 7–8 | K-01 | — | `response_add()`: arahkan ke halaman daftar dengan pesan berhasil |
| A1 | 9 | K-01 | — | Belum ada; galat simpan menghasilkan halaman galat umum (S-UC01-c) |
| A2, A3 | 10 | K-01 | R-01, R-02 | Form ditampilkan ulang dengan pesan galat bawaan Django Admin |

## Bagian 7 — Catatan desain

1. **Lingkup.** Diagram ini hanya skenario tambah kurikulum. Langkah aktivasi kurikulum sudah punya robustness tambahan (`../brief-robustness-UC01-aktivasi/`) dan nanti dibuatkan sequence terpisah.
2. **Operasi rancangan.** Semua operasi di bagian 4 adalah rancangan untuk `obeliks-v2` dan **belum ada di kode**. Untuk class diagram:
   - Form Tambah Kurikulum: `validasi_isian()`
   - Program: `cek_terdaftar(program)` `{static}`
   - Curriculum: `cek_kode_unik(program, kode, versi)` `{static}`, `buat(program, kode, versi, anggaran_poin, pemilik)` «create», `simpan()`
   - Daftar Kurikulum: `tampilkan(kurikulum)`
3. **Penyederhanaan yang dipakai.**
   - KV-4: lifeline Curriculum digambar sejak atas walaupun kurikulum baru dibuat di pesan 5.
   - Pemeriksaan sebenarnya berhenti pada kegagalan pertama (pesan 2, 3, atau 4). Di diagram, ketiganya digabung menjadi satu `alt` dengan guard gabungan supaya tidak muncul tiga fragmen bertumpuk.
4. **Pesan 7 berjalan dari boundary ke boundary.** Larangan boundary ke boundary adalah aturan robustness diagram. Di sequence, control Simpan direalisasikan oleh form, sehingga perpindahan ke halaman daftar setelah berhasil menjadi pesan antarboundary. Bila dosen meminta perpindahan halaman dipegang objek tersendiri, ganti dengan control class dan catat alasannya.
5. **Teks use case di margin** adalah versi yang diperhalus dari `02-spesifikasi-use-case.md`. Robustness analysis memang memperbaiki teks use case, jadi `02-spesifikasi` perlu diperbarui agar sama.
6. **Asumsi yang perlu konfirmasi:** R-02 (keunikan program, kode, dan versi) hanya bersumber dari implementasi.
7. **Pertanyaan terbuka:** `02-spesifikasi` langkah 1 menyebut "masa berlaku", tetapi analisis kebutuhan dan implementasi sama-sama tidak memuatnya. Tidak dimasukkan ke diagram sampai diputuskan.

---

## Bagian 8 — Instruksi penggambaran

### 8.1 Hasil yang diminta

- Satu diagram, kanvas putih, kira-kira **1600 × 1120 px** (landscape).
- Ekspor **PNG** dengan nama `04-sequence-UC01.png`, dan simpan file sumbernya dengan nama yang sama.
- Simpan di `obe-django/docs/iconix/`.

### 8.2 Notasi

| Elemen | Bentuk |
|---|---|
| Kepala lifeline | Simbol robustness yang sama dengan diagram 1: aktor (stick figure), boundary (⊢○), entity (○ dengan garis mendatar di bawah). Nama di bawah simbol, Arial/Helvetica 12 px tebal. **Tanpa baris kedua.** |
| Lifeline | Garis tegak putus-putus |
| Pesan sinkron | Garis utuh, kepala panah segitiga terisi |
| Pesan pembuatan objek (pesan 5) | Garis utuh, kepala panah terisi, label diawali `«create»` |
| Return message | Garis putus-putus, kepala panah terbuka (bentuk V) |
| Pesan ke diri sendiri (pesan 2) | Keluar ke kanan sekitar 40 px, turun sekitar 30 px, kembali ke lifeline yang sama |
| Fragmen `alt` | Persegi panjang dengan label `alt` di kotak kecil bersudut terpotong di pojok kiri atas. Bagian-bagian dipisah garis putus-putus mendatar; syarat dalam kurung siku di pojok kiri atas tiap bagian. |
| Catatan | Persegi panjang dengan pojok kanan atas terlipat, dihubungkan ke pesannya dengan garis putus-putus tipis |

Gaya: hitam putih, garis 1,5 px, tanpa isi warna, tanpa bayangan, tanpa activation bar. Label pesan Arial/Helvetica 11 px, di atas garis, dengan latar putih. Nomor pesan ditulis di depan label, contoh `3. cek_terdaftar(program) {kelas}`. Return message tidak bernomor.

### 8.3 Lifeline (5 objek, kiri ke kanan)

| ID | Simbol | Nama | x |
|---|---|---|---|
| L1 | Aktor | Kaprodi | 480 |
| L2 | Boundary | Form Tambah Kurikulum | 720 |
| L3 | Entity | Program | 960 |
| L4 | Entity | Curriculum | 1200 |
| L5 | Boundary | Daftar Kurikulum | 1440 |

Kepala lifeline sejajar di y ≈ 110. Lifeline berakhir di y ≈ 1070.

### 8.4 Teks use case di margin kiri

Kolom x = 30 sampai 400, Arial/Helvetica 11 px, rata kiri. "Alur utama" dan "Alur alternatif" dicetak tebal.

| Teks (tulis persis) | Sejajar dengan pesan |
|---|---|
| **Alur utama** | di atas teks nomor 1 |
| 1. Kaprodi membuka Form Tambah Kurikulum, mengisi program studi, kode, versi, dan anggaran poin, lalu menekan Simpan. | 1 |
| 2. Sistem memeriksa kelengkapan isian dan memastikan program studi terdaftar. | 2–3 |
| 3. Sistem memeriksa bahwa kombinasi program studi, kode, dan versi belum dipakai. | 4 |
| 4. Sistem membuat kurikulum baru berstatus belum aktif, lalu menyimpannya. | 5–6 |
| 5. Sistem menampilkan Daftar Kurikulum beserta konfirmasi. | 7–8 |
| **Alur alternatif** | di atas teks A1 |
| A1. Penyimpanan gagal (langkah 4): form ditampilkan ulang dengan pesan galat. | 9 |
| A2. Isian tidak lengkap atau program studi tidak terdaftar (langkah 2): form ditampilkan ulang dengan pesan galat. | 10 |
| A3. Kombinasi program studi, kode, dan versi sudah dipakai (langkah 3): form ditampilkan ulang dengan pesan galat. | 10, di bawah A2 |

### 8.5 Pesan (urut dari atas ke bawah)

Tanda `↵` berarti pindah baris. Nilai y perkiraan; jarak antarpesan boleh disesuaikan asal urutannya sama.

| # | Dari | Ke | Jenis | Label (tulis persis) | y |
|---|---|---|---|---|---|
| 1 | Kaprodi | Form Tambah Kurikulum | sinkron | 1. isi program studi, kode, versi, ↵ anggaran poin; tekan Simpan | 210 |
| 2 | Form Tambah Kurikulum | Form Tambah Kurikulum | ke diri sendiri | 2. validasi_isian() | 265 |
| 3 | Form Tambah Kurikulum | Program | sinkron | 3. cek_terdaftar(program) {kelas} | 340 |
| — | Program | Form Tambah Kurikulum | return | terdaftar: ya/tidak | 380 |
| 4 | Form Tambah Kurikulum | Curriculum | sinkron | 4. cek_kode_unik(program, kode, versi) {kelas} | 440 |
| — | Curriculum | Form Tambah Kurikulum | return | unik: ya/tidak | 480 |
| 5 | Form Tambah Kurikulum | Curriculum | pembuatan objek | 5. «create» buat(program, kode, versi, ↵ anggaran_poin, pemilik) | 565 |
| 6 | Form Tambah Kurikulum | Curriculum | sinkron | 6. simpan() | 630 |
| — | Curriculum | Form Tambah Kurikulum | return | tersimpan: ya/tidak | 670 |
| 7 | Form Tambah Kurikulum | Daftar Kurikulum | sinkron | 7. tampilkan(kurikulum) | 750 |
| 8 | Daftar Kurikulum | Kaprodi | sinkron | 8. tampilkan konfirmasi | 805 |
| 9 | Form Tambah Kurikulum | Kaprodi | sinkron | 9. tampilkan ulang form ↵ dengan pesan galat | 885 |
| 10 | Form Tambah Kurikulum | Kaprodi | sinkron | 10. tampilkan ulang form ↵ dengan pesan galat | 990 |

Pesan 3 dan 4 melintasi lifeline lain di antaranya; itu benar, jangan dibelokkan. Pesan 8 berjalan dari kanan ke kiri melintasi semua lifeline; itu juga benar.

### 8.6 Fragmen (dua `alt`, satu di dalam yang lain)

**`alt` luar**
- Bingkai y ≈ 515 sampai y ≈ 1025, x ≈ 440 sampai x ≈ 1520.
- Bagian atas (pesan 5 sampai 9), syarat: `[isian lengkap, program terdaftar, dan kombinasi belum dipakai]`
- Garis pemisah putus-putus di y ≈ 945.
- Bagian bawah (pesan 10), syarat: `[isian tidak lengkap, program tidak terdaftar, atau kombinasi sudah dipakai]`

**`alt` dalam**, di dalam bagian atas `alt` luar
- Bingkai y ≈ 700 sampai y ≈ 915, x ≈ 460 sampai x ≈ 1500.
- Bagian atas (pesan 7–8), syarat: `[tersimpan]`
- Garis pemisah putus-putus di y ≈ 840.
- Bagian bawah (pesan 9), syarat: `[gagal simpan]`

### 8.7 Catatan (1)

Di antara lifeline Curriculum dan Daftar Kurikulum, sekitar x 1230–1410, y 530–600. Hubungkan dengan garis putus-putus tipis ke ujung pesan 5. Isinya (tulis persis):

> Kurikulum baru berstatus belum aktif.

### 8.8 Larangan

1. **Tepat 5 lifeline.** Jangan menambah lifeline "Admin", "DomainForm", "Controller", "Sistem", "Database", "Server", atau "Validator".
2. **Jangan menulis keterangan teknologi di bawah nama lifeline**, seperti `(DomainForm)` atau `(halaman daftar)`.
3. **Tulis nama operasi persis**, termasuk akhiran `{kelas}` dan awalan `«create»`.
4. **Jangan memakai nama method Django** seperti `is_valid()`, `clean()`, `full_clean()`, `validate_unique()`, `save()`, atau `save_model()`.
5. **Kaprodi hanya bertukar pesan dengan boundary**, yaitu pesan 1, 8, 9, dan 10.
6. **Jangan menambah langkah login, cek hak akses, atau aktivasi kurikulum.**
7. **Jangan mengarang kalimat pesan galat.** Pakai "tampilkan ulang form dengan pesan galat".
8. **Jangan menambah return message selain tiga yang ada di bagian 8.5.**
9. **Jangan memberi warna** dan jangan memberi judul besar di kanvas.

### 8.9 Cek sebelum menyerahkan

- [ ] 5 lifeline: 1 aktor, 2 boundary, 2 entity, urutan kiri ke kanan sesuai 8.3, tanpa baris kedua di bawah nama.
- [ ] 10 pesan bernomor 1–10 dan 3 return message tanpa nomor, urut dari atas ke bawah.
- [ ] Pesan 2 berupa pesan ke diri sendiri.
- [ ] Pesan 5 berlabel `«create»`; pesan 3 dan 4 berakhiran `{kelas}`.
- [ ] Return message bergaris putus-putus dengan kepala panah terbuka.
- [ ] Dua fragmen `alt`, yang dalam berada di bagian atas yang luar, masing-masing dengan dua syarat.
- [ ] Satu catatan, terhubung ke pesan 5.
- [ ] Teks use case di margin kiri, sejajar dengan pesannya.
- [ ] Tidak ada nama kelas atau method Django di gambar.
- [ ] PNG terbaca jelas saat diperbesar 100%.

### 8.10 Referensi (PlantUML)

Kalau kamu memakai PlantUML, mulai dari kode ini. Teks use case ditaruh sebagai catatan di kiri Kaprodi. Kalau kamu memakai alat gambar lain, pakai kode ini hanya untuk mengecek urutan pesan.

```plantuml
@startuml 04-sequence-UC01
' Sequence diagram -- ICONIX langkah 3
' Use case: UC-01 Kelola kurikulum, skenario Tambah kurikulum (K-01)
' Rancangan untuk obeliks-v2, mengikuti MASTER-CONTEXT-SEQUENCE v2
skinparam shadowing false
skinparam monochrome true
hide footbox

actor "Kaprodi" as KP
boundary "Form Tambah Kurikulum" as F
entity "Program" as P
entity "Curriculum" as C
boundary "Daftar Kurikulum" as D

note left of KP
  **Alur utama**
  1. Kaprodi membuka Form Tambah Kurikulum,
  mengisi program studi, kode, versi, dan
  anggaran poin, lalu menekan Simpan.
end note
KP -> F : 1. isi program studi, kode, versi,\nanggaran poin; tekan Simpan

note left of KP
  2. Sistem memeriksa kelengkapan isian
  dan memastikan program studi terdaftar.
end note
F -> F : 2. validasi_isian()
F -> P : 3. cek_terdaftar(program) {kelas}
P --> F : terdaftar: ya/tidak

note left of KP
  3. Sistem memeriksa bahwa kombinasi
  program studi, kode, dan versi belum dipakai.
end note
F -> C : 4. cek_kode_unik(program, kode, versi) {kelas}
C --> F : unik: ya/tidak

alt isian lengkap, program terdaftar, dan kombinasi belum dipakai
  note left of KP
    4. Sistem membuat kurikulum baru berstatus
    belum aktif, lalu menyimpannya.
  end note
  F -> C : 5. «create» buat(program, kode, versi,\nanggaran_poin, pemilik)
  note right of C
    Kurikulum baru berstatus
    belum aktif.
  end note
  F -> C : 6. simpan()
  C --> F : tersimpan: ya/tidak
  alt tersimpan
    note left of KP
      5. Sistem menampilkan Daftar Kurikulum
      beserta konfirmasi.
    end note
    F -> D : 7. tampilkan(kurikulum)
    D -> KP : 8. tampilkan konfirmasi
  else gagal simpan
    note left of KP
      **Alur alternatif**
      A1. Penyimpanan gagal (langkah 4): form
      ditampilkan ulang dengan pesan galat.
    end note
    F -> KP : 9. tampilkan ulang form\ndengan pesan galat
  end
else isian tidak lengkap, program tidak terdaftar, atau kombinasi sudah dipakai
  note left of KP
    A2. Isian tidak lengkap atau program studi
    tidak terdaftar (langkah 2): form ditampilkan
    ulang dengan pesan galat.
    A3. Kombinasi program studi, kode, dan versi
    sudah dipakai (langkah 3): form ditampilkan
    ulang dengan pesan galat.
  end note
  F -> KP : 10. tampilkan ulang form\ndengan pesan galat
end
@enduml
```

---

## Bagian 9 — Hasil quality gate

| Butir | Hasil | Catatan |
|---|---|---|
| A. Kebenaran sumber | lolos | Use case, robustness, dan kebutuhan sesuai bagian 1; lingkup dinyatakan |
| B. Kebenaran objek | lolos | 5 lifeline, satu per aktor dan per kelas; tanpa control class, alasan di bagian 3 |
| C. Kebenaran operasi | lolos | Ketiga control robustness terealisasi (bagian 5); semua operasi ditandai sebagai rancangan |
| D. Kebenaran alur | lolos | Pesan berhasil (7–8) hanya setelah `simpan()` mengembalikan tersimpan; tiga alur gagal tercakup |
| E. Kebenaran UML | lolos | Arah panah, return, pesan ke diri sendiri, dan fragmen bersarang benar |
| F. Konsistensi lintas diagram | lolos dengan catatan | Teks margin lebih rinci dari `02-spesifikasi`; dokumen itu perlu diperbarui |
| G. Dasar domain | lolos dengan catatan | Semua aturan berlabel; R-02 hanya bersumber [I] |

**Vonis: PASS WITH DOCUMENTED ASSUMPTIONS**

Asumsi yang harus dikonfirmasi sebelum menjadi PASS:

1. R-02, keunikan program studi, kode, dan versi kurikulum.
2. Pesan 7 sebagai perpindahan antarboundary tanpa control class (bagian 7 butir 4).
3. Pertanyaan "masa berlaku" (bagian 7 butir 7).
