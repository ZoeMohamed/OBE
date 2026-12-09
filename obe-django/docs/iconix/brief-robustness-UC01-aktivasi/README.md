# Brief: gambar robustness diagram UC-01 langkah 3 — Aktifkan kurikulum

Tugasmu hanya **menggambar**. Isi diagram (elemen, nama, sambungan, label) sudah final dan sudah diperiksa terhadap aturan robustness diagram Rosenberg (ICONIX), terhadap pengetahuan domain (`../MASTER-CONTEXT-SEQUENCE.md` v2), dan terhadap kode. **Jangan menambah, menghapus, atau mengganti nama apa pun.** Kalau ada yang tidak jelas, tanyakan, jangan menebak.

Ini robustness **tambahan untuk K-01**, pelengkap robustness 1 (Tambah kurikulum). Ia tidak memakai nomor 1–6, karena nomor itu mengikuti nomor kebutuhan K-01 sampai K-06.

Diagram ini menutup celah yang tercatat di master context bagian 7: **langkah 3 UC-01, "Kaprodi mengaktifkan kurikulum", belum tercakup diagram apa pun.**

Acuan gaya di folder ini:
- `referensi-diagram-1.png`: UC-01 Tambah Kurikulum. **Susunannya paling mirip**: satu baris alur, Kaprodi di kiri dan kanan.
- `referensi-diagram-2.png`: UC-02 langkah 2. Dipakai hanya sebagai acuan bentuk simbol dan label.

---

## 1. Hasil yang diminta

- Satu diagram, kanvas putih, kira-kira **1620 × 640 px** (landscape).
- Ekspor **PNG** dengan nama `03-robustness-UC01-aktivasi.png`, dan simpan file sumbernya dengan nama yang sama (misalnya `.drawio`, `.pen`, atau `.puml`).
- Simpan di `obe-django/docs/iconix/`.

## 2. Notasi (simbol Rosenberg)

| Elemen | Simbol | Letak nama |
|---|---|---|
| Aktor | Stick figure | Di bawah simbol |
| Boundary | Lingkaran dengan garis tegak pendek di sisi kiri, disambung garis mendatar pendek (bentuk ⊢○) | Di bawah simbol |
| Control | Lingkaran dengan kepala panah kecil (chevron) di tepi atas | Di bawah simbol |
| Entity | Lingkaran dengan garis mendatar menempel di bagian bawah | **Di dalam** lingkaran |

Ukuran dan gaya:
- Lingkaran boundary dan control kira-kira 70 × 75 px; lingkaran entity kira-kira 110 × 80 px. Garis hitam 1,5 px, tanpa isi warna, tanpa bayangan.
- Nama elemen: Arial/Helvetica 12 px **tebal**. Nama panjang dipecah jadi dua baris, seperti di tabel bagian 3.
- Label garis: Arial/Helvetica 11 px biasa, dengan latar putih sehingga garis terputus di belakang teks.
- Semua garis **siku-siku** (orthogonal), tidak miring.
- **Garis utuh** untuk alur utama; **garis putus-putus** (sekitar 8 px garis, 4 px jeda) untuk alur gagal.
- Kepala panah segitiga **terisi**, di ujung tujuan.

## 3. Elemen (total 7 simbol)

Pakai nama **persis** seperti di kolom "Nama di gambar". Tanda `↵` berarti pindah baris.

| ID | Jenis | Nama di gambar |
|---|---|---|
| A1 | Aktor | Kaprodi (kiri) |
| A2 | Aktor | Kaprodi (kanan) — aktor yang sama, digambar lagi supaya alur terbaca kiri ke kanan |
| B1 | Boundary | Form Aktivasi ↵ Kurikulum |
| B2 | Boundary | Daftar Kurikulum |
| C1 | Control | Periksa status ↵ kurikulum |
| C2 | Control | Simpan ↵ aktivasi |
| E1 | Entity | Curriculum |

`Daftar Kurikulum` adalah boundary yang sama dengan diagram 1. `Curriculum` ditulis persis seperti nama kelas, jangan diterjemahkan.

## 4. Tata letak

Satu baris alur, dari kiri ke kanan. Koordinat adalah titik tengah simbol, perkiraan dalam px.

**Judul baris** (teks abu-abu tua, 12 px tebal, rata kiri):
- "Aktifkan kurikulum" di (130, 90)

**Baris alur** (garis utama di y = 360)

| Elemen | x | y |
|---|---|---|
| E1 Curriculum | 800 | 170 |
| A1 Kaprodi | 150 | 360 |
| B1 | 380 | 360 |
| C1 | 640 | 360 |
| C2 | 960 | 360 |
| B2 | 1240 | 360 |
| A2 Kaprodi | 1480 | 360 |

