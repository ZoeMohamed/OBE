# Brief: gambar robustness diagram UC-02 — Kelola mata kuliah kurikulum

Tugasmu hanya **menggambar**. Isi diagram (elemen, nama, sambungan, label) sudah final dan sudah diperiksa terhadap aturan robustness diagram Rosenberg (ICONIX) dan terhadap kode. **Jangan menambah, menghapus, atau mengganti nama apa pun.** Kalau ada yang tidak jelas, tanyakan, jangan menebak.

Ini robustness diagram **kedua dan ketiga** milik Kaprodi, digambar dalam satu kanvas: baris 1 untuk K-02 (daftarkan mata kuliah), baris 2 untuk K-03 (tempatkan mata kuliah pada kurikulum). Nomor robustness mengikuti nomor kebutuhan K. Yang pertama (UC-01 Tambah Kurikulum) ada di `referensi-diagram-1.png` di folder ini. **Ikuti gaya visualnya**, dengan perbaikan yang disebut di bagian 6.

---

## 1. Hasil yang diminta

- Satu diagram, kanvas putih, kira-kira **1700 × 1320 px** (landscape).
- Ekspor **PNG** dengan nama `03-robustness-UC02.png`, dan simpan file sumbernya dengan nama yang sama (misalnya `.drawio`, `.pen`, atau `.puml`, sesuai alat yang kamu pakai).
- Simpan di `obe-django/docs/iconix/`.

## 2. Notasi (simbol Rosenberg)

| Elemen | Simbol | Letak nama |
|---|---|---|
| Aktor | Stick figure | Di bawah simbol |
| Boundary | Lingkaran dengan garis tegak pendek di sisi kiri, disambung garis mendatar pendek (bentuk ⊢○) | Di bawah simbol |
| Control | Lingkaran dengan kepala panah kecil (chevron) di tepi atas | Di bawah simbol |
| Entity | Lingkaran dengan garis mendatar menempel di bagian bawah | **Di dalam** lingkaran |

Ukuran dan gaya, samakan dengan diagram 1:
- Lingkaran kira-kira 70 × 75 px, garis hitam 1,5 px, tanpa isi warna, tanpa bayangan.
- Nama elemen: Arial/Helvetica 12 px **tebal**. Nama panjang dipecah jadi dua baris, seperti di tabel bagian 3.
- Label garis: Arial/Helvetica 11 px biasa, dengan latar putih sehingga garis terputus di belakang teks.
- Semua garis **siku-siku** (orthogonal), tidak miring.
- **Garis utuh** untuk alur utama; **garis putus-putus** (pola sekitar 8 px garis, 4 px jeda) untuk alur gagal.
- Kepala panah segitiga **terisi**, di ujung tujuan.

## 3. Elemen (total 17 simbol)

Pakai nama **persis** seperti di kolom "Nama di gambar". Tanda `↵` berarti pindah baris.

| ID | Jenis | Nama di gambar |
|---|---|---|
| A1 | Aktor | Kaprodi (kiri) |
| A2 | Aktor | Kaprodi (kanan) — aktor yang sama, digambar lagi supaya alur terbaca kiri ke kanan |
| B1 | Boundary | Form Mata Kuliah |
| B2 | Boundary | Daftar Mata Kuliah |
| B3 | Boundary | Form Penempatan ↵ Mata Kuliah |
| B4 | Boundary | Daftar Mata Kuliah ↵ Kurikulum |
| C1 | Control | Validasi isian ↵ mata kuliah |
| C2 | Control | Periksa aturan ↵ mata kuliah |
| C3 | Control | Simpan ↵ mata kuliah |
| C4 | Control | Validasi isian ↵ penempatan |
| C5 | Control | Periksa aturan ↵ penempatan |
| C6 | Control | Simpan ↵ penempatan |
| E1 | Entity | Program |
| E2a | Entity | Course (baris 1) |
| E2b | Entity | Course (baris 2) — entity yang sama dengan E2a, digambar lagi supaya garis tidak menyilang |
| E3 | Entity | Curriculum |
| E4 | Entity | CurriculumCourse |

Nama entity sengaja dalam bahasa Inggris karena sama dengan nama kelas di kode. Jangan diterjemahkan.

