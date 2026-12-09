# Brief: gambar robustness diagram UC-12 (draf) — Tetapkan ambang dan target CPL

Tugasmu hanya **menggambar**. Isi diagram (elemen, nama, sambungan, label) sudah final dan sudah diperiksa terhadap aturan robustness diagram Rosenberg (ICONIX), terhadap pengetahuan domain (`../MASTER-CONTEXT-SEQUENCE.md` v2), dan terhadap kode. **Jangan menambah, menghapus, atau mengganti nama apa pun.** Kalau ada yang tidak jelas, tanyakan, jangan menebak.

Ini robustness diagram **keenam** dan terakhir milik Kaprodi. Nomor robustness mengikuti nomor kebutuhan K:

| No. | Kebutuhan | Isi | Brief |
|---|---|---|---|
| 1 | K-01 | Tambah kurikulum | gambar pengguna (`referensi-diagram-1.png`) |
| 2 | K-02 | Daftarkan mata kuliah | `../brief-robustness-UC02/`, baris 1 |
| 3 | K-03 | Tempatkan mata kuliah pada kurikulum | `../brief-robustness-UC02/`, baris 2 |
| 4 | K-04 | Tambahkan CPL | `../brief-robustness-UC03/` |
| 5 | K-05 | Usulkan dan setujui bobot CPL–mata kuliah | `../brief-robustness-UC04/` |
| 6 | K-06 | Tetapkan ambang dan target CPL | **brief ini** |
| tambahan | K-01 | Aktifkan kurikulum | `../brief-robustness-UC01-aktivasi/` |

Diagram ini mewujudkan kebutuhan **K-06 Menetapkan ambang dan target CPL**. K-06 belum punya teks use case di `02-spesifikasi-use-case.md`, jadi teksnya disusun di bagian 0 sebagai **draf UC-12**. **Draf itu harus disetujui pemilik dokumen sebelum diagram dianggap final.**

Acuan gaya di folder ini:
- `referensi-diagram-1.png`: UC-01 Tambah Kurikulum. **Susunannya paling mirip**: satu baris alur, Kaprodi di kiri dan kanan.
- `referensi-diagram-2.png`: UC-02 langkah 2. Dipakai sebagai acuan satu control yang membaca beberapa entity sekaligus.

---

## 0. Teks use case (draf UC-12)

Bagian ini untuk pemilik dokumen, **bukan untuk digambar**. Setelah disetujui, salin ke `02-spesifikasi-use-case.md`.

**UC-12 — Tetapkan ambang dan target CPL**

**Aktor:** Kaprodi
**Tujuan:** Menetapkan nilai minimal yang harus dicapai seorang mahasiswa (ambang) dan persentase mahasiswa yang harus mencapainya (target) untuk satu CPL pada satu periode akademik.

**Prakondisi:** CPL sudah ada (UC-03). Periode akademik dan kebijakan formula program studi sudah terdaftar.

**Alur utama**
1. Kaprodi memilih CPL, periode akademik, dan kebijakan formula, lalu mengisi ambang dan target.
2. Sistem memastikan isian lengkap dan CPL, periode, serta kebijakan formula ada.
3. Sistem memeriksa bahwa ambang dan target bernilai 0–100 dan CPL itu belum punya target pada periode yang sama.
4. Sistem menyimpan ambang dan target beserta penetapnya.
5. Sistem menampilkan Daftar Ambang dan Target CPL beserta konfirmasi.

**Alur alternatif**
- A1. Isian tidak lengkap, atau CPL, periode, atau kebijakan formula tidak ada (langkah 2): form ditampilkan ulang dengan pesan galat.
- A2. Nilai di luar 0–100, atau CPL sudah punya target pada periode itu (langkah 3): form ditampilkan ulang dengan pesan galat.
- A3. Penyimpanan gagal (langkah 4): form ditampilkan ulang dengan pesan galat.

**Pascakondisi:** Capaian CPL pada periode itu dapat dinilai: tiap mahasiswa dibandingkan dengan ambang, dan program studi dibandingkan dengan target.

**Aturan**

| Aturan | Sumber | Status |
|---|---|---|
| R-16 Ambang menilai mahasiswa; target menilai program studi | [B] [D] | pasti |
| R-17 Ambang dan target ditetapkan per CPL per periode akademik | [B] [I] | pasti |
| R-18 Ambang dan target mengacu pada kebijakan formula program studi | [I] | perlu konfirmasi |
| Satu CPL hanya punya satu ambang dan target pada satu periode | turunan R-17, dan perbaikan S-03 | perlu konfirmasi |
| Ambang dan target bernilai 0–100 | [D]: nilai CPL berskala 0–100, dan target adalah persentase | perlu konfirmasi |
| Penetap dicatat | [I] (kolom `set_by` dan `set_at`) | pasti |