E1 Curriculum berada di tengah antara C1 dan C2, karena keduanya menyambung ke sana.

**Alur gagal**: garis putus-putus berjalan di bawah baris, bertingkat. Yang dari control paling dekat berada di lajur paling atas.
- Lajur y = 470 (dari C1) dan y = 540 (dari C2), keduanya kembali naik ke B1.

Sketsa kasar:

```
 Aktifkan kurikulum
                                  (Curriculum)
                                  ▲          ▲
 Kaprodi ──▶ [B1 Form Aktivasi] ─▶ (C1) ─────────▶ (C2) ─▶ [B2 Daftar Kurikulum] ──▶ Kaprodi
                  ▲  ▲              ¦                ¦
                  ¦  └ - - - - - - -┘                ¦
                  └ - - - - - - - - - - - - - - - - -┘
```

## 5. Sambungan (total 9 garis)

Arah panah selalu **dari** kolom pertama **ke** kolom kedua. Label ditulis **persis**.

### Garis utuh (7)

| # | Dari | Ke | Label | Rute |
|---|---|---|---|---|
| 1 | A1 Kaprodi | B1 | pilih kurikulum, ↵ tekan Aktifkan | Mendatar |
| 2 | B1 | C1 | kirim permintaan aktivasi | Mendatar |
| 3 | C1 | E1 Curriculum | cek kurikulum ↵ belum aktif | Naik dari C1, lalu belok kanan masuk ke sisi kiri Curriculum |
| 4 | C1 | C2 | sesuai | Mendatar |
| 5 | C2 | E1 Curriculum | tandai kurikulum aktif | Naik dari C2, lalu belok kiri masuk ke sisi kanan Curriculum |
| 6 | C2 | B2 | berhasil | Mendatar |
| 7 | B2 | A2 Kaprodi | tampilkan konfirmasi | Mendatar |

### Garis putus-putus (2)

| # | Dari | Ke | Label | Lajur |
|---|---|---|---|---|
| 8 | C1 | B1 | kurikulum sudah aktif | y = 470 |
| 9 | C2 | B1 | gagal simpan: tampilkan pesan galat | y = 540 |

## 6. Larangan

1. **Jangan sambungkan Kaprodi ke control atau entity.** Kaprodi hanya terhubung ke boundary.
2. **Jangan sambungkan boundary ke entity.** Form Aktivasi Kurikulum tidak boleh langsung ke Curriculum.
3. **Jangan sambungkan B2 Daftar Kurikulum ke B1 Form Aktivasi Kurikulum.** Boundary ↔ boundary dilarang.
4. **Jangan menambah control "Validasi isian".** Kaprodi tidak mengisi apa pun, hanya memilih kurikulum dan menekan Aktifkan. Sama dengan langkah 2 diagram 3 (setujui bobot).
5. **Jangan menambah entity `Cpl`, `Course`, `CurriculumCourse`, atau `Program`.** Aktivasi tidak memeriksa isi kurikulum.
6. **Jangan menambah aturan** seperti "kurikulum harus sudah punya CPL atau mata kuliah", "hanya satu kurikulum aktif per program studi", atau "kurikulum lama otomatis dinonaktifkan". Aturan itu tidak ada di dokumen maupun kode; statusnya pertanyaan terbuka (bagian 9).
7. **Jangan menulis "Approved" atau "Active".** Pakai kata "aktif", sesuai teks use case.
8. **Jangan memakai label pesan yang dikarang.** Untuk gagal simpan, pakai "tampilkan pesan galat".
9. **Jangan memberi judul besar di kanvas.** Cukup satu judul baris di bagian 4.
10. **Jangan memberi warna.** Hitam putih saja.

## 7. Cek sebelum menyerahkan

- [ ] 2 simbol Kaprodi, 2 boundary, 2 control, 1 entity. Total 7 simbol.
- [ ] 7 garis utuh dan 2 garis putus-putus, total 9.
- [ ] Setiap garis dari atau ke Kaprodi berujung di boundary.
- [ ] Setiap garis dari atau ke entity berujung di control.
- [ ] Tidak ada garis boundary ↔ boundary, boundary ↔ entity, atau entity ↔ entity.
- [ ] Semua nama elemen dan label garis sama persis dengan bagian 3 dan 5.
- [ ] Nama entity terbaca utuh di dalam lingkarannya.
- [ ] Tidak ada garis yang menyilang garis lain.
- [ ] Label tidak menimpa simbol atau label lain.
- [ ] PNG terbaca jelas saat diperbesar 100%.

