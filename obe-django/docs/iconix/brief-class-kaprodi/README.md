# Brief: class diagram aktor Kaprodi

Versi 1 · 20 November 2026 · disusun menurut `../MASTER-CONTEXT-SEQUENCE.md` (v2) dan tujuh brief sequence Kaprodi.

Bagian 1–8 dan 10 adalah hasil analisis. **Agen ilustrator cukup mengikuti bagian 9.** Jangan menambah, menghapus, atau mengganti nama kelas, atribut, operasi, atau hubungan; kalau ada yang tidak jelas, kembalikan ke agen analisis.

---

## Bagian 1 — Identitas

| Butir | Isi |
|---|---|
| Aktor | Kaprodi |
| Kebutuhan | K-01 sampai K-06 |
| Tahap ICONIX | Langkah 4: memperbarui domain model menjadi class diagram, memakai operasi yang ditemukan di sequence diagram |
| Sumber operasi | `../brief-sequence-UC01/`, `../brief-sequence-UC01-aktivasi/`, `../brief-sequence-UC02/`, `../brief-sequence-UC03/`, `../brief-sequence-UC04/`, `../brief-sequence-UC12/` |
| Sumber atribut dan hubungan | Glosarium dan aturan bisnis master context (bagian 5–6), dilengkapi model `obe-django` (`obe/models.py`) |
| Hasil | **Dua diagram**: A. kelas entity (inti), B. kelas boundary (pelengkap) |

## Bagian 2 — Aturan Rosenberg yang dipakai

Acuan: Rosenberg dan Stephens, *Use Case Driven Object Modeling with UML: Theory and Practice* (2007), bab domain modeling, sequence diagram, dan critical design review.

1. **Class diagram adalah domain model yang diperbarui.** Nama kelas sama dengan glosarium, robustness, dan sequence. Tidak ada kelas baru yang tidak muncul di diagram sebelumnya.
2. **Setiap pesan di sequence menjadi operasi pada kelas penerimanya**, bukan pengirimnya. Contoh: Form CPL → Cpl `cek_kode_unik()` menjadi operasi milik `Cpl`.
3. **Pesan ke aktor tidak menjadi operasi**, karena aktor berada di luar sistem. **Pesan dari aktor** (aksi aktor, misalnya "isi …; tekan Simpan") juga tidak menjadi operasi; isiannya menjadi atribut form. Return message juga tidak menjadi operasi; hasilnya menjadi tipe kembalian.
4. **Control robustness tidak menjadi kelas.** Semua control sudah direalisasikan sebagai operasi di sequence.
5. **Operasi tingkat kelas** (`{kelas}` di sequence) ditulis `{static}` dan digarisbawahi. Operasi pembuat objek diberi `«create»`.
6. **Hubungan antarkelas digambar sebagai asosiasi dengan multiplicity.** Kolom kunci asing (`program_id`, `owner_id`, dan sebagainya) **tidak** ditulis sebagai atribut; hubungannya sudah diwakili garis asosiasi.
7. **Operasi yang muncul di beberapa sequence ditulis sekali.**
8. **Tidak ada kelas framework** (`DomainForm`, `DomainAdmin`, `ModelAdmin`).
9. **Atribut dibatasi** pada yang dipakai use case Kaprodi atau dibutuhkan aturan bisnisnya.

## Bagian 3 — Konvensi tambahan

| Kode | Konvensi |
|---|---|
| KC-1 | Nama kelas entity tetap memakai nama domain model berbahasa Inggris (KV-2). |
| KC-2 | Nama atribut berbahasa Indonesia, `snake_case`, **sama dengan nama parameter di sequence** (misalnya `kode`, `versi`, `anggaran_poin`). Pemetaan ke kolom `obe-django` ada di bagian 7. |
| KC-3 | Tipe dasar UML: `String`, `Integer`, `Decimal`, `Date`, `DateTime`, `Boolean`. |
| KC-4 | Atribut bertanda `-` (private), operasi bertanda `+` (public). |
| KC-5 | Tipe parameter tidak ditulis di gambar supaya label tetap terbaca. Tipenya mengikuti atribut bernama sama (`kode` → `String`) atau kelas bernama sama (`program` → `Program`). |
| KC-6 | Pemeriksaan dan `simpan()` mengembalikan `Boolean`, sesuai return "ya/tidak" di sequence. |

