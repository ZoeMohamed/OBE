# Brief: gambar robustness diagram UC-03 — Kelola CPL

Tugasmu hanya **menggambar**. Isi diagram (elemen, nama, sambungan, label) sudah final dan sudah diperiksa terhadap aturan robustness diagram Rosenberg (ICONIX) dan terhadap kode. **Jangan menambah, menghapus, atau mengganti nama apa pun.** Kalau ada yang tidak jelas, tanyakan, jangan menebak.

Ini robustness diagram **keempat** milik Kaprodi, untuk kebutuhan **K-04 Membuat CPL**. Nomor robustness mengikuti nomor kebutuhan K. Dua acuan gaya ada di folder ini:
- `referensi-diagram-1.png`: UC-01 Tambah Kurikulum. **Susunannya paling mirip**: satu baris alur, Kaprodi di kiri dan kanan pada garis yang sama.
- `referensi-diagram-2.png`: UC-02, potongan Langkah 2. Dipakai hanya sebagai acuan bentuk simbol dan label.

**Ikuti gaya visual keduanya**, dengan perbaikan yang disebut di bagian 2 dan 6.

---

## 1. Hasil yang diminta

- Satu diagram, kanvas putih, kira-kira **1700 × 720 px** (landscape). Lebih pendek dari diagram UC-02 dan UC-04 karena hanya satu baris alur.
- Ekspor **PNG** dengan nama `03-robustness-UC03.png`, dan simpan file sumbernya dengan nama yang sama (misalnya `.drawio`, `.pen`, atau `.puml`, sesuai alat yang kamu pakai).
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
- **Lingkaran entity kira-kira 110 × 80 px**, sama dengan diagram UC-04, supaya nama terbaca utuh di dalamnya dengan huruf 12 px.
- Nama elemen: Arial/Helvetica 12 px **tebal**. Nama panjang dipecah jadi dua baris, seperti di tabel bagian 3.
- Label garis: Arial/Helvetica 11 px biasa, dengan latar putih sehingga garis terputus di belakang teks.
- Semua garis **siku-siku** (orthogonal), tidak miring.
- **Garis utuh** untuk alur utama; **garis putus-putus** (pola sekitar 8 px garis, 4 px jeda) untuk alur gagal.
- Kepala panah segitiga **terisi**, di ujung tujuan.

## 3. Elemen (total 9 simbol)

Pakai nama **persis** seperti di kolom "Nama di gambar". Tanda `↵` berarti pindah baris.

| ID | Jenis | Nama di gambar |
|---|---|---|
| A1 | Aktor | Kaprodi (kiri) |
| A2 | Aktor | Kaprodi (kanan) — aktor yang sama, digambar lagi supaya alur terbaca kiri ke kanan |
| B1 | Boundary | Form CPL |
| B2 | Boundary | Daftar CPL |
| C1 | Control | Validasi isian ↵ CPL |
| C2 | Control | Periksa aturan ↵ CPL |
| C3 | Control | Simpan ↵ CPL |
| E1 | Entity | Curriculum |
| E2 | Entity | Cpl |

Nama entity sengaja dalam bahasa Inggris dan ditulis persis seperti nama kelas di kode (`Cpl`, bukan `CPL`). Jangan diterjemahkan.

## 4. Tata letak

Satu baris alur, dari kiri ke kanan, sama seperti diagram 1. Koordinat di bawah adalah titik tengah simbol, perkiraan dalam px. Geser sedikit boleh, asal susunannya sama.

**Judul baris** (teks abu-abu tua, 12 px tebal, rata kiri):
- "Tambahkan CPL pada kurikulum" di (130, 90)

**Baris alur** (garis utama di y = 360)

| Elemen | x | y |
|---|---|---|
| E1 Curriculum | 600 | 170 |
| E2 Cpl | 960 | 170 |
| A1 Kaprodi | 150 | 360 |
| B1 | 380 | 360 |
| C1 | 600 | 360 |
| C2 | 840 | 360 |
| C3 | 1080 | 360 |
| B2 | 1320 | 360 |
| A2 Kaprodi | 1560 | 360 |

E1 Curriculum tepat di atas C1, sehingga garisnya tegak lurus. E2 Cpl di antara C2 dan C3, karena keduanya menyambung ke sana.