## 8. Referensi topologi (PlantUML)

Kalau kamu memakai PlantUML, mulai dari kode ini. Di PlantUML, Kaprodi otomatis hanya muncul sekali, dan itu tetap benar; jumlah garisnya tetap 9. Kalau kamu memakai alat gambar lain, pakai kode ini hanya untuk mengecek bahwa sambungannya sama.

```plantuml
@startuml 03-robustness-UC01-aktivasi
' Robustness diagram -- ICONIX langkah 2
' Use case: UC-01 Kelola kurikulum, langkah 3 Aktifkan kurikulum (K-01)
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

boundary "Form Aktivasi\nKurikulum" as B1
boundary "Daftar Kurikulum" as B2

control "Periksa status\nkurikulum" as C1
control "Simpan\naktivasi" as C2

entity "Curriculum" as E1

' Aktifkan kurikulum
KP --> B1 : pilih kurikulum,\ntekan Aktifkan
B1 --> C1 : kirim permintaan aktivasi
C1 --> E1 : cek kurikulum\nbelum aktif
C1 --> C2 : sesuai
C2 --> E1 : tandai kurikulum aktif
C2 --> B2 : berhasil
B2 --> KP : tampilkan konfirmasi
C1 ..> B1 : kurikulum sudah aktif
C2 ..> B1 : gagal simpan:\ntampilkan pesan galat
@enduml
```

## 9. Dasar isi (sekadar info, jangan diubah dan jangan digambar)

Label sumber mengikuti master context: **[B]** dokumen kebutuhan atau use case, **[P]** keputusan pembimbing, **[D]** konsep domain, **[I]** hanya ada di implementasi.

- **Teks use case** (`02-spesifikasi-use-case.md`, UC-01):
  1. Kaprodi membuat kurikulum dengan kode, versi, dan masa berlaku.
  2. Sistem menyimpan kurikulum berstatus belum aktif.
  3. **Kaprodi mengaktifkan kurikulum.** ← diagram ini

  Langkah 1–2 sudah digambar di diagram 1. Diagram ini sengaja terpisah karena terjadi di waktu yang berbeda dan dimulai oleh tindakan Kaprodi yang berbeda.
- **Aturan yang dipakai**

  | Aturan | Sumber | Dipakai di |
  |---|---|---|
  | Kurikulum baru berstatus belum aktif | [B] UC-01 langkah 2 | keadaan awal sebelum diagram ini |
  | Kurikulum aktif tidak diubah lagi; perubahan menuntut versi baru (R-03) | [B] [I] | C1 menolak kurikulum yang sudah aktif (garis #8) |
  | Pascakondisi: kurikulum dapat menampung CPL dan mata kuliah | [B] | alasan aktivasi **tidak** memeriksa CPL atau mata kuliah: keduanya diisi sesudah aktivasi |

- **Di kode sekarang** (`obe-django`, pelengkap):
  - Tidak ada tombol "Aktifkan". Superuser membuka baris kurikulum di Django Admin, mengetik status `Approved` atau `Active`, lalu menyimpan. Ini sama dengan masalah persetujuan bobot (S-07).
  - Begitu berstatus `Approved` atau `Active`, baris dikunci (`obe/admin.py`, `VERSIONED` dan `frozen`). Inilah yang diwakili C1.
  - Kolom `approved_at` (`obe/models.py`, `class Curriculum`) diisi manual. Di rancangan, tanggal aktif sebaiknya dicatat sistem saat "tandai kurikulum aktif".
  - Data sekarang: tiga kurikulum (KUR-2020, KUR-2024, KUR-POIN), ketiganya `Approved` dan milik program studi yang sama.
- **Pertanyaan terbuka untuk Kaprodi atau pembimbing** (tidak digambar):
  1. Apakah satu program studi boleh punya lebih dari satu kurikulum aktif? Data sekarang punya tiga sekaligus.
  2. Saat kurikulum baru diaktifkan, apakah kurikulum lama otomatis berhenti berlaku?
  3. Apakah "masa berlaku" di langkah 1 UC-01 ikut menentukan kapan kurikulum boleh diaktifkan? Analisis kebutuhan dan kode sama-sama tidak memuatnya.
  4. Teks UC-01 bilang kurikulum aktif "dapat menampung CPL dan mata kuliah", tetapi R-03 bilang kurikulum aktif "tidak diubah lagi". Tafsiran yang dipakai di sini: yang dikunci adalah data kurikulum itu sendiri (kode, versi, anggaran poin), bukan CPL dan mata kuliah di dalamnya. Perlu dikonfirmasi.