## Bagian 4 — Kelas entity (diagram A)

Kolom "Sumber" menyebut sequence dan nomor pesan asal operasi.

### Program

| Bagian | Isi | Sumber |
|---|---|---|
| Atribut | `- kode: String`, `- nama: String` | glosarium; model |
| Operasi | `+ cek_terdaftar(program): Boolean` `{static}` | UC-01 #3, UC-02 #3 |

### Curriculum

| Bagian | Isi | Sumber |
|---|---|---|
| Atribut | `- kode: String`, `- versi: Integer`, `- anggaran_poin: Decimal = 144`, `- status: StatusKurikulum = belum_aktif`, `- tanggal_aktif: DateTime [0..1]` | R-04; UC-01 langkah 2; aktivasi |
| Operasi | `+ cek_ada(kurikulum): Boolean` `{static}` | UC-02 #13, UC-03 #3 |
| | `+ cek_kode_unik(program, kode, versi): Boolean` `{static}` | UC-01 #4 |
| | `+ «create» buat(program, kode, versi, anggaran_poin, pemilik)` | UC-01 #5 |
| | `+ simpan(): Boolean` | UC-01 #6, aktivasi #4 |
| | `+ cek_belum_aktif(): Boolean` | aktivasi #2 |
| | `+ aktifkan()` | aktivasi #3 |

### Course

| Bagian | Isi | Sumber |
|---|---|---|
| Atribut | `- kode: String`, `- nama: String`, `- sks: Integer` | glosarium; R-07 |
| Operasi | `+ cek_ada(mata_kuliah): Boolean` `{static}` | UC-02 #14 |
| | `+ cek_kode_unik(program, kode): Boolean` `{static}` | UC-02 #4 |
| | `+ «create» buat(program, kode, nama, sks)` | UC-02 #5 |
| | `+ simpan(): Boolean` | UC-02 #6 |

### CurriculumCourse

| Bagian | Isi | Sumber |
|---|---|---|
| Atribut | `- semester: Integer` | R-08 |
| Operasi | `+ cek_ada(mata_kuliah_kurikulum): Boolean` `{static}` | UC-04 #3 |
| | `+ cek_penempatan_unik(kurikulum, mata_kuliah): Boolean` `{static}` | UC-02 #15 |
| | `+ «create» buat(kurikulum, mata_kuliah, semester)` | UC-02 #16 |
| | `+ simpan(): Boolean` | UC-02 #17 |

### Cpl

| Bagian | Isi | Sumber |
|---|---|---|
| Atribut | `- kode: String`, `- pernyataan: String`, `- versi: Integer` | UC-03; R-10 |
| Operasi | `+ cek_ada(cpl): Boolean` `{static}` | UC-04 #4, UC-12 #3 |
| | `+ cek_kode_unik(kurikulum, kode, versi): Boolean` `{static}` | UC-03 #4 |
| | `+ «create» buat(kurikulum, kode, pernyataan, versi, pemilik)` | UC-03 #5 |
| | `+ simpan(): Boolean` | UC-03 #6 |

### CourseCplMap

| Bagian | Isi | Sumber |
|---|---|---|
| Atribut | `- bobot: Decimal`, `- versi: Integer`, `- alasan: String`, `- status: StatusPemetaan = usulan` | R-11–R-14; UC-04 |
| Operasi | `+ cek_bobot_positif(bobot): Boolean` `{static}` | UC-04 #5 |
| | `+ cek_pasangan_unik(mata_kuliah_kurikulum, cpl, versi): Boolean` `{static}` | UC-04 #6 |
| | `+ «create» buat(mata_kuliah_kurikulum, cpl, bobot, versi, alasan, pengusul)` | UC-04 #7 |
| | `+ simpan(): Boolean` | UC-04 #8, #16 |
| | `+ cek_belum_disetujui(): Boolean` | UC-04 #14 |
| | `+ setujui(penyetuju)` | UC-04 #15 |

### Period

| Bagian | Isi | Sumber |
|---|---|---|
| Atribut | `- kode: String`, `- tanggal_mulai: Date`, `- tanggal_selesai: Date` | glosarium; model |
| Operasi | `+ cek_ada(periode): Boolean` `{static}` | UC-12 #4 |

### FormulaPolicy