## 4. Tata letak

Dua baris alur, dari kiri ke kanan. Koordinat di bawah adalah titik tengah simbol, perkiraan dalam px. Geser sedikit boleh, asal susunannya sama.

**Judul baris** (teks abu-abu tua, 12 px tebal, rata kiri):
- "Langkah 1 — Daftarkan mata kuliah" di (130, 90)
- "Langkah 2 — Tempatkan mata kuliah pada kurikulum" di (130, 700)

**Baris 1** (garis utama di y = 360)

| Elemen | x | y |
|---|---|---|
| E1 Program | 600 | 170 |
| E2a Course | 960 | 170 |
| B1 | 380 | 360 |
| C1 | 600 | 360 |
| C2 | 840 | 360 |
| C3 | 1080 | 360 |
| B2 | 1320 | 360 |

**Baris 2** (garis utama di y = 980)

| Elemen | x | y |
|---|---|---|
| E3 Curriculum | 520 | 790 |
| E2b Course | 690 | 790 |
| E4 CurriculumCourse | 960 | 790 |
| B3 | 380 | 980 |
| C4 | 600 | 980 |
| C5 | 840 | 980 |
| C6 | 1080 | 980 |
| B4 | 1320 | 980 |

**Aktor**
- A1 Kaprodi di (150, 670), di tengah antara dua baris. Dari A1 keluar dua garis: naik ke B1 dan turun ke B3.
- A2 Kaprodi di (1560, 670). Garis dari B2 (turun) dan dari B4 (naik) masuk ke A2.

**Alur gagal**: garis putus-putus berjalan di bawah barisnya masing-masing, bertingkat seperti di diagram 1. Yang dari control paling dekat berada di lajur paling atas.
- Baris 1: lajur y = 470 (dari C1), y = 540 (dari C2), y = 610 (dari C3), semuanya kembali naik ke B1.
- Baris 2: lajur y = 1090 (dari C4), y = 1160 (dari C5), y = 1230 (dari C6), semuanya kembali naik ke B3.

Sketsa kasar:

```
 Langkah 1 — Daftarkan mata kuliah
                         (Program)                 (Course)
                             ▲                   ▲         ▲
         ┌──▶ [B1 Form MK] ─▶ (C1) ───────▶ (C2) ─────▶ (C3) ─▶ [B2 Daftar MK] ──┐
         │        ▲  ▲  ▲       ¦             ¦            ¦                       │
         │        ¦  ¦  └ - - - ┘             ¦            ¦                       │
         │        ¦  └ - - - - - - - - - - - -┘            ¦                       ▼
 Kaprodi ┤        └ - - - - - - - - - - - - - - - - - - - -┘                    Kaprodi
         │                                                                         ▲
         │ Langkah 2 — Tempatkan mata kuliah pada kurikulum                        │
         │            (Curriculum) (Course)       (CurriculumCourse)               │
         │                  ▲        ▲             ▲            ▲                  │
         └──▶ [B3 Form Penempatan] ─▶ (C4) ──▶ (C5) ─────────▶ (C6) ─▶ [B4 Daftar MK Kurikulum]
                  ▲  ▲  ▲               ¦        ¦               ¦
                  ¦  ¦  └ - - - - - - - ┘        ¦               ¦
                  ¦  └ - - - - - - - - - - - - - ┘               ¦
                  └ - - - - - - - - - - - - - - - - - - - - - - -┘
```

## 5. Sambungan (total 25 garis)

Arah panah selalu **dari** kolom pertama **ke** kolom kedua. Label ditulis **persis**.

### Baris 1 — garis utuh (9)

| # | Dari | Ke | Label | Rute |
|---|---|---|---|---|
| 1 | A1 Kaprodi | B1 | buka / isi form | Naik dari A1, lalu mendatar masuk ke B1 |
| 2 | B1 | C1 | kirim isian | Mendatar |
| 3 | C1 | E1 Program | cek prodi terdaftar | Tegak lurus ke atas |
| 4 | C1 | C2 | pemeriksaan aturan | Mendatar |
| 5 | C2 | E2a Course | cek kode belum dipakai ↵ di prodi ini | Naik dari C2, lalu belok kanan masuk ke sisi kiri Course |
| 6 | C2 | C3 | sesuai | Mendatar |
| 7 | C3 | E2a Course | simpan mata kuliah baru | Naik dari C3, lalu belok kiri masuk ke sisi kanan Course |
| 8 | C3 | B2 | berhasil | Mendatar |
| 9 | B2 | A2 Kaprodi | tampilkan konfirmasi | Mendatar ke kanan, lalu turun ke A2 |

