# Brief: gambar robustness diagram UC-04 — Petakan CPL–mata kuliah beserta bobot

Tugasmu hanya **menggambar**. Isi diagram (elemen, nama, sambungan, label) sudah final dan sudah diperiksa terhadap aturan robustness diagram Rosenberg (ICONIX) dan terhadap kode. **Jangan menambah, menghapus, atau mengganti nama apa pun.** Kalau ada yang tidak jelas, tanyakan, jangan menebak.

Versi 2 · 20 November 2026. Versi lama disimpan di `README-v1.md`. Perubahan: label garis #1 menyebut versi, dan label garis #14 menjadi "tekan Setujui" (bukan mengetik status), sesuai `../MASTER-CONTEXT-SEQUENCE.md` v2 dan sequence UC-04.

Ini robustness diagram **kelima** milik Kaprodi, untuk kebutuhan **K-05 Menetapkan bobot kontribusi CPL**. Dua acuan gaya ada di folder ini:
- `referensi-diagram-1.png`: UC-01 Tambah Kurikulum
- `referensi-diagram-2.png`: UC-02, potongan Langkah 2 (Tempatkan mata kuliah pada kurikulum)

**Ikuti gaya visual keduanya**, dengan perbaikan yang disebut di bagian 2 dan 6. Susunannya sama dengan diagram 2: dua baris alur, Kaprodi di kiri dan kanan.

---

## 1. Hasil yang diminta

- Satu diagram, kanvas putih, kira-kira **1700 × 1320 px** (landscape).
- Ekspor **PNG** dengan nama `03-robustness-UC04.png`, dan simpan file sumbernya dengan nama yang sama (misalnya `.drawio`, `.pen`, atau `.puml`, sesuai alat yang kamu pakai).
- Simpan di `obe-django/docs/iconix/`.

## 2. Notasi (simbol Rosenberg)

| Elemen | Simbol | Letak nama |
|---|---|---|
| Aktor | Stick figure | Di bawah simbol |
| Boundary | Lingkaran dengan garis tegak pendek di sisi kiri, disambung garis mendatar pendek (bentuk ⊢○) | Di bawah simbol |
| Control | Lingkaran dengan kepala panah kecil (chevron) di tepi atas | Di bawah simbol |
| Entity | Lingkaran dengan garis mendatar menempel di bagian bawah | **Di dalam** lingkaran |

Ukuran dan gaya, samakan dengan diagram 1 dan 2:
- Lingkaran boundary dan control kira-kira 70 × 75 px, garis hitam 1,5 px, tanpa isi warna, tanpa bayangan.
- **Lingkaran entity dibuat lebih lebar, kira-kira 110 × 80 px**, supaya nama panjang (`CurriculumCourse`, `CourseCplMap`) muat di dalamnya dengan huruf 12 px. Di diagram 2, tulisan "CurriculumCourse" terlalu kecil dan keluar dari lingkaran; jangan diulang.
- Nama elemen: Arial/Helvetica 12 px **tebal**. Nama panjang dipecah jadi dua baris, seperti di tabel bagian 3.
- Label garis: Arial/Helvetica 11 px biasa, dengan latar putih sehingga garis terputus di belakang teks.
- Semua garis **siku-siku** (orthogonal), tidak miring.
- **Garis utuh** untuk alur utama; **garis putus-putus** (pola sekitar 8 px garis, 4 px jeda) untuk alur gagal.
- Kepala panah segitiga **terisi**, di ujung tujuan.

## 3. Elemen (total 15 simbol)

Pakai nama **persis** seperti di kolom "Nama di gambar". Tanda `↵` berarti pindah baris.

| ID | Jenis | Nama di gambar |
|---|---|---|
| A1 | Aktor | Kaprodi (kiri) |
| A2 | Aktor | Kaprodi (kanan) — aktor yang sama, digambar lagi supaya alur terbaca kiri ke kanan |
| B1 | Boundary | Form Bobot ↵ CPL–Mata Kuliah |
| B2a | Boundary | Daftar Bobot CPL (baris 1) |
| B2b | Boundary | Daftar Bobot CPL (baris 2) — boundary yang sama dengan B2a, digambar lagi supaya garis tidak menyilang |
| B3 | Boundary | Form Persetujuan ↵ Bobot |
| C1 | Control | Validasi isian ↵ bobot |
| C2 | Control | Periksa aturan ↵ bobot |
| C3 | Control | Simpan ↵ usulan bobot |
| C4 | Control | Periksa status ↵ bobot |
| C5 | Control | Simpan ↵ persetujuan |
| E1 | Entity | CurriculumCourse |
| E2 | Entity | Cpl |
| E3a | Entity | CourseCplMap (baris 1) |
| E3b | Entity | CourseCplMap (baris 2) — entity yang sama dengan E3a, digambar lagi supaya garis tidak menyilang |