| Bagian | Isi | Sumber |
|---|---|---|
| Atribut | `- kode: String`, `- versi: Integer`, `- ambang: Decimal`, `- target: Decimal`, `- berlaku_mulai: Date` | glosarium; model |
| Operasi | `+ cek_ada(kebijakan_formula): Boolean` `{static}` | UC-12 #5 |

### OutcomeTarget

| Bagian | Isi | Sumber |
|---|---|---|
| Atribut | `- ambang: Decimal`, `- target: Decimal`, `- waktu_penetapan: DateTime` | R-16, R-17; UC-12 |
| Operasi | `+ cek_rentang(ambang, target): Boolean` `{static}` | UC-12 #6 |
| | `+ cek_target_unik(cpl, periode): Boolean` `{static}` | UC-12 #7 |
| | `+ «create» buat(cpl, periode, kebijakan_formula, ambang, target, penetap)` | UC-12 #8 |
| | `+ simpan(): Boolean` | UC-12 #9 |

### AppUser

| Bagian | Isi | Sumber |
|---|---|---|
| Atribut | `- nama: String`, `- email: String` | model |
| Operasi | tidak ada | Tidak menerima pesan di sequence Kaprodi. Muncul karena menjadi pemilik, pengusul, penyetuju, dan penetap. |

### Enumerasi

| Nama | Nilai | Sumber |
|---|---|---|
| `StatusKurikulum` | `belum_aktif`, `aktif` | UC-01 langkah 2–3; S-05 (satu kosakata) |
| `StatusPemetaan` | `usulan`, `Approved` | UC-04 langkah 3–4, ditulis sama dengan teks use case |

## Bagian 5 — Asosiasi (diagram A)

Multiplicity dibaca "satu [kiri] punya berapa [kanan]". Navigasi (arah panah) tidak digambar.

| # | Kelas kiri | Mult. | Label | Mult. | Kelas kanan | Aturan |
|---|---|---|---|---|---|---|
| 1 | Program | 1 | memiliki | 0..* | Curriculum | R-01 |
| 2 | Program | 1 | memiliki | 0..* | Course | R-05 |
| 3 | Program | 1 | menetapkan | 0..* | FormulaPolicy | glosarium "kebijakan formula program studi" |
| 4 | Curriculum | 1 | memuat | 0..* | CurriculumCourse | R-08 |
| 5 | Course | 1 | ditempatkan sebagai | 0..* | CurriculumCourse | R-08 |
| 6 | Curriculum | 1 | menetapkan | 0..* | Cpl | R-09 |
| 7 | CurriculumCourse | 1 | diberi bobot lewat | 0..* | CourseCplMap | R-11 |
| 8 | Cpl | 1 | dipetakan lewat | 0..* | CourseCplMap | R-11 |
| 9 | Cpl | 1 | diukur dengan | 0..* | OutcomeTarget | R-17 |
| 10 | Period | 1 | berlaku untuk | 0..* | OutcomeTarget | R-17 |
| 11 | FormulaPolicy | 1 | menjadi acuan | 0..* | OutcomeTarget | R-18 |
| 12 | AppUser | 1 | pemilik | 0..* | Curriculum | UC-01 #5 |
| 13 | AppUser | 1 | pemilik | 0..* | Cpl | UC-03 #5 |
| 14 | AppUser | 1 | pengusul | 0..* | CourseCplMap | UC-04 #7; S-02 |
| 15 | AppUser | 0..1 | penyetuju | 0..* | CourseCplMap | UC-04 #15; S-02. `0..1` karena pemetaan usulan belum punya penyetuju. |
| 16 | AppUser | 1 | penetap | 0..* | OutcomeTarget | UC-12 #8 |

Asosiasi 12–16 diberi **nama peran** (pemilik, pengusul, penyetuju, penetap) di ujung AppUser, bukan kata kerja di tengah garis.

## Bagian 6 — Kelas boundary (diagram B)

Atribut form diambil dari isian di pesan pertama sequence-nya. Operasi diambil dari pesan yang **diterima** boundary itu.