### Baris 1 — garis putus-putus (3)

| # | Dari | Ke | Label | Lajur |
|---|---|---|---|---|
| 10 | C1 | B1 | isian / Program tidak valid | y = 470 |
| 11 | C2 | B1 | kode mata kuliah sudah dipakai | y = 540 |
| 12 | C3 | B1 | gagal simpan: tampilkan pesan galat | y = 610 |

### Baris 2 — garis utuh (10)

| # | Dari | Ke | Label | Rute |
|---|---|---|---|---|
| 13 | A1 Kaprodi | B3 | buka / isi form | Turun dari A1, lalu mendatar masuk ke B3 |
| 14 | B3 | C4 | kirim isian | Mendatar |
| 15 | C4 | E3 Curriculum | cek kurikulum ada | Naik dari C4, belok kiri, lalu naik ke Curriculum |
| 16 | C4 | E2b Course | cek mata kuliah ada | Naik dari C4, belok kanan, lalu naik ke Course |
| 17 | C4 | C5 | pemeriksaan aturan | Mendatar |
| 18 | C5 | E4 CurriculumCourse | cek mata kuliah belum ada ↵ di kurikulum ini | Naik dari C5, lalu belok kanan masuk ke sisi kiri CurriculumCourse |
| 19 | C5 | C6 | sesuai | Mendatar |
| 20 | C6 | E4 CurriculumCourse | simpan penempatan | Naik dari C6, lalu belok kiri masuk ke sisi kanan CurriculumCourse |
| 21 | C6 | B4 | berhasil | Mendatar |
| 22 | B4 | A2 Kaprodi | tampilkan konfirmasi | Mendatar ke kanan, lalu naik ke A2 |

### Baris 2 — garis putus-putus (3)

| # | Dari | Ke | Label | Lajur |
|---|---|---|---|---|
| 23 | C4 | B3 | isian / kurikulum / mata kuliah tidak valid | y = 1090 |
| 24 | C5 | B3 | mata kuliah sudah ada di kurikulum ini | y = 1160 |
| 25 | C6 | B3 | gagal simpan: tampilkan pesan galat | y = 1230 |

## 6. Larangan

Larangan ini melanggar aturan Rosenberg atau mengubah isi:

1. **Jangan sambungkan B2 Daftar Mata Kuliah ke B3 Form Penempatan.** Boundary ↔ boundary dilarang. Perpindahan ke langkah 2 sudah diwakili garis #13 dari Kaprodi.
2. **Jangan sambungkan Course ke CurriculumCourse** atau entity mana pun ke entity lain. Entity hanya boleh terhubung ke control.
3. **Jangan sambungkan Kaprodi ke control atau entity.** Kaprodi hanya terhubung ke boundary.
4. **Jangan sambungkan boundary ke entity.**
5. **Jangan menambah aturan** seperti "SKS > 0" atau "semester 1–8". Aturan itu tidak ada di kode.
6. **Jangan memakai label pesan yang dikarang**, misalnya "Mata kuliah gagal disimpan". Pakai "tampilkan pesan galat".
7. **Jangan memberi judul besar di kanvas** dan jangan menulis label seperti "INTERAKSI & KONTROL". Cukup dua judul baris di bagian 4.
8. **Jangan memberi warna.** Hitam putih saja, seperti diagram 1.

## 7. Cek sebelum menyerahkan