Nama entity sengaja dalam bahasa Inggris dan ditulis persis seperti nama kelas di kode (`Cpl`, bukan `CPL`). Jangan diterjemahkan.

## 4. Tata letak

Dua baris alur, dari kiri ke kanan. Koordinat di bawah adalah titik tengah simbol, perkiraan dalam px. Geser sedikit boleh, asal susunannya sama.

**Judul baris** (teks abu-abu tua, 12 px tebal, rata kiri):
- "Langkah 1 — Usulkan bobot CPL pada mata kuliah" di (130, 90)
- "Langkah 2 — Setujui bobot" di (130, 700)

**Baris 1** (garis utama di y = 360)

| Elemen | x | y |
|---|---|---|
| E1 CurriculumCourse | 500 | 170 |
| E2 Cpl | 700 | 170 |
| E3a CourseCplMap | 960 | 170 |
| B1 | 380 | 360 |
| C1 | 600 | 360 |
| C2 | 840 | 360 |
| C3 | 1080 | 360 |
| B2a | 1320 | 360 |

**Baris 2** (garis utama di y = 980)

| Elemen | x | y |
|---|---|---|
| E3b CourseCplMap | 800 | 790 |
| B3 | 380 | 980 |
| C4 | 660 | 980 |
| C5 | 940 | 980 |
| B2b | 1320 | 980 |

B2b sengaja segaris tegak dengan B2a, karena keduanya layar yang sama.

**Aktor**
- A1 Kaprodi di (150, 670), di tengah antara dua baris. Dari A1 keluar dua garis: naik ke B1 dan turun ke B3.
- A2 Kaprodi di (1560, 670). Garis dari B2a (turun) dan dari B2b (naik) masuk ke A2.

**Alur gagal**: garis putus-putus berjalan di bawah barisnya masing-masing, bertingkat seperti di diagram 1 dan 2. Yang dari control paling dekat berada di lajur paling atas.
- Baris 1: lajur y = 470 (dari C1), y = 540 (dari C2), y = 610 (dari C3), semuanya kembali naik ke B1.
- Baris 2: lajur y = 1090 (dari C4), y = 1160 (dari C5), semuanya kembali naik ke B3.

Sketsa kasar:

```
 Langkah 1 — Usulkan bobot CPL pada mata kuliah
           (CurriculumCourse)  (Cpl)        (CourseCplMap)
                     ▲           ▲           ▲          ▲
         ┌──▶ [B1 Form Bobot] ─▶ (C1) ──▶ (C2) ───────▶ (C3) ─▶ [B2a Daftar Bobot CPL] ──┐
         │        ▲  ▲  ▲          ¦         ¦             ¦                              │
         │        ¦  ¦  └ - - - - -┘         ¦             ¦                              │
         │        ¦  └ - - - - - - - - - - - ┘             ¦                              ▼
 Kaprodi ┤        └ - - - - - - - - - - - - - - - - - - - -┘                           Kaprodi
         │                                                                                ▲
         │ Langkah 2 — Setujui bobot                                                      │
         │                              (CourseCplMap)                                    │
         │                               ▲          ▲                                     │
         └──▶ [B3 Form Persetujuan] ─▶ (C4) ──────▶ (C5) ──────────▶ [B2b Daftar Bobot CPL]
                  ▲  ▲                   ¦            ¦
                  ¦  └ - - - - - - - - - ┘            ¦
                  └ - - - - - - - - - - - - - - - - - ┘
```

## 5. Sambungan (total 22 garis)

Arah panah selalu **dari** kolom pertama **ke** kolom kedua. Label ditulis **persis**.

### Baris 1 — garis utuh (10)

| # | Dari | Ke | Label | Rute |
|---|---|---|---|---|
| 1 | A1 Kaprodi | B1 | pilih mata kuliah dan CPL, ↵ isi bobot, versi, dan alasan | Naik dari A1, lalu mendatar masuk ke B1 |
| 2 | B1 | C1 | kirim isian | Mendatar |
| 3 | C1 | E1 CurriculumCourse | cek mata kuliah ↵ kurikulum ada | Naik dari C1, belok kiri, lalu naik ke CurriculumCourse |
| 4 | C1 | E2 Cpl | cek CPL ada | Naik dari C1, belok kanan, lalu naik ke Cpl |
| 5 | C1 | C2 | pemeriksaan aturan | Mendatar |
| 6 | C2 | E3a CourseCplMap | cek bobot > 0 dan pasangan ↵ belum ada di versi ini | Naik dari C2, lalu belok kanan masuk ke sisi kiri CourseCplMap |
| 7 | C2 | C3 | sesuai | Mendatar |
| 8 | C3 | E3a CourseCplMap | simpan usulan bobot | Naik dari C3, lalu belok kiri masuk ke sisi kanan CourseCplMap |
| 9 | C3 | B2a | berhasil | Mendatar |
| 10 | B2a | A2 Kaprodi | tampilkan konfirmasi | Mendatar ke kanan, lalu turun ke A2 |