| Paket | Kelas | Atribut | Operasi | Sumber |
|---|---|---|---|---|
| K-01 Kurikulum | Form Tambah Kurikulum | `program: Program`, `kode: String`, `versi: Integer`, `anggaran_poin: Decimal` | `validasi_isian(): Boolean` | UC-01 #1, #2 |
| | Form Aktivasi Kurikulum | `kurikulum: Curriculum` | tidak ada | aktivasi #1 |
| | Daftar Kurikulum | — | `tampilkan(kurikulum)` | UC-01 #7, aktivasi #5 |
| K-02 Mata kuliah | Form Mata Kuliah | `program: Program`, `kode: String`, `nama: String`, `sks: Integer` | `validasi_isian(): Boolean` | UC-02 #1, #2 |
| | Daftar Mata Kuliah | — | `tampilkan(mata_kuliah)` | UC-02 #7 |
| K-03 Penempatan | Form Penempatan Mata Kuliah | `kurikulum: Curriculum`, `mata_kuliah: Course`, `semester: Integer` | `validasi_isian(): Boolean` | UC-02 #11, #12 |
| | Daftar Mata Kuliah Kurikulum | — | `tampilkan(penempatan)` | UC-02 #18 |
| K-04 CPL | Form CPL | `kurikulum: Curriculum`, `kode: String`, `pernyataan: String`, `versi: Integer` | `validasi_isian(): Boolean` | UC-03 #1, #2 |
| | Daftar CPL | — | `tampilkan(cpl)` | UC-03 #7 |
| K-05 Bobot | Form Bobot CPL–Mata Kuliah | `mata_kuliah_kurikulum: CurriculumCourse`, `cpl: Cpl`, `bobot: Decimal`, `versi: Integer`, `alasan: String` | `validasi_isian(): Boolean` | UC-04 #1, #2 |
| | Form Persetujuan Bobot | `pemetaan: CourseCplMap` | tidak ada | UC-04 #13 |
| | Daftar Bobot CPL | — | `tampilkan(pemetaan)` | UC-04 #9, #17 |
| K-06 Ambang dan target | Form Ambang dan Target CPL | `cpl: Cpl`, `periode: Period`, `kebijakan_formula: FormulaPolicy`, `ambang: Decimal`, `target: Decimal` | `validasi_isian(): Boolean` | UC-12 #1, #2 |
| | Daftar Ambang dan Target CPL | — | `tampilkan(target_cpl)` | UC-12 #10 |

**Kelas entity yang dipakai tiap form** (tidak digambar sebagai garis; lihat bagian 8 butir 4):

| Form | Mengirim pesan ke |
|---|---|
| Form Tambah Kurikulum | Program, Curriculum, Daftar Kurikulum |
| Form Aktivasi Kurikulum | Curriculum, Daftar Kurikulum |
| Form Mata Kuliah | Program, Course, Daftar Mata Kuliah |
| Form Penempatan Mata Kuliah | Curriculum, Course, CurriculumCourse, Daftar Mata Kuliah Kurikulum |
| Form CPL | Curriculum, Cpl, Daftar CPL |
| Form Bobot CPL–Mata Kuliah | CurriculumCourse, Cpl, CourseCplMap, Daftar Bobot CPL |
| Form Persetujuan Bobot | CourseCplMap, Daftar Bobot CPL |
| Form Ambang dan Target CPL | Cpl, Period, FormulaPolicy, OutcomeTarget, Daftar Ambang dan Target CPL |

## Bagian 7 — Keterlacakan ke `obe-django` (pelengkap)

| Kelas.atribut | Kolom `obe-django` | Catatan |
|---|---|---|
| Program.kode, nama | `obe_program.code`, `name` | — |
| Curriculum.kode, versi | `obe_curriculum.code`, `version` | — |
| Curriculum.anggaran_poin | `total_points` | baku 144 |
| Curriculum.status | `status` | teks bebas, `Approved`/`Active` (S-05) |
| Curriculum.tanggal_aktif | `approved_at` | diisi manual (S-UC01-e) |
| Course.kode, nama, sks | `obe_course.code`, `name`, `credits` | — |
| CurriculumCourse.semester | `obe_curriculum_course.semester` | — |
| Cpl.kode, pernyataan, versi | `obe_cpl.code`, `statement`, `version` | kolom `status` tidak dimodelkan (bagian 8 butir 2) |
| CourseCplMap.bobot, versi, alasan, status | `obe_course_cpl_map.contribution`, `version`, `rationale`, `status` | status teks bebas |
| CourseCplMap pengusul, penyetuju | **belum ada** | S-02 |
| Period.kode, tanggal_mulai, tanggal_selesai | `obe_period.code`, `starts_on`, `ends_on` | `closed_at` tidak dimodelkan |
| FormulaPolicy.kode, versi, ambang, target, berlaku_mulai | `obe_formula_policy.code`, `version`, `threshold`, `target_percent`, `effective_from` | `missing_score_rule`, `draft_rule`, `parameters` tidak dimodelkan (bukan urusan Kaprodi) |
| OutcomeTarget.ambang, target, waktu_penetapan | `obe_outcome_target.threshold`, `target_percent`, `set_at` | `cpmk_id` tidak dimodelkan (R-19 di luar lingkup) |
| AppUser.nama, email | `obe_app_user.name`, `email` | — |
| Asosiasi 1–16 | kolom `*_id` di tabel sisi "0..*" | Asosiasi 14 dan 15 belum punya kolom (S-02) |