**Alur gagal**: garis putus-putus berjalan di bawah baris, bertingkat seperti di diagram 1. Yang dari control paling dekat berada di lajur paling atas.
- Lajur y = 470 (dari C1), y = 540 (dari C2), y = 610 (dari C3), semuanya kembali naik ke B1.

Sketsa kasar:

```
 Tambahkan CPL pada kurikulum
                           (Curriculum)              (Cpl)
                                ▲                  ▲       ▲
 Kaprodi ──▶ [B1 Form CPL] ─▶ (C1) ──────────▶ (C2) ───────▶ (C3) ─▶ [B2 Daftar CPL] ──▶ Kaprodi
                 ▲  ▲  ▲        ¦                ¦             ¦
                 ¦  ¦  └ - - - -┘                ¦             ¦
                 ¦  └ - - - - - - - - - - - - - -┘             ¦
                 └ - - - - - - - - - - - - - - - - - - - - - - ┘
```

## 5. Sambungan (total 12 garis)

Arah panah selalu **dari** kolom pertama **ke** kolom kedua. Label ditulis **persis**.

### Garis utuh (9)

| # | Dari | Ke | Label | Rute |
|---|---|---|---|---|
| 1 | A1 Kaprodi | B1 | pilih kurikulum, isi kode, ↵ pernyataan, dan versi | Mendatar |
| 2 | B1 | C1 | kirim isian | Mendatar |
| 3 | C1 | E1 Curriculum | cek kurikulum ada | Tegak lurus ke atas |
| 4 | C1 | C2 | pemeriksaan aturan | Mendatar |
| 5 | C2 | E2 Cpl | cek kode belum dipakai ↵ di kurikulum dan versi ini | Naik dari C2, lalu belok kanan masuk ke sisi kiri Cpl |
| 6 | C2 | C3 | sesuai | Mendatar |
| 7 | C3 | E2 Cpl | simpan CPL baru | Naik dari C3, lalu belok kiri masuk ke sisi kanan Cpl |
| 8 | C3 | B2 | berhasil | Mendatar |
| 9 | B2 | A2 Kaprodi | tampilkan konfirmasi | Mendatar |

### Garis putus-putus (3)

| # | Dari | Ke | Label | Lajur |
|---|---|---|---|---|
| 10 | C1 | B1 | isian / kurikulum tidak valid | y = 470 |
| 11 | C2 | B1 | kode CPL sudah dipakai | y = 540 |
| 12 | C3 | B1 | gagal simpan: tampilkan pesan galat | y = 610 |

## 6. Larangan

Larangan ini melanggar aturan Rosenberg atau mengubah isi:

1. **Jangan sambungkan Cpl ke Curriculum**, meskipun di database CPL menempel pada kurikulum. Entity hanya boleh terhubung ke control.
2. **Jangan sambungkan Kaprodi ke control atau entity.** Kaprodi hanya terhubung ke boundary.
3. **Jangan sambungkan boundary ke entity.** Form CPL tidak boleh langsung ke Cpl.
4. **Jangan sambungkan B2 Daftar CPL ke B1 Form CPL.** Boundary ↔ boundary dilarang.
5. **Jangan menambah langkah kedua** seperti "Aktifkan CPL" atau "Setujui CPL". Teks use case UC-03 tidak memuatnya. Bedanya dengan diagram UC-04: di sana persetujuan adalah langkah tertulis di teks use case.
6. **Jangan menambah entity `AppUser` atau `Program`.** CPL tidak menunjuk program studi. Kolom pemilik tidak digambar, sama seperti pemilik kurikulum di diagram 1.
7. **Jangan menambah aturan** seperti "kode CPL harus berformat CPL-xx", "kurikulum harus berstatus Approved", "jumlah CPL maksimal", atau "pernyataan minimal sekian kata". Aturan itu tidak ada di kode.
8. **Jangan memakai label pesan yang dikarang**, misalnya `"CPL gagal disimpan"` seperti gaya diagram 1. Pakai "tampilkan pesan galat".
9. **Jangan memberi judul besar di kanvas** dan jangan menulis label seperti "INTERAKSI & KONTROL" (ada di diagram 1, jangan ditiru). Cukup satu judul baris di bagian 4.
10. **Jangan memberi warna.** Hitam putih saja.

## 7. Cek sebelum menyerahkan