**Di luar lingkup UC-12:** mengubah ambang dan target yang sudah ditetapkan, dan target untuk CPMK (R-19).

---

## 1. Hasil yang diminta

- Satu diagram, kanvas putih, kira-kira **1760 × 720 px** (landscape).
- Ekspor **PNG** dengan nama `03-robustness-UC12.png`, dan simpan file sumbernya dengan nama yang sama (misalnya `.drawio`, `.pen`, atau `.puml`).
- Simpan di `obe-django/docs/iconix/`.

## 2. Notasi (simbol Rosenberg)

| Elemen | Simbol | Letak nama |
|---|---|---|
| Aktor | Stick figure | Di bawah simbol |
| Boundary | Lingkaran dengan garis tegak pendek di sisi kiri, disambung garis mendatar pendek (bentuk ⊢○) | Di bawah simbol |
| Control | Lingkaran dengan kepala panah kecil (chevron) di tepi atas | Di bawah simbol |
| Entity | Lingkaran dengan garis mendatar menempel di bagian bawah | **Di dalam** lingkaran |

Ukuran dan gaya:
- Lingkaran boundary dan control kira-kira 70 × 75 px; lingkaran entity kira-kira 110 × 80 px supaya `FormulaPolicy` dan `OutcomeTarget` muat dengan huruf 12 px. Garis hitam 1,5 px, tanpa isi warna, tanpa bayangan.
- Nama elemen: Arial/Helvetica 12 px **tebal**. Nama panjang dipecah jadi dua baris, seperti di tabel bagian 3.
- Label garis: Arial/Helvetica 11 px biasa, dengan latar putih sehingga garis terputus di belakang teks.
- Semua garis **siku-siku** (orthogonal), tidak miring.
- **Garis utuh** untuk alur utama; **garis putus-putus** (sekitar 8 px garis, 4 px jeda) untuk alur gagal.
- Kepala panah segitiga **terisi**, di ujung tujuan.

## 3. Elemen (total 11 simbol)

Pakai nama **persis** seperti di kolom "Nama di gambar". Tanda `↵` berarti pindah baris.

| ID | Jenis | Nama di gambar |
|---|---|---|
| A1 | Aktor | Kaprodi (kiri) |
| A2 | Aktor | Kaprodi (kanan) — aktor yang sama, digambar lagi supaya alur terbaca kiri ke kanan |
| B1 | Boundary | Form Ambang ↵ dan Target CPL |
| B2 | Boundary | Daftar Ambang ↵ dan Target CPL |
| C1 | Control | Validasi isian ↵ target |
| C2 | Control | Periksa aturan ↵ target |
| C3 | Control | Simpan ↵ target |
| E1 | Entity | Cpl |
| E2 | Entity | Period |
| E3 | Entity | FormulaPolicy |
| E4 | Entity | OutcomeTarget |

Nama entity sengaja dalam bahasa Inggris dan ditulis persis seperti nama kelas di kode (`Cpl`, bukan `CPL`). Jangan diterjemahkan.

## 4. Tata letak

Satu baris alur, dari kiri ke kanan. Koordinat adalah titik tengah simbol, perkiraan dalam px. Geser sedikit boleh, asal susunannya sama.

**Judul baris** (teks abu-abu tua, 12 px tebal, rata kiri):
- "Tetapkan ambang dan target CPL" di (130, 90)

**Baris alur** (garis utama di y = 360)

| Elemen | x | y |
|---|---|---|
| E1 Cpl | 450 | 170 |
| E2 Period | 600 | 170 |
| E3 FormulaPolicy | 750 | 170 |
| E4 OutcomeTarget | 1020 | 170 |
| A1 Kaprodi | 150 | 360 |
| B1 | 380 | 360 |
| C1 | 600 | 360 |
| C2 | 900 | 360 |
| C3 | 1140 | 360 |
| B2 | 1380 | 360 |
| A2 Kaprodi | 1620 | 360 |

E2 Period tepat di atas C1. E1 Cpl di kiri atasnya dan E3 FormulaPolicy di kanan atasnya, karena ketiganya dibaca C1. E4 OutcomeTarget di antara C2 dan C3, karena keduanya menyambung ke sana.

**Alur gagal**: garis putus-putus berjalan di bawah baris, bertingkat. Yang dari control paling dekat berada di lajur paling atas.
- Lajur y = 470 (dari C1), y = 540 (dari C2), y = 610 (dari C3), semuanya kembali naik ke B1.

Sketsa kasar:

```
 Tetapkan ambang dan target CPL
               (Cpl)  (Period)  (FormulaPolicy)        (OutcomeTarget)
                 ▲       ▲        ▲                     ▲           ▲
                 └───────┼────────┘                     │           │
 Kaprodi ──▶ [B1 Form] ─▶ (C1) ───────────────▶ (C2) ───┘   (C3) ───┘ ─▶ [B2 Daftar] ──▶ Kaprodi
                ▲  ▲  ▲     ¦                     ¦           ¦
                ¦  ¦  └ - - ┘                     ¦           ¦
                ¦  └ - - - - - - - - - - - - - - -┘           ¦
                └ - - - - - - - - - - - - - - - - - - - - - - ┘
```

## 5. Sambungan (total 14 garis)

Arah panah selalu **dari** kolom pertama **ke** kolom kedua. Label ditulis **persis**.

### Garis utuh (11)

| # | Dari | Ke | Label | Rute |
|---|---|---|---|---|
| 1 | A1 Kaprodi | B1 | pilih CPL, periode, dan ↵ kebijakan formula; ↵ isi ambang dan target | Mendatar |
| 2 | B1 | C1 | kirim isian | Mendatar |
| 3 | C1 | E1 Cpl | cek CPL ada | Naik dari C1, belok kiri, lalu naik ke Cpl |
| 4 | C1 | E2 Period | cek periode ada | Tegak lurus ke atas |
| 5 | C1 | E3 FormulaPolicy | cek kebijakan ↵ formula ada | Naik dari C1, belok kanan, lalu naik ke FormulaPolicy |
| 6 | C1 | C2 | pemeriksaan aturan | Mendatar |
| 7 | C2 | E4 OutcomeTarget | cek CPL belum punya target ↵ di periode ini | Naik dari C2, lalu belok kanan masuk ke sisi kiri OutcomeTarget |
| 8 | C2 | C3 | sesuai | Mendatar |
| 9 | C3 | E4 OutcomeTarget | simpan ambang dan target | Naik dari C3, lalu belok kiri masuk ke sisi kanan OutcomeTarget |
| 10 | C3 | B2 | berhasil | Mendatar |
| 11 | B2 | A2 Kaprodi | tampilkan konfirmasi | Mendatar |

Garis #3, #4, dan #5 keluar dari bagian atas C1 berdampingan. Beri jarak kira-kira 15 px antartitik keluarnya supaya ketiganya tidak menumpuk. Label boleh digeser ke samping garisnya asal tidak menimpa simbol.

### Garis putus-putus (3)

| # | Dari | Ke | Label | Lajur |
|---|---|---|---|---|
| 12 | C1 | B1 | isian / CPL / periode / ↵ kebijakan tidak valid | y = 470 |
| 13 | C2 | B1 | nilai di luar 0–100 atau ↵ target sudah ada | y = 540 |
| 14 | C3 | B1 | gagal simpan: tampilkan pesan galat | y = 610 |

## 6. Larangan

1. **Jangan sambungkan OutcomeTarget ke Cpl, Period, atau FormulaPolicy**, meskipun di database mereka berelasi. Entity hanya boleh terhubung ke control.
2. **Jangan sambungkan Kaprodi ke control atau entity.** Kaprodi hanya terhubung ke boundary.
3. **Jangan sambungkan boundary ke entity.** Form tidak boleh langsung ke OutcomeTarget.
4. **Jangan sambungkan B2 ke B1.** Boundary ↔ boundary dilarang.
5. **Jangan menambah entity `Cpmk`.** UC-12 hanya untuk CPL; target CPMK di luar lingkup.
6. **Jangan menambah entity `AppUser`.** Penetap dicatat otomatis saat simpan, sama seperti pemilik kurikulum di diagram 1 yang juga tidak digambar.
7. **Jangan menambah langkah "ubah target" atau "setujui target".** Teks use case tidak memuatnya.
8. **Jangan menambah aturan** seperti "ambang harus 70", "target minimal 75", atau "ambang sama dengan kebijakan formula". Itu masih pertanyaan terbuka (bagian 9).
9. **Jangan menghitung capaian di diagram ini.** Membandingkan nilai mahasiswa dengan ambang adalah tugas use case lain (UC-09 dan UC-10).
10. **Jangan memakai label pesan yang dikarang.** Untuk gagal simpan, pakai "tampilkan pesan galat".
11. **Jangan memberi judul besar di kanvas** dan **jangan memberi warna.**

## 7. Cek sebelum menyerahkan

- [ ] 2 simbol Kaprodi, 2 boundary, 3 control, 4 entity. Total 11 simbol.
- [ ] 11 garis utuh dan 3 garis putus-putus, total 14.
- [ ] C1 menyambung ke tiga entity: Cpl, Period, FormulaPolicy.
- [ ] Setiap garis dari atau ke Kaprodi berujung di boundary.
- [ ] Setiap garis dari atau ke entity berujung di control.
- [ ] Tidak ada garis boundary ↔ boundary, boundary ↔ entity, atau entity ↔ entity.
- [ ] Semua nama elemen dan label garis sama persis dengan bagian 3 dan 5.
- [ ] `FormulaPolicy` dan `OutcomeTarget` terbaca utuh di dalam lingkarannya.
- [ ] Tidak ada garis yang menyilang garis lain.
- [ ] Label tidak menimpa simbol atau label lain.
- [ ] PNG terbaca jelas saat diperbesar 100%.