Semua operasi di bagian 4 dan 6 adalah **operasi rancangan** untuk `obeliks-v2`; tidak ada yang sudah ada di kode.

## Bagian 8 — Catatan desain

1. **Dua diagram, bukan satu.** Satu kanvas berisi 10 kelas entity, 2 enumerasi, dan 14 kelas boundary tidak akan terbaca. Diagram A adalah inti yang dinilai; diagram B melengkapi supaya setiap boundary di sequence punya kelas.
2. **Status CPL tidak dimodelkan.** Teks UC-03 tidak menyebut status. Bila status ditambahkan ke UC-03, tambahkan `status` dan enumerasinya ke Cpl.
3. **"Masa berlaku" kurikulum tidak dimodelkan**, karena masih pertanyaan terbuka di UC-01.
4. **Garis boundary → entity tidak digambar.** Hubungan itu sudah terlihat di sequence; menggambarnya di diagram B menambah sekitar 25 garis tanpa informasi baru. Daftarnya ada di bagian 6.
5. **Komposisi dan agregasi tidak dipakai.** Tidak ada use case penghapusan, jadi tidak ada aturan daur hidup yang perlu ditunjukkan berlian.
6. **Bila aktivasi kurikulum tidak dipakai** (K-01 tidak memuatnya), hapus `cek_belum_aktif()`, `aktifkan()`, `tanggal_aktif`, nilai `aktif` tetap di `StatusKurikulum`, dan kelas Form Aktivasi Kurikulum.
7. **Asumsi yang diwarisi dari sequence:** R-02, R-06, R-08, R-10, R-12, R-13, R-15, R-18, keunikan dan rentang target, pencatatan pengusul dan penyetuju, dan draf UC-12.

---

## Bagian 9 — Instruksi penggambaran

### 9.1 Hasil yang diminta

- **Diagram A**: `05-class-entity-kaprodi.png`, kanvas putih kira-kira **2000 × 1500 px**.
- **Diagram B**: `05-class-boundary-kaprodi.png`, kanvas putih kira-kira **1800 × 1100 px**.
- Simpan file sumber dengan nama yang sama, di `obe-django/docs/iconix/`.

### 9.2 Notasi

| Elemen | Bentuk |
|---|---|
| Kelas | Persegi panjang tiga ruang: nama (tengah, tebal), atribut, operasi. Di atas nama, stereotipe `«entity»` atau `«boundary»` dalam huruf biasa 11 px. |
| Atribut | `- nama: Tipe`, rata kiri, 11 px |
| Operasi | `+ nama(parameter): Tipe`, rata kiri, 11 px |
| Operasi `{static}` | **Digarisbawahi** |
| Operasi `«create»` | Diawali `«create»` |
| Enumerasi | Persegi panjang dua ruang: `«enumeration»` dan nama di atas, daftar nilai di bawah |
| Asosiasi | Garis utuh tanpa kepala panah. Multiplicity di dekat kedua ujung. Label di tengah garis (asosiasi 1–11) atau nama peran di ujung AppUser (asosiasi 12–16). |
| Paket (diagram B) | Persegi panjang dengan tab di kiri atas berisi nama paket |

Gaya: hitam putih, garis 1,5 px, tanpa isi warna, tanpa bayangan. Arial/Helvetica.

### 9.3 Diagram A — tata letak