Hitung di gambarmu:
- [ ] 2 simbol Kaprodi, 2 boundary, 3 control, 2 entity. Total 9 simbol.
- [ ] 9 garis utuh dan 3 garis putus-putus, total 12.
- [ ] Setiap garis dari atau ke Kaprodi berujung di boundary.
- [ ] Setiap garis dari atau ke entity berujung di control.
- [ ] Tidak ada garis boundary ↔ boundary, boundary ↔ entity, atau entity ↔ entity.
- [ ] Semua nama elemen dan label garis sama persis dengan bagian 3 dan 5.
- [ ] Nama entity terbaca utuh di dalam lingkarannya.
- [ ] Tidak ada garis yang menyilang garis lain.
- [ ] Label tidak menimpa simbol atau label lain.
- [ ] PNG terbaca jelas saat diperbesar 100%.

## 8. Referensi topologi (PlantUML)

Kalau kamu memakai PlantUML, mulai dari kode ini. Di PlantUML, Kaprodi otomatis hanya muncul sekali, dan itu tetap benar; jumlah garisnya tetap 12. Kalau kamu memakai alat gambar lain, pakai kode ini hanya untuk mengecek bahwa sambungannya sama.

```plantuml
@startuml 03-robustness-UC03
' Robustness diagram -- ICONIX langkah 2
' Use case: UC-03 Kelola CPL (K-04)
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

boundary "Form CPL" as B1
boundary "Daftar CPL" as B2

control "Validasi isian\nCPL" as C1
control "Periksa aturan\nCPL" as C2
control "Simpan\nCPL" as C3

entity "Curriculum" as E1
entity "Cpl" as E2

' Tambahkan CPL pada kurikulum
KP --> B1 : pilih kurikulum, isi kode,\npernyataan, dan versi
B1 --> C1 : kirim isian
C1 --> E1 : cek kurikulum ada
C1 --> C2 : pemeriksaan aturan
C2 --> E2 : cek kode belum dipakai\ndi kurikulum dan versi ini
C2 --> C3 : sesuai
C3 --> E2 : simpan CPL baru
C3 --> B2 : berhasil
B2 --> KP : tampilkan konfirmasi
C1 ..> B1 : isian / kurikulum tidak valid
C2 ..> B1 : kode CPL sudah dipakai
C3 ..> B1 : gagal simpan:\ntampilkan pesan galat
@enduml
```

## 9. Dasar isi (sekadar info, jangan diubah dan jangan digambar)

- **Teks use case:** `obe-django/docs/iconix/02-spesifikasi-use-case.md`, bagian UC-03.
  1. Kaprodi menuliskan kode dan pernyataan CPL.
  2. Sistem mengikat CPL pada kurikulum yang dipilih.

  Langkah 2 tidak menjadi baris kedua. Pengikatan itu terjadi di penyimpanan yang sama: kolom `curriculum_id` ikut tersimpan pada baris CPL. Karena itu diagram ini hanya satu baris, seperti diagram 1. Di analisis kebutuhan Kaprodi, use case ini adalah **K-04 Membuat CPL**.
- **Aturan yang benar-benar ada di kode** (`obe-django/obe/models.py`, `class Cpl`):
  - Semua kolom wajib diisi: `curriculum`, `code`, `statement`, `version`, `status`, `owner`.
  - `curriculum` harus menunjuk kurikulum yang ada (Validasi isian).
  - Kombinasi `curriculum` + `code` + `version` unik (Periksa aturan).
  - Form admin tidak menambah aturan khusus untuk CPL (`DomainForm.clean` hanya punya aturan untuk nilai, RPS, dan CQI).
  - Setelah status menjadi `Active` atau `Approved`, baris CPL tidak bisa diubah lagi (`obe-django/obe/admin.py`, `VERSIONED` dan `frozen`).
- **Data sekarang:** 19 CPL, semuanya versi 1. KUR-2020 punya 12, KUR-2024 punya 3, KUR-POIN punya 4. Statusnya `Active` (15) dan `Approved` (4).
- **Catatan untuk pemilik dokumen, bukan untuk digambar:**
  - Teks UC-03 tidak menyebut kolom status, padahal kolom itu wajib dan menentukan kapan CPL terkunci. Data juga memakai dua kata untuk keadaan yang sama (`Active` dan `Approved`). Sebaiknya teks UC-03 diperbarui lebih dulu bila status perlu masuk diagram.
  - Kode tidak memeriksa status kurikulum tujuan, jadi CPL tetap bisa ditambahkan ke kurikulum yang sudah `Approved`.