### Baris 1 — garis putus-putus (3)

| # | Dari | Ke | Label | Lajur |
|---|---|---|---|---|
| 11 | C1 | B1 | isian / mata kuliah / CPL tidak valid | y = 470 |
| 12 | C2 | B1 | bobot ≤ 0 atau pasangan sudah ada | y = 540 |
| 13 | C3 | B1 | gagal simpan: tampilkan pesan galat | y = 610 |

### Baris 2 — garis utuh (7)

| # | Dari | Ke | Label | Rute |
|---|---|---|---|---|
| 14 | A1 Kaprodi | B3 | pilih bobot, ↵ tekan Setujui | Turun dari A1, lalu mendatar masuk ke B3 |
| 15 | B3 | C4 | kirim persetujuan | Mendatar |
| 16 | C4 | E3b CourseCplMap | cek bobot belum Approved | Naik dari C4, lalu belok kanan masuk ke sisi kiri CourseCplMap |
| 17 | C4 | C5 | sesuai | Mendatar |
| 18 | C5 | E3b CourseCplMap | ubah status menjadi Approved | Naik dari C5, lalu belok kiri masuk ke sisi kanan CourseCplMap |
| 19 | C5 | B2b | berhasil | Mendatar |
| 20 | B2b | A2 Kaprodi | tampilkan konfirmasi | Mendatar ke kanan, lalu naik ke A2 |

### Baris 2 — garis putus-putus (2)

| # | Dari | Ke | Label | Lajur |
|---|---|---|---|---|
| 21 | C4 | B3 | bobot sudah Approved, tidak bisa diubah | y = 1090 |
| 22 | C5 | B3 | gagal simpan: tampilkan pesan galat | y = 1160 |

## 6. Larangan

Larangan ini melanggar aturan Rosenberg atau mengubah isi:

1. **Jangan sambungkan B2a Daftar Bobot CPL ke B3 Form Persetujuan.** Boundary ↔ boundary dilarang. Perpindahan ke langkah 2 sudah diwakili garis #14 dari Kaprodi.
2. **Jangan sambungkan CourseCplMap ke CurriculumCourse atau Cpl**, meskipun di database mereka berelasi. Entity hanya boleh terhubung ke control.
3. **Jangan sambungkan Kaprodi ke control atau entity.** Kaprodi hanya terhubung ke boundary.
4. **Jangan sambungkan boundary ke entity.**
5. **Jangan menambah aturan** seperti "total bobot per CPL = 1", "bobot maksimal 1", atau "CPL harus dari kurikulum yang sama". Aturan itu tidak ada di dokumen maupun kode, dan masih pertanyaan terbuka.
6. **Jangan menambah langkah menghitung capaian** atau catatan "hanya bobot Approved yang dihitung". Itu milik use case lain (UC-09).
7. **Jangan memakai label pesan yang dikarang.** Untuk gagal simpan, pakai "tampilkan pesan galat".
8. **Jangan memberi judul besar di kanvas** dan jangan menulis label seperti "INTERAKSI & KONTROL". Cukup dua judul baris di bagian 4.
9. **Jangan memberi warna.** Hitam putih saja.

## 7. Cek sebelum menyerahkan

Hitung di gambarmu:
- [ ] 2 simbol Kaprodi, 4 simbol boundary (Daftar Bobot CPL muncul 2 kali), 5 control, 4 simbol entity (CourseCplMap muncul 2 kali).
- [ ] 17 garis utuh dan 5 garis putus-putus, total 22.
- [ ] Setiap garis dari atau ke Kaprodi berujung di boundary.
- [ ] Setiap garis dari atau ke entity berujung di control.
- [ ] Tidak ada garis boundary ↔ boundary, boundary ↔ entity, atau entity ↔ entity.
- [ ] Semua nama elemen dan label garis sama persis dengan bagian 3 dan 5.
- [ ] Nama entity terbaca utuh di dalam lingkarannya.
- [ ] Tidak ada garis yang menyilang garis lain, kecuali di persilangan yang tidak bisa dihindari.
- [ ] Label tidak menimpa simbol atau label lain.
- [ ] PNG terbaca jelas saat diperbesar 100%.