Titik tengah kelas, perkiraan dalam px. Geser boleh, asal persilangan garis sesedikit mungkin.

| Kelas | x | y |
|---|---|---|
| AppUser | 220 | 150 |
| Program | 1000 | 150 |
| FormulaPolicy | 1700 | 330 |
| Curriculum | 560 | 520 |
| Course | 1250 | 520 |
| Cpl | 330 | 930 |
| CurriculumCourse | 1000 | 930 |
| Period | 1750 | 930 |
| CourseCplMap | 650 | 1320 |
| OutcomeTarget | 1350 | 1320 |
| «enumeration» StatusKurikulum | 120 | 520 |
| «enumeration» StatusPemetaan | 120 | 1320 |

Sketsa kasar:

```
 [AppUser]                    [Program]
     │ ╲                     ╱    │    ╲
     │  ╲             ┌─────┘     │     └──────────┐
     │   [Curriculum]─┼──────── [Course]     [FormulaPolicy]
     │     │      ╲   │            │                │
     │     │       ╲  │            │                │
     │   [Cpl]      [CurriculumCourse]          [Period]
     │     │   ╲          │                         │
     │     │    ╲         │                         │
     └── [CourseCplMap]───┘     [OutcomeTarget]─────┘
                 (Cpl ─ OutcomeTarget, FormulaPolicy ─ OutcomeTarget)
```

### 9.4 Diagram B — tata letak

Enam paket dalam dua baris, masing-masing berisi kelas boundary-nya secara mendatar.

| Baris | Paket (kiri ke kanan) |
|---|---|
| Atas | K-01 Kurikulum · K-02 Mata kuliah · K-03 Penempatan |
| Bawah | K-04 CPL · K-05 Bobot · K-06 Ambang dan target |

Tidak ada garis di diagram B.

### 9.5 Larangan

1. **Jangan menambah kelas** Controller, Service, Repository, Database, Validator, DomainForm, DomainAdmin, atau Kaprodi.
2. **Jangan menulis kolom `*_id`** sebagai atribut. Hubungan cukup digambar dengan garis asosiasi.
3. **Jangan memindahkan operasi ke kelas pengirim.** Operasi selalu milik kelas penerima pesan (bagian 2 butir 2).
4. **Jangan menambah operasi** "tampilkan konfirmasi" atau "tampilkan ulang form dengan pesan galat". Itu pesan ke aktor.
5. **Jangan menambah atribut** `status` di Cpl, `masa_berlaku` di Curriculum, atau `cpmk` di OutcomeTarget.
6. **Jangan memakai berlian** (agregasi atau komposisi) dan jangan menggambar generalisasi.
7. **Jangan menggambar garis boundary → entity** di diagram B.
8. **Tulis nama kelas, atribut, dan operasi persis** seperti bagian 4–6, termasuk `{static}` (garis bawah) dan `«create»`.
9. **Jangan memberi warna** dan jangan memberi judul besar di kanvas.

### 9.6 Cek sebelum menyerahkan

Diagram A:
- [ ] 10 kelas `«entity»` dan 2 `«enumeration»`.
- [ ] 16 asosiasi, masing-masing dengan multiplicity di kedua ujung.
- [ ] 31 operasi, dengan rincian per kelas di 9.7.
- [ ] Semua operasi `{static}` digarisbawahi.
- [ ] Tidak ada atribut `*_id`.

Diagram B:
- [ ] 6 paket, 14 kelas `«boundary»`.
- [ ] 7 kelas punya `validasi_isian()`, 6 kelas punya `tampilkan(…)`, 2 kelas tanpa operasi.

### 9.7 Hitungan operasi per kelas (untuk mengecek)

| Kelas | Jumlah operasi |
|---|---|
| Program | 1 |
| Curriculum | 6 |
| Course | 4 |
| CurriculumCourse | 4 |
| Cpl | 4 |
| CourseCplMap | 6 |
| Period | 1 |
| FormulaPolicy | 1 |
| OutcomeTarget | 4 |
| AppUser | 0 |
| **Total diagram A** | **31** |

### 9.8 Referensi (PlantUML)

**Diagram A**