Hitung di gambarmu:
- [ ] 2 simbol Kaprodi, 4 boundary, 6 control, 5 simbol entity (Course muncul 2 kali).
- [ ] 19 garis utuh dan 6 garis putus-putus, total 25.
- [ ] Setiap garis dari atau ke Kaprodi berujung di boundary.
- [ ] Setiap garis dari atau ke entity berujung di control.
- [ ] Tidak ada garis boundary ↔ boundary, boundary ↔ entity, atau entity ↔ entity.
- [ ] Semua nama elemen dan label garis sama persis dengan bagian 3 dan 5.
- [ ] Tidak ada garis yang menyilang garis lain, kecuali di persilangan yang tidak bisa dihindari.
- [ ] Label tidak menimpa simbol atau label lain.
- [ ] PNG terbaca jelas saat diperbesar 100%.

## 8. Referensi topologi (PlantUML)

Kalau kamu memakai PlantUML, mulai dari kode ini. Di PlantUML, Kaprodi dan Course otomatis hanya muncul sekali, dan itu tetap benar. Kalau kamu memakai alat gambar lain, pakai kode ini hanya untuk mengecek bahwa sambungannya sama.

```plantuml
@startuml 03-robustness-UC02
' Robustness diagram -- ICONIX langkah 2
' Use case: UC-02 Kelola mata kuliah kurikulum
' Aturan sambungan (Rosenberg):
'   aktor    <-> boundary saja
'   boundary <-> aktor dan control saja
'   control  <-> boundary, entity, dan control lain
'   entity   <-> control saja
!pragma layout smetana
skinparam shadowing false
skinparam defaultTextAlignment center
left to right direction

actor "Kaprodi" as KP

boundary "Form Mata Kuliah" as B1
boundary "Daftar Mata Kuliah" as B2
boundary "Form Penempatan\nMata Kuliah" as B3
boundary "Daftar Mata Kuliah\nKurikulum" as B4

control "Validasi isian\nmata kuliah" as C1
control "Periksa aturan\nmata kuliah" as C2
control "Simpan\nmata kuliah" as C3
control "Validasi isian\npenempatan" as C4
control "Periksa aturan\npenempatan" as C5
control "Simpan\npenempatan" as C6

entity "Program" as E1
entity "Course" as E2
entity "Curriculum" as E3
entity "CurriculumCourse" as E4

' Langkah 1 -- daftarkan mata kuliah
KP --> B1 : buka / isi form
B1 --> C1 : kirim isian
C1 --> E1 : cek prodi terdaftar
C1 --> C2 : pemeriksaan aturan
C2 --> E2 : cek kode belum dipakai\ndi prodi ini
C2 --> C3 : sesuai
C3 --> E2 : simpan mata kuliah baru
C3 --> B2 : berhasil
B2 --> KP : tampilkan konfirmasi
C1 ..> B1 : isian / Program tidak valid
C2 ..> B1 : kode mata kuliah sudah dipakai
C3 ..> B1 : gagal simpan:\ntampilkan pesan galat

' Langkah 2 -- tempatkan mata kuliah pada kurikulum
KP --> B3 : buka / isi form
B3 --> C4 : kirim isian
C4 --> E3 : cek kurikulum ada
C4 --> E2 : cek mata kuliah ada
C4 --> C5 : pemeriksaan aturan
C5 --> E4 : cek mata kuliah belum ada\ndi kurikulum ini
C5 --> C6 : sesuai
C6 --> E4 : simpan penempatan
C6 --> B4 : berhasil
B4 --> KP : tampilkan konfirmasi
C4 ..> B3 : isian / kurikulum /\nmata kuliah tidak valid
C5 ..> B3 : mata kuliah sudah ada\ndi kurikulum ini
C6 ..> B3 : gagal simpan:\ntampilkan pesan galat
@enduml
```

## 9. Dasar isi (sekadar info, jangan diubah)

- Teks use case: `obe-django/docs/iconix/02-spesifikasi-use-case.md`, bagian UC-02. Langkah 1: Kaprodi mendaftarkan mata kuliah (kode, nama, SKS). Langkah 2: Kaprodi menempatkan mata kuliah pada kurikulum dan semester tertentu.
- Aturan yang benar-benar ada di kode (`obe-django/obe/models.py`):
  - `Course`: setiap kolom wajib diisi, `program` harus ada, dan kombinasi `program` + `code` unik.
  - `CurriculumCourse`: setiap kolom wajib diisi, `curriculum` dan `course` harus ada, dan kombinasi `curriculum` + `course` unik.