## 8. Referensi topologi (PlantUML)

Kalau kamu memakai PlantUML, mulai dari kode ini. Di PlantUML, Kaprodi otomatis hanya muncul sekali, dan itu tetap benar; jumlah garisnya tetap 14. Kalau kamu memakai alat gambar lain, pakai kode ini hanya untuk mengecek bahwa sambungannya sama.

```plantuml
@startuml 03-robustness-UC12
' Robustness diagram -- ICONIX langkah 2
' Use case: UC-12 (draf) Tetapkan ambang dan target CPL (K-06)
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

boundary "Form Ambang\ndan Target CPL" as B1
boundary "Daftar Ambang\ndan Target CPL" as B2

control "Validasi isian\ntarget" as C1
control "Periksa aturan\ntarget" as C2
control "Simpan\ntarget" as C3

entity "Cpl" as E1
entity "Period" as E2
entity "FormulaPolicy" as E3
entity "OutcomeTarget" as E4

' Tetapkan ambang dan target CPL
KP --> B1 : pilih CPL, periode, dan\nkebijakan formula;\nisi ambang dan target
B1 --> C1 : kirim isian
C1 --> E1 : cek CPL ada
C1 --> E2 : cek periode ada
C1 --> E3 : cek kebijakan\nformula ada
C1 --> C2 : pemeriksaan aturan
C2 --> E4 : cek CPL belum punya target\ndi periode ini
C2 --> C3 : sesuai
C3 --> E4 : simpan ambang dan target
C3 --> B2 : berhasil
B2 --> KP : tampilkan konfirmasi
C1 ..> B1 : isian / CPL / periode /\nkebijakan tidak valid
C2 ..> B1 : nilai di luar 0–100 atau\ntarget sudah ada
C3 ..> B1 : gagal simpan:\ntampilkan pesan galat
@enduml
```

## 9. Dasar isi (sekadar info, jangan diubah dan jangan digambar)

Label sumber mengikuti master context: **[B]** dokumen kebutuhan atau use case, **[P]** keputusan pembimbing, **[D]** konsep domain, **[I]** hanya ada di implementasi.

- **Arti istilah** (glosarium master context 5.1):
  - **Ambang**: nilai minimal agar seorang **mahasiswa** dinyatakan menguasai CPL.
  - **Target**: persentase mahasiswa yang harus mencapai ambang agar **program studi** dinyatakan berhasil.
  - Contoh: ambang 70, target 75 berarti "CPL-1 tercapai bila minimal 75% mahasiswa mendapat nilai CPL-1 ≥ 70".
- **Di kode sekarang** (`obe-django`, pelengkap):
  - `OutcomeTarget` (`obe/models.py`, `class OutcomeTarget`): `period`, `cpl` atau `cpmk` (salah satu saja, `outcome_target_check_0`), `formula`, `threshold` (ambang), `target_percent` (target), `set_by`, `set_at`. Semua wajib kecuali `cpl` dan `cpmk`.
  - **Tidak ada** batasan keunikan CPL + periode dan **tidak ada** batasan rentang 0–100. Keduanya diusulkan di rancangan (S-03).
  - Begitu dibuat, baris langsung dikunci permanen (`obe/admin.py`, `frozen` memperlakukan `outcome_target` selalu terkunci). Tidak ada jalan koreksi (S-03).
  - Form hanya bisa dibuka superuser di Django Admin (S-01).
- **Data sekarang:** 197 baris target; 50 untuk CPL dan 147 untuk CPMK. Ke-50 target CPL tidak ada yang kembar per periode. Ambang 70 di 42 baris dan 60 di 8 baris; target selalu 75. Kebijakan formula yang ada hanya satu (`WEIGHTED-ATTAINMENT`, ambang 70, target 75).
- **Pertanyaan terbuka untuk Kaprodi atau pembimbing** (tidak digambar):
  1. Apakah ambang dan target per CPL boleh berbeda dari angka di kebijakan formula? Data sekarang punya ambang 60 dan 70 sekaligus (S-04).
  2. Apakah kebijakan formula dipilih Kaprodi, atau sistem memakai kebijakan yang sedang berlaku?
  3. Bagaimana memperbaiki ambang atau target yang salah ketik? Di kode sekarang tidak bisa sama sekali.
  4. Siapa yang menetapkan target CPMK: Kaprodi atau Dosen Pengampu?