```plantuml
@startuml 05-class-entity-kaprodi
' Class diagram -- ICONIX langkah 4, aktor Kaprodi (K-01..K-06)
' Operasi diambil dari pesan yang DITERIMA kelas di 7 sequence diagram
!pragma layout smetana
skinparam shadowing false
skinparam monochrome true
skinparam classAttributeIconSize 0
hide circle

class AppUser <<entity>> {
  - nama: String
  - email: String
}

class Program <<entity>> {
  - kode: String
  - nama: String
  --
  + {static} cek_terdaftar(program): Boolean
}

class Curriculum <<entity>> {
  - kode: String
  - versi: Integer
  - anggaran_poin: Decimal = 144
  - status: StatusKurikulum = belum_aktif
  - tanggal_aktif: DateTime [0..1]
  --
  + {static} cek_ada(kurikulum): Boolean
  + {static} cek_kode_unik(program, kode, versi): Boolean
  + «create» buat(program, kode, versi, anggaran_poin, pemilik)
  + simpan(): Boolean
  + cek_belum_aktif(): Boolean
  + aktifkan()
}

class Course <<entity>> {
  - kode: String
  - nama: String
  - sks: Integer
  --
  + {static} cek_ada(mata_kuliah): Boolean
  + {static} cek_kode_unik(program, kode): Boolean
  + «create» buat(program, kode, nama, sks)
  + simpan(): Boolean
}

class CurriculumCourse <<entity>> {
  - semester: Integer
  --
  + {static} cek_ada(mata_kuliah_kurikulum): Boolean
  + {static} cek_penempatan_unik(kurikulum, mata_kuliah): Boolean
  + «create» buat(kurikulum, mata_kuliah, semester)
  + simpan(): Boolean
}

class Cpl <<entity>> {
  - kode: String
  - pernyataan: String
  - versi: Integer
  --
  + {static} cek_ada(cpl): Boolean
  + {static} cek_kode_unik(kurikulum, kode, versi): Boolean
  + «create» buat(kurikulum, kode, pernyataan, versi, pemilik)
  + simpan(): Boolean
}

class CourseCplMap <<entity>> {
  - bobot: Decimal
  - versi: Integer
  - alasan: String
  - status: StatusPemetaan = usulan
  --
  + {static} cek_bobot_positif(bobot): Boolean
  + {static} cek_pasangan_unik(mata_kuliah_kurikulum, cpl, versi): Boolean
  + «create» buat(mata_kuliah_kurikulum, cpl, bobot, versi, alasan, pengusul)
  + simpan(): Boolean
  + cek_belum_disetujui(): Boolean
  + setujui(penyetuju)
}

class Period <<entity>> {
  - kode: String
  - tanggal_mulai: Date
  - tanggal_selesai: Date
  --
  + {static} cek_ada(periode): Boolean
}

class FormulaPolicy <<entity>> {
  - kode: String
  - versi: Integer
  - ambang: Decimal
  - target: Decimal
  - berlaku_mulai: Date
  --
  + {static} cek_ada(kebijakan_formula): Boolean
}

class OutcomeTarget <<entity>> {
  - ambang: Decimal
  - target: Decimal
  - waktu_penetapan: DateTime
  --
  + {static} cek_rentang(ambang, target): Boolean
  + {static} cek_target_unik(cpl, periode): Boolean
  + «create» buat(cpl, periode, kebijakan_formula, ambang, target, penetap)
  + simpan(): Boolean
}

enum StatusKurikulum <<enumeration>> {
  belum_aktif
  aktif
}

enum StatusPemetaan <<enumeration>> {
  usulan
  Approved
}

Program "1" -- "0..*" Curriculum : memiliki
Program "1" -- "0..*" Course : memiliki
Program "1" -- "0..*" FormulaPolicy : menetapkan
Curriculum "1" -- "0..*" CurriculumCourse : memuat
Course "1" -- "0..*" CurriculumCourse : ditempatkan sebagai
Curriculum "1" -- "0..*" Cpl : menetapkan
CurriculumCourse "1" -- "0..*" CourseCplMap : diberi bobot lewat
Cpl "1" -- "0..*" CourseCplMap : dipetakan lewat
Cpl "1" -- "0..*" OutcomeTarget : diukur dengan
Period "1" -- "0..*" OutcomeTarget : berlaku untuk
FormulaPolicy "1" -- "0..*" OutcomeTarget : menjadi acuan
AppUser "pemilik 1" -- "0..*" Curriculum
AppUser "pemilik 1" -- "0..*" Cpl
AppUser "pengusul 1" -- "0..*" CourseCplMap
AppUser "penyetuju 0..1" -- "0..*" CourseCplMap
AppUser "penetap 1" -- "0..*" OutcomeTarget
@enduml
```