## 8. Referensi topologi (PlantUML)

Kalau kamu memakai PlantUML, mulai dari kode ini. Di PlantUML, Kaprodi, Daftar Bobot CPL, dan CourseCplMap otomatis hanya muncul sekali, dan itu tetap benar. Akibatnya garis #10 dan #20 (Daftar Bobot CPL → Kaprodi) menjadi satu garis, jadi di PlantUML ada 16 garis utuh, bukan 17. Kalau kamu memakai alat gambar lain, pakai kode ini hanya untuk mengecek bahwa sambungannya sama.

```plantuml
@startuml 03-robustness-UC04
' Robustness diagram -- ICONIX langkah 2
' Use case: UC-04 Petakan CPL-mata kuliah beserta bobot (K-05)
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

boundary "Form Bobot\nCPL--Mata Kuliah" as B1
boundary "Daftar Bobot CPL" as B2
boundary "Form Persetujuan\nBobot" as B3

control "Validasi isian\nbobot" as C1
control "Periksa aturan\nbobot" as C2
control "Simpan\nusulan bobot" as C3
control "Periksa status\nbobot" as C4
control "Simpan\npersetujuan" as C5

entity "CurriculumCourse" as E1
entity "Cpl" as E2
entity "CourseCplMap" as E3

' Langkah 1 -- usulkan bobot CPL pada mata kuliah
KP --> B1 : pilih mata kuliah dan CPL,\nisi bobot, versi, dan alasan
B1 --> C1 : kirim isian
C1 --> E1 : cek mata kuliah\nkurikulum ada
C1 --> E2 : cek CPL ada
C1 --> C2 : pemeriksaan aturan
C2 --> E3 : cek bobot > 0 dan pasangan\nbelum ada di versi ini
C2 --> C3 : sesuai
C3 --> E3 : simpan usulan bobot
C3 --> B2 : berhasil
B2 --> KP : tampilkan konfirmasi
C1 ..> B1 : isian / mata kuliah /\nCPL tidak valid
C2 ..> B1 : bobot <= 0 atau\npasangan sudah ada
C3 ..> B1 : gagal simpan:\ntampilkan pesan galat

' Langkah 2 -- setujui bobot
KP --> B3 : pilih bobot,\ntekan Setujui
B3 --> C4 : kirim persetujuan
C4 --> E3 : cek bobot belum Approved
C4 --> C5 : sesuai
C5 --> E3 : ubah status menjadi Approved
C5 --> B2 : berhasil
C4 ..> B3 : bobot sudah Approved,\ntidak bisa diubah
C5 ..> B3 : gagal simpan:\ntampilkan pesan galat
@enduml
```

## 9. Dasar isi (sekadar info, jangan diubah)

- **Teks use case:** `obe-django/docs/iconix/02-spesifikasi-use-case.md`, bagian UC-04.
  1. Kaprodi memilih pasangan CPL dan mata kuliah.
  2. Kaprodi mengisi bobot kontribusi dan alasannya.
  3. Sistem menyimpan pemetaan berstatus usulan.
  4. Kaprodi menyetujui pemetaan sehingga berstatus `Approved`.

  Langkah 1–3 menjadi baris 1, langkah 4 menjadi baris 2. Di analisis kebutuhan Kaprodi, use case ini adalah **K-05 Menetapkan bobot kontribusi CPL**.
- **Aturan yang benar-benar ada di kode:**
  - `CourseCplMap` (`obe-django/obe/models.py:202`):
    - Semua kolom wajib diisi, termasuk `rationale` (alasan).
    - `curriculum_course` dan `cpl` harus ada.
    - Bobot `contribution > 0` (`course_cpl_map_check_0`).
    - Kombinasi `curriculum_course` + `cpl` + `version` unik.
  - Setelah berstatus `Approved`, baris tidak bisa diubah lagi (`obe-django/obe/admin.py`, `VERSIONED` dan `frozen`).
- **Bagaimana persetujuan berjalan di kode sekarang:** tidak ada tombol "Setujui" tersendiri. Kaprodi membuka baris yang sama dan mengetik `Approved` di kolom `status`, lalu menyimpan (S-07 di master context). Rancangan memisahkan tindakan itu menjadi tombol **Setujui** di Form Persetujuan Bobot. Karena itu garis #14 berlabel "tekan Setujui", bukan "ubah status".