**Diagram B**

```plantuml
@startuml 05-class-boundary-kaprodi
' Class diagram boundary -- ICONIX langkah 4, aktor Kaprodi
' Atribut = isian pesan 1; operasi = pesan yang diterima boundary
!pragma layout smetana
skinparam shadowing false
skinparam monochrome true
skinparam classAttributeIconSize 0
hide circle
hide empty members

package "K-01 Kurikulum" {
  class "Form Tambah Kurikulum" as FTK <<boundary>> {
    - program: Program
    - kode: String
    - versi: Integer
    - anggaran_poin: Decimal
    --
    + validasi_isian(): Boolean
  }
  class "Form Aktivasi Kurikulum" as FAK <<boundary>> {
    - kurikulum: Curriculum
  }
  class "Daftar Kurikulum" as DK <<boundary>> {
    + tampilkan(kurikulum)
  }
}

package "K-02 Mata kuliah" {
  class "Form Mata Kuliah" as FMK <<boundary>> {
    - program: Program
    - kode: String
    - nama: String
    - sks: Integer
    --
    + validasi_isian(): Boolean
  }
  class "Daftar Mata Kuliah" as DMK <<boundary>> {
    + tampilkan(mata_kuliah)
  }
}

package "K-03 Penempatan" {
  class "Form Penempatan Mata Kuliah" as FPM <<boundary>> {
    - kurikulum: Curriculum
    - mata_kuliah: Course
    - semester: Integer
    --
    + validasi_isian(): Boolean
  }
  class "Daftar Mata Kuliah Kurikulum" as DMKK <<boundary>> {
    + tampilkan(penempatan)
  }
}

package "K-04 CPL" {
  class "Form CPL" as FC <<boundary>> {
    - kurikulum: Curriculum
    - kode: String
    - pernyataan: String
    - versi: Integer
    --
    + validasi_isian(): Boolean
  }
  class "Daftar CPL" as DC <<boundary>> {
    + tampilkan(cpl)
  }
}

package "K-05 Bobot" {
  class "Form Bobot CPL–Mata Kuliah" as FB <<boundary>> {
    - mata_kuliah_kurikulum: CurriculumCourse
    - cpl: Cpl
    - bobot: Decimal
    - versi: Integer
    - alasan: String
    --
    + validasi_isian(): Boolean
  }
  class "Form Persetujuan Bobot" as FPB <<boundary>> {
    - pemetaan: CourseCplMap
  }
  class "Daftar Bobot CPL" as DB <<boundary>> {
    + tampilkan(pemetaan)
  }
}

package "K-06 Ambang dan target" {
  class "Form Ambang dan Target CPL" as FAT <<boundary>> {
    - cpl: Cpl
    - periode: Period
    - kebijakan_formula: FormulaPolicy
    - ambang: Decimal
    - target: Decimal
    --
    + validasi_isian(): Boolean
  }
  class "Daftar Ambang dan Target CPL" as DAT <<boundary>> {
    + tampilkan(target_cpl)
  }
}
@enduml
```

---

## Bagian 10 — Hasil pemeriksaan (critical design review)

| Butir | Hasil | Catatan |
|---|---|---|
| Setiap pesan ke kelas di 7 sequence punya operasi di kelas penerimanya | lolos | Diperiksa otomatis dari kode PlantUML: 58 pesan ke kelas, 43 operasi unik, tidak ada yang hilang |
| Tidak ada operasi tanpa pesan asal | lolos | Setiap operasi punya kolom "Sumber" |
| Nama kelas sama dengan robustness dan sequence | lolos | — |
| Tidak ada kelas framework atau kelas teknis | lolos | — |
| Asosiasi punya multiplicity dan dasar aturan | lolos | Bagian 5 |
| Tidak ada kolom kunci asing sebagai atribut | lolos | — |
| Asumsi tercatat | lolos dengan catatan | Bagian 8 butir 7 |

**Vonis: PASS WITH DOCUMENTED ASSUMPTIONS**, mengikuti asumsi sequence yang menjadi sumbernya.
