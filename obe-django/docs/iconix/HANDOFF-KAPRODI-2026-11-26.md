# HANDOFF — Room chat fokus aktor KAPRODI (skripsi OBELIKS, metode ICONIX)

> **Sudah digantikan (10 Desember 2026)** oleh `obe-django/docs/handoff/2026-12-10/10-kaprodi.md`. Berkas ini tetap dipakai sebagai rujukan isi lengkap brief form Kaprodi (bagian 4–7). Koreksi atas isinya ada di `00-INDUK.md` §14.

Keadaan per 26 November 2026. Ditulis untuk agen di room chat baru yang **hanya mengerjakan aktor Kaprodi** dan belum pernah melihat percakapan sebelumnya.

Semua path relatif terhadap `/Users/zoemohamed/project/research-system/`, kecuali ditulis lengkap. Berkas ini: `obe-django/docs/iconix/HANDOFF-KAPRODI-2026-11-26.md`. Handoff umum untuk semua aktor ada di `obe-django/docs/iconix/HANDOFF-2026-11-26.md`.

**Urutan baca:** 1 → 2 → 10 (posisi terakhir) → 4 → 6 → 7 → 8.

---

## 1. Pengguna dan cara bekerja

- Mahasiswa S1 Informatika di Indonesia. Skripsinya: Sistem Pengukuran CPL berbasis OBE (aplikasi OBELIKS). Aplikasinya sudah jalan; yang dikerjakan sekarang adalah **dokumentasi ICONIX**.
- Mengetik cepat dengan banyak salah ketik. Tafsirkan maksudnya.
- **Mudah kewalahan.** Jawab singkat, satu hal dalam satu waktu, hal terpenting di awal, lalu tawarkan langkah berikutnya.
- Selalu berikan **path lengkap** untuk setiap berkas.
- Bahasa Indonesia. Label diagram pakai kalimat sederhana, jangan "terlalu AI".
- Handoff dikirim sebagai markdown di chat, bukan artifact.
- Keluaran yang biasa diminta: **brief untuk agen ilustrator**, yaitu README yang diikuti agen lain untuk menggambar diagram.
- Penomoran mengikuti **K-xx** (kebutuhan Kaprodi), bukan UC. Contohnya, "robustness 5" berarti K-05 (bobot).
- Preferensi: persistensi ditulis `simpan()` ("gak usah operasi insert"); dasar desain adalah domain/bisnis, implementasi hanya pelengkap.

## 2. Batasan keamanan (wajib)

1. Jangan menghapus, mengosongkan, atau memindah `~/Library/Caches` secara keseluruhan, `~/Library/Application Support`, `Containers`, `Group Containers`, `Keychains`, `Cookies`, `HTTPStorages`, `Preferences`, profil browser, atau data login aplikasi. Jangan menyentuh `~/.appdata-backups.noindex`.
2. Jangan menghapus akun atau melakukan logout di proyek Codex-Manager.
3. `obe-django/db.sqlite3` hanya dibaca dengan `sqlite3 -readonly`. **Jangan** menjalankan `seed_* --reset`, `rebuild_cpl_import`, `replace_domain_seed`, atau perintah apa pun dengan `--apply`.
4. Satu-satunya data nyata: `~/Downloads/Asesmen_CPL_Anonim.xlsx` (185 mahasiswa, tidak ada di repo).
5. Jangan menulis password atau email pengguna di dokumen yang dibagikan.
6. `obe-django` bukan repo git. Hati-hati sebelum mengubah kode.

## 3. Proyek singkat

| Folder | Isi |
|---|---|
| `obe-django/` | Aplikasi yang berjalan: Django 5.2.17, SQLite, Django Templates, 61 tabel, 33 tes |
| `obe-django/SRS_OBE_CPL.md` | SRS bisnis: peran, proses tahap A–F, rumus, keputusan yang perlu disahkan |
| `obe-django/docs/iconix/` | Semua dokumen ICONIX |
| `obeliks-v2/` | Rancangan ulang, belum ada kode. Dokumen ICONIX adalah rancangan *to-be* untuk proyek ini. |

Menjalankan aplikasi:

```sh
cd /Users/zoemohamed/project/research-system/obe-django
.venv/bin/python manage.py runserver 127.0.0.1:8000
```

- Akun `kaprodi` adalah akun Kaprodi biasa (bukan superuser). Akun ini melihat 200 kelas dan 260 mahasiswa program studinya, tetapi **tidak bisa membuka `/admin/`**.
- Akun `admin2` adalah superuser.
- Password tidak ditulis di sini; minta kepada pengguna. Login memakai username.

---

## 4. Kaprodi dalam domain

### 4.1 Tanggung jawab dan keputusan (SRS bagian 3)

| Tanggung jawab | Keputusan |
|---|---|
| Menetapkan kurikulum, mata kuliah, CPL, hubungan CPL–mata kuliah, ambang dan target | Kurikulum aktif, bobot mata kuliah terhadap CPL, target capaian |
| (Sementara, asumsi A-01) membuka kelas, menugaskan dosen, mendaftarkan mahasiswa | — |
| Membaca dan menelusuri capaian CPL program studi | Bersama GPM: apakah hasil perlu CQI |

**Posisi Kaprodi dalam rumus:**

```text
nilai CPL mahasiswa = Σ poin diraih   ÷   Σ paket terukur   × 100
                          │                    │
                    Dosen Pengampu          KAPRODI
                (nilai lewat asesmen)   (bobot CPL, SKS, anggaran 144)
```

Kaprodi menetapkan **penyebut**. Skema data memaksakan batas ini: Dosen Pengampu hanya bisa memetakan CPMK ke baris pemetaan CPL–mata kuliah yang sudah disetujui Kaprodi, dan tidak bisa membuat pasangan baru.

**Pembagian anggaran poin (model N-point):** anggaran kurikulum baku **144** poin.
1. Dibagi ke setiap CPL sebanding total SKS mata kuliah yang memetakannya.
2. Dibagi lagi ke mata kuliah menurut SKS.
3. Dibagi ke CPMK menurut bobot kontribusi, sebagai bilangan bulat.

Karena itu, **SKS dan bobot yang ditetapkan Kaprodi langsung menentukan angka capaian.**

### 4.2 Glosarium yang menyangkut Kaprodi

| Istilah | Arti | Kelas |
|---|---|---|
| Program studi | Pemilik kurikulum dan mata kuliah; data awal di luar sistem | `Program` |
| Kurikulum | Kerangka resmi program studi, berversi, memuat anggaran poin | `Curriculum` |
| Mata kuliah | Kode, nama, SKS | `Course` |
| Penempatan mata kuliah | Mata kuliah di kurikulum tertentu pada semester tertentu | `CurriculumCourse` |
| CPL | Capaian Pembelajaran Lulusan, berlaku pada satu kurikulum | `Cpl` |
| Bobot kontribusi | Sumbangan satu mata kuliah-dalam-kurikulum terhadap satu CPL; diusulkan lalu disetujui | `CourseCplMap` |
| Ambang | Nilai minimal agar **seorang mahasiswa** menguasai CPL | `OutcomeTarget` |
| Target | Persentase mahasiswa yang harus mencapai ambang agar **program studi** berhasil | `OutcomeTarget` |
| Periode akademik | Semester ganjil/genap; data di luar sistem | `Period` |
| Kebijakan formula | Kebijakan perhitungan capaian program studi | `FormulaPolicy` |

Ketergantungan data:

```text
Program studi (data awal)
 ├── Kurikulum ─────────┬── CPL ─────────────┬── Bobot kontribusi
 └── Mata kuliah ──┐    │                     │
                   └────┴── Penempatan MK ────┘
CPL + Periode + Kebijakan formula ── Ambang dan target
```

### 4.3 Aturan bisnis Kaprodi

Label sumber: [B] dokumen bisnis, [P] pembimbing, [D] domain OBE, [I] hanya ada di implementasi.

| ID | Aturan | Sumber | Status |
|---|---|---|---|
| R-01 | Kurikulum dimiliki satu program studi | [B][I] | pasti |
| R-02 | Program, kode, dan versi kurikulum tidak kembar | [I] | perlu konfirmasi |
| R-03 | Kurikulum aktif tidak diubah; perubahan lewat versi baru | [B][I] | pasti |
| R-04 | Anggaran baku 144, dibagi ke CPL sebanding SKS | [P][I] | pasti |
| R-05 | Mata kuliah dimiliki satu program studi | [B][I] | pasti |
| R-06 | Kode mata kuliah unik dalam program studi | [I] | perlu konfirmasi |
| R-07 | SKS menentukan pembagian anggaran | [P][B] | pasti |
| R-08 | Mata kuliah ditempatkan paling banyak sekali per kurikulum, pada semester tertentu | [B][I] | sebagian perlu konfirmasi |
| R-09 | CPL berlaku pada satu kurikulum | [B][I] | pasti |
| R-10 | Kode CPL unik per kurikulum dan versi | [I] | perlu konfirmasi |
| R-11 | Bobot untuk pasangan mata-kuliah-dalam-kurikulum dan CPL | [B][I] | pasti |
| R-12 | Bobot > 0 | [I] | perlu konfirmasi |
| R-13 | Satu pasangan hanya sekali per versi | [I] | perlu konfirmasi |
| R-14 | Bobot diusulkan lalu disetujui; hanya yang disetujui yang dipakai | [B][I] | pasti |
| R-15 | Bobot yang sudah disetujui tidak diubah | [I] | perlu konfirmasi |
| R-16 | Ambang menilai mahasiswa; target menilai program studi | [B][D] | pasti |
| R-17 | Ambang dan target per CPL per periode | [B][I] | pasti |
| R-18 | Ambang dan target mengacu ke kebijakan formula | [I] | perlu konfirmasi |
| R-19 | Satu target untuk CPL atau CPMK, tidak keduanya | [I] | perlu konfirmasi |

Selisih implementasi yang **tidak boleh** digambar sebagai rancangan:

| ID | Perilaku `obe-django` |
|---|---|
| S-01 | Tidak ada form Kaprodi; semua lewat Django Admin yang hanya untuk superuser |
| S-02 | Pelaku penetapan bobot tidak dicatat |
| S-03 | Target dikunci permanen begitu dibuat; tidak ada batasan keunikan |
| S-04 | Ambang tidak seragam: 70 di kebijakan formula, 60 di sebagian target dan di workbook |
| S-05 | Status memakai dua kata untuk satu keadaan (Active/Approved) |
| S-06 | CPL masih bisa ditambahkan ke kurikulum yang sudah disetujui |
| S-07 | Persetujuan bobot tidak punya perintah sendiri; dilakukan dengan mengubah kolom status |

---

## 5. Kaprodi dalam proses bisnis end-to-end

Sumber: activity diagram v2, `obe-django/docs/iconix/brief-activity-proses-bisnis/` (gambar: `acuan-activity-e2e.pdf`, satu halaman A1, enam lajur). Kaprodi berperan di tahap 1, 2, dan 6.

```mermaid
flowchart TD
  subgraph T1[Tahap 1 · Penyiapan kurikulum — sekali per versi]
    A01[A01 Kaprodi: membuat kurikulum berversi] --> A02[A02 Sistem: status belum aktif]
    A02 --> F{{paralel}}
    F --> A03[A03 Kaprodi: mendaftarkan MK + SKS] --> A04[A04 Kaprodi: menempatkan MK di kurikulum dan semester]
    F --> A05[A05 Kaprodi: merumuskan CPL]
    A04 --> J{{gabung}}
    A05 --> J
    J --> A06[A06 Kaprodi: mengusulkan bobot MK–CPL] --> A07[A07 Sistem: status usulan]
    A07 --> A08[A08 GPM: memeriksa kecukupan MK pengukur tiap CPL]
    A08 --> D01{Setiap CPL cukup terukur?}
    D01 -- belum --> A09[A09 GPM: menyampaikan CPL yang kurang] --> A06
    D01 -- cukup --> A10[A10 Kaprodi: menyetujui bobot] --> A11[A11 Sistem: Approved]
    A11 --> A12[A12 Kaprodi: mengaktifkan kurikulum] --> A13[A13 Sistem: aktif]
  end
  A13 --> M02((awal periode))
  subgraph T2[Tahap 2 · Penyiapan periode — setiap periode]
    M02 --> A14[A14 Kaprodi: menetapkan ambang dan target CPL]
    A14 --> A15[A15 membuka kelas] --> A16[A16 menugaskan dosen] --> A17[A17 mendaftarkan mahasiswa]
  end
  A17 --> X[Tahap 3–5: RPS, perkuliahan, nilai, perhitungan — aktor lain]
  X --> A48
  subgraph T6[Tahap 6 · Pembacaan]
    A48[A48 Kaprodi: memilih angkatan dan konteks] --> A49[A49 membaca nilai, cakupan, capaian kohort]
    A49 --> D08{Perlu menelusuri?}
    D08 -- ya --> A50[A50 menelusuri asal nilai CPL]
  end
  A50 --> CQI[Tahap 7: GPM menilai terhadap target dan menjalankan CQI]
  D08 -- tidak --> CQI
  CQI -- periode berikutnya --> M02
```

Asumsi pada alur Kaprodi:

| ID | Asumsi |
|---|---|
| A-01 | Kaprodi yang membuka kelas, menugaskan dosen, dan mendaftarkan mahasiswa. SRS menyebut Admin Akademik. |
| A-02 | GPM memeriksa kecukupan pemetaan **sebelum** Kaprodi menyetujui, karena bobot yang sudah disetujui tidak bisa diubah (R-15). |
| A-03 | Kurikulum diaktifkan setelah pemetaan disetujui (SRS 5.1 langkah 7; menutup celah S-06). |
| A-04 | Ambang dan target ditetapkan setiap periode, sebelum RPS disusun. |

---

## 6. Kebutuhan dan use case Kaprodi

### 6.1 Kebutuhan

Asal: dokumen pengguna "ANALISIS KEBUTUHAN SISTEM AKTOR KAPRODI" di luar repo, dan `00-penurunan-kebutuhan.md` kebutuhan 1–6 dan 12.

| K | Kebutuhan | Use case |
|---|---|---|
| K-01 | Mengelola kurikulum | UC-01 (tambah; aktivasi bila termasuk) |
| K-02 | Mendaftarkan mata kuliah | UC-02 langkah 1 |
| K-03 | Memetakan mata kuliah ke kurikulum | UC-02 langkah 2 |
| K-04 | Membuat CPL | UC-03 |
| K-05 | Menetapkan bobot kontribusi CPL | UC-04 |
| K-06 | Menetapkan ambang dan target CPL | **draf UC-12** |
| (belum diberi nomor K) | Membuka kelas dan mendaftarkan mahasiswa | Belum punya UC (A-01) |
| (belum diberi nomor K) | Melihat dan menelusuri capaian | UC-10, UC-11 |

### 6.2 Teks use case (`02-spesifikasi-use-case.md`)

Penanda (A) berarti saat ini hanya bisa dijalankan lewat Django Admin.

- **UC-01 Kelola kurikulum (A)**
  - Prakondisi: program studi terdaftar.
  - Alur: 1) Kaprodi membuat kurikulum dengan kode, versi, dan masa berlaku. 2) Sistem menyimpan berstatus belum aktif. 3) Kaprodi mengaktifkan kurikulum.
  - Aturan: kurikulum aktif tidak diubah; anggaran poin `total_points`.
- **UC-02 Kelola mata kuliah kurikulum (A)**
  - Alur: 1) Daftarkan mata kuliah (kode, nama, SKS). 2) Tempatkan pada kurikulum dan semester.
  - Aturan: SKS dipakai membagi anggaran.
- **UC-03 Kelola CPL (A)**
  - Alur: 1) Tulis kode dan pernyataan. 2) Sistem mengikat CPL ke kurikulum yang dipilih.
- **UC-04 Petakan CPL–MK beserta bobot (A)**
  - Alur: 1) Pilih pasangan. 2) Isi bobot dan alasan. 3) Simpan berstatus usulan. 4) Kaprodi menyetujui sehingga berstatus `Approved`.
  - Aturan: bobot > 0; berversi; satu pasangan sekali per versi; hanya yang `Approved` yang sah dipakai.
- **UC-10 Lihat capaian CPL**
  - Alur: pilih angkatan (wajib) → persempit dengan kurikulum, periode/semester, mata kuliah → nilai tiap CPL (0–100) dan cakupannya.
  - Bila angkatan belum dipilih, kendali lain dikunci.
- **UC-11 Telusuri asal nilai CPL**
  - Alur: pilih satu hasil → tampilkan nilai asesmen, pemetaan, koefisien, dan nilai ternormalisasi yang dibekukan saat perhitungan.
- **UC-12 (draf, perlu disetujui pengguna) Tetapkan ambang dan target CPL**
  - Teksnya ada di `brief-robustness-UC12/README.md` bagian 0.
  - Prakondisi: CPL ada, periode dan kebijakan formula terdaftar.
  - Alur:
    1. Kaprodi memilih CPL, periode, kebijakan formula; mengisi ambang dan target.
    2. Sistem memastikan isian lengkap dan rujukannya ada.
    3. Sistem memeriksa nilai 0–100 dan CPL belum punya target pada periode yang sama.
    4. Sistem menyimpan beserta penetapnya.
    5. Sistem menampilkan daftar dan konfirmasi.
  - Alternatif:
    - A1: isian tidak lengkap atau rujukan tidak ada.
    - A2: nilai di luar rentang atau target ganda.
    - A3: gagal simpan.
    - Ketiganya menampilkan ulang form dengan pesan galat.
  - Di luar lingkup: mengubah target yang sudah ditetapkan, dan target untuk CPMK.

---

## 7. Artefak ICONIX Kaprodi yang sudah ada

### 7.1 Konvensi yang dipakai (master context v2 bagian 10)

| Kode | Isi |
|---|---|
| KV-1 | `simpan()` ala Active Record |
| KV-2 | Entity berbahasa Inggris (`Curriculum`, `Cpl`); boundary berbahasa Indonesia ("Form …", "Daftar …"); operasi berbahasa Indonesia dalam snake_case |
| KV-3 | Operasi tingkat kelas diberi `{kelas}` di sequence; menjadi `{static}` di class diagram |
| KV-4 | `«create» buat(…)` |
| KV-5 | `validasi_isian()` di boundary; aturan bisnis di entity |
| KV-6 | Return message opsional |
| KV-7 | Teks use case wajib di margin kiri |
| KV-8 | Label galat: "tampilkan ulang form dengan pesan galat" |
| KV-9 | Hitam putih |

- Robustness: aktor hanya bicara dengan boundary. Boundary bicara dengan aktor atau control. Control bicara dengan boundary, entity, atau control lain. Entity hanya bicara dengan control.
- **Control bukan kelas**; di sequence ia menjadi operasi pada kelas penerima.
- Sequence adalah rancangan *to-be*. Nama framework dilarang. Login tidak digambar; ditulis sebagai prasyarat "Kaprodi sudah masuk ke sistem dan berwenang atas program studinya".
- Format brief sequence: 9 bagian, diakhiri quality gate A–G.
- Vonis quality gate: PASS / PASS WITH DOCUMENTED ASSUMPTIONS / NEEDS REVISION. **Semua brief Kaprodi berstatus PASS WITH DOCUMENTED ASSUMPTIONS.**

### 7.2 Peta berkas per K (di `obe-django/docs/iconix/`)

| K | Robustness | Sequence |
|---|---|---|
| K-01 tambah | Digambar pengguna sendiri: `brief-sequence-UC01/referensi-robustness-1.png` | `brief-sequence-UC01/README.md` (v2) |
| K-01 aktivasi | `brief-robustness-UC01-aktivasi/README.md` | `brief-sequence-UC01-aktivasi/README.md` |
| K-02 + K-03 | `brief-robustness-UC02/README.md` | `brief-sequence-UC02/README.md` (v2) |
| K-04 | `brief-robustness-UC03/README.md` | `brief-sequence-UC03/README.md` |
| K-05 | `brief-robustness-UC04/README.md` (v2) | `brief-sequence-UC04/README.md` (v2) |
| K-06 | `brief-robustness-UC12/README.md` | `brief-sequence-UC12/README.md` |
| Class | `brief-class-kaprodi/README.md` | — |
| Acuan bersama | `MASTER-CONTEXT-SEQUENCE.md` (v2) | — |

Versi lama brief tersimpan sebagai `README-v1.md`. Folder robustness memuat `referensi-diagram-*.png` sebagai gambar pembanding.

### 7.3 Robustness (isi simbol)

| K | Boundary | Control | Entity |
|---|---|---|---|
| K-01 tambah | Form Tambah Kurikulum, Daftar Kurikulum | Validasi isian, Periksa aturan model*, Simpan | Program, Curriculum |
| K-01 aktivasi | Form Aktivasi Kurikulum, Daftar Kurikulum | Periksa status kurikulum, Simpan aktivasi | Curriculum |
| K-02 + K-03 | Form Mata Kuliah, Daftar Mata Kuliah, Form Penempatan Mata Kuliah, Daftar Mata Kuliah Kurikulum | Validasi isian / Periksa aturan / Simpan, masing-masing untuk mata kuliah dan penempatan | Program, Course (2×), Curriculum, CurriculumCourse |
| K-04 | Form CPL, Daftar CPL | Validasi isian CPL, Periksa aturan CPL, Simpan CPL | Curriculum, Cpl |
| K-05 | Form Bobot CPL–Mata Kuliah, Daftar Bobot CPL (2×), Form Persetujuan Bobot | Validasi isian bobot, Periksa aturan bobot, Simpan usulan bobot, Periksa status bobot, Simpan persetujuan | CurriculumCourse, Cpl, CourseCplMap (2×) |
| K-06 | Form Ambang dan Target CPL, Daftar Ambang dan Target CPL | Validasi isian target, Periksa aturan target, Simpan target | Cpl, Period, FormulaPolicy, OutcomeTarget |

\* Untuk gambar K-01 milik pengguna, disarankan mengganti label berikut (belum dikonfirmasi pengguna):
- "Periksa aturan model" → "Periksa aturan kurikulum"
- "periksa batasan Curriculum" → "cek kode dan versi belum dipakai di prodi ini"
- "aturan model tidak terpenuhi" → "kode dan versi sudah dipakai"
- "gagal simpan: tampilkan pesan 'Kurikulum gagal disimpan'" → "gagal simpan: tampilkan pesan galat"
- Tulisan "INTERAKSI & KONTROL" dihapus.
- Bila nama control diganti, bagian 5 brief sequence UC-01 ikut diperbarui.

Label garis memakai bahasa bisnis. Contohnya persetujuan K-05 berbunyi "pilih bobot, tekan Setujui", bukan "ubah status menjadi Approved".

### 7.4 Sequence (pesan ke kelas)

Pesan dari dan ke Kaprodi tidak ditulis. Setiap sequence berakhir dengan "tampilkan konfirmasi" dan alternatif "tampilkan ulang form dengan pesan galat".

**K-01 tambah.** Lifeline: Kaprodi, Form Tambah Kurikulum, Program, Curriculum, Daftar Kurikulum.
- Form: `validasi_isian()`
- Program: `cek_terdaftar(program) {kelas}`
- Curriculum: `cek_kode_unik(program, kode, versi) {kelas}` → `«create» buat(program, kode, versi, anggaran_poin, pemilik)` → `simpan()`
- Daftar Kurikulum: `tampilkan(kurikulum)`

**K-01 aktivasi.**
- Curriculum: `cek_belum_aktif()`
- Bila belum aktif: `aktifkan()` (status aktif, tanggal aktif dicatat) → `simpan()` → `tampilkan(kurikulum)`
- Bila sudah aktif: galat.

**K-02** (pesan 1–10 di brief UC02).
- Form Mata Kuliah: `validasi_isian()`
- Program: `cek_terdaftar(program) {kelas}`
- Course: `cek_kode_unik(program, kode) {kelas}` → `«create» buat(program, kode, nama, sks)` → `simpan()`
- Daftar Mata Kuliah: `tampilkan(mata_kuliah)`

**K-03** (pesan 11–21).
- Form Penempatan Mata Kuliah: `validasi_isian()`
- Curriculum: `cek_ada(kurikulum) {kelas}`
- Course: `cek_ada(mata_kuliah) {kelas}`
- CurriculumCourse: `cek_penempatan_unik(kurikulum, mata_kuliah) {kelas}` → `«create» buat(kurikulum, mata_kuliah, semester)` → `simpan()`
- Daftar Mata Kuliah Kurikulum: `tampilkan(penempatan)`

**K-04.**
- Form CPL: `validasi_isian()`
- Curriculum: `cek_ada(kurikulum) {kelas}`
- Cpl: `cek_kode_unik(kurikulum, kode, versi) {kelas}` → `«create» buat(kurikulum, kode, pernyataan, versi, pemilik)` → `simpan()`
- Daftar CPL: `tampilkan(cpl)`
- Status CPL tidak digambar.

**K-05**, dua langkah.
- Usulkan:
  - Form Bobot: `validasi_isian()`
  - CurriculumCourse: `cek_ada(mata_kuliah_kurikulum) {kelas}`
  - Cpl: `cek_ada(cpl) {kelas}`
  - CourseCplMap: `cek_bobot_positif(bobot) {kelas}` → `cek_pasangan_unik(mata_kuliah_kurikulum, cpl, versi) {kelas}` → `«create» buat(mata_kuliah_kurikulum, cpl, bobot, versi, alasan, pengusul)` → `simpan()`
  - Daftar Bobot CPL: `tampilkan(pemetaan)`
- Setujui:
  - Form Persetujuan Bobot → CourseCplMap: `cek_belum_disetujui()` → `setujui(penyetuju)` → `simpan()`
  - Daftar: `tampilkan(pemetaan)`

**K-06.**
- Form Ambang dan Target CPL: `validasi_isian()`
- Cpl, Period, FormulaPolicy: masing-masing `cek_ada(…) {kelas}`
- OutcomeTarget: `cek_rentang(ambang, target) {kelas}` → `cek_target_unik(cpl, periode) {kelas}` → `«create» buat(cpl, periode, kebijakan_formula, ambang, target, penetap)` → `simpan()`
- Daftar: `tampilkan(target_cpl)`

### 7.5 Class diagram (`brief-class-kaprodi/README.md`)

Diagram A berisi 10 entity, 2 enumerasi, 16 asosiasi, dan 31 operasi. Diagram B berisi 14 boundary dalam 6 paket (K-01..K-06).

| Kelas | Atribut | Operasi |
|---|---|---|
| Program | kode, nama | `{static} cek_terdaftar` |
| Curriculum | kode, versi, anggaran_poin = 144, status: StatusKurikulum = belum_aktif, tanggal_aktif [0..1] | `{static} cek_ada`, `{static} cek_kode_unik`, `«create» buat`, `simpan`, `cek_belum_aktif`, `aktifkan` |
| Course | kode, nama, sks | `{static} cek_ada`, `{static} cek_kode_unik`, `«create» buat`, `simpan` |
| CurriculumCourse | semester | `{static} cek_ada`, `{static} cek_penempatan_unik`, `«create» buat`, `simpan` |
| Cpl | kode, pernyataan, versi | `{static} cek_ada`, `{static} cek_kode_unik`, `«create» buat`, `simpan` |
| CourseCplMap | bobot, versi, alasan, status: StatusPemetaan = usulan | `{static} cek_bobot_positif`, `{static} cek_pasangan_unik`, `«create» buat`, `simpan`, `cek_belum_disetujui`, `setujui` |
| Period | kode, tanggal_mulai, tanggal_selesai | `{static} cek_ada` |
| FormulaPolicy | kode, versi, ambang, target, berlaku_mulai | `{static} cek_ada` |
| OutcomeTarget | ambang, target, waktu_penetapan | `{static} cek_rentang`, `{static} cek_target_unik`, `«create» buat`, `simpan` |
| AppUser | nama, email | — (berperan sebagai pemilik, pengusul, penyetuju, penetap) |

Enumerasi: `StatusKurikulum {belum_aktif, aktif}`, `StatusPemetaan {usulan, Approved}`.

Asosiasi (semua 1 → 0..*, kecuali penyetuju 0..1):
- Program memiliki Curriculum
- Program memiliki Course
- Program menetapkan FormulaPolicy
- Curriculum memuat CurriculumCourse
- Course ditempatkan sebagai CurriculumCourse
- Curriculum menetapkan Cpl
- CurriculumCourse diberi bobot lewat CourseCplMap
- Cpl dipetakan lewat CourseCplMap
- Cpl diukur dengan OutcomeTarget
- Period berlaku untuk OutcomeTarget
- FormulaPolicy menjadi acuan OutcomeTarget
- Peran AppUser: pemilik (Curriculum), pemilik (Cpl), pengusul (CourseCplMap), penyetuju 0..1 (CourseCplMap), penetap (OutcomeTarget)

Hasil cek silang: 58 pesan ke kelas, 43 operasi unik, semuanya punya pemilik.

---

## 8. Implementasi `obe-django` yang menyangkut Kaprodi

### 8.1 Yang ada dan yang tidak ada

- **Tidak ada satu pun form untuk Kaprodi.** Kurikulum, mata kuliah, CPL, bobot, dan target hanya bisa diisi lewat Django Admin, dan Admin hanya bisa dibuka superuser.
- Aturan penguncian di Django Admin (`obe/admin.py`):
  - `frozen()` mengunci tabel berversi bila statusnya Approved/Active/Verified/Published.
  - `outcome_target` dan `formula_policy` terkunci begitu barisnya dibuat (S-03).
  - Semua kunci asing memakai `raw_id_fields`.
- Batasan basis data `course_cpl_map_check_0` (bobot > 0) ikut divalidasi di form Admin.
- Halaman baca untuk Kaprodi:
  - `/` dashboard radar (UC-10)
  - `/matriks/`
  - `/students/<nim>/cpl/`
  - `/classes/`
  - `/achievement/<pk>/` penelusuran (UC-11)
  - `/tables/` ekspor CSV
- Cakupan data dibatasi per program studi (`obe/permissions.py`).
- Impor Excel yang sudah ada: `manage.py import_cpl_workbook <path>` (`obe/importers.py`).
  - Hanya lewat terminal oleh superuser; tanpa `--apply` hanya dry-run.
  - Membuat mata kuliah, CPL, bobot mata kuliah–CPL, kelas, dan peserta dari sheet `Mhs-Smt1..4`, beserta hasil CPL dari nilai akhir.
  - **SKS ditebak dari bobot**, dan CPL baru diberi pernyataan pengganti; keduanya perlu divalidasi.
  - Idempoten berdasarkan SHA berkas.
  - Ambang diberikan lewat `--threshold` (baku 60).

### 8.2 Isi basis data terkait Kaprodi (dibaca 26 November 2026)

| Data | Isi |
|---|---|
| Program studi | 1 |
| Kurikulum | KUR-2020 v1, KUR-2024 v1, KUR-POIN v1. Ketiganya **Approved** (bukan Active) dengan anggaran 144. |
| CPL | 15 Active, 4 Approved (S-05: dua kata untuk satu keadaan) |
| Mata kuliah / penempatan | 44 / 54 |
| Pemetaan bobot mata kuliah–CPL | 66, **semuanya Approved**; tidak ada usulan, dan pengusul/penyetujunya tidak tercatat (S-02) |
| Target | 197 baris (50 CPL, 147 CPMK); ambang 70 dan 60 bercampur; target 75 |
| Kebijakan formula | WEIGHTED-ATTAINMENT v1, ambang 70, target 75 |
| Periode / angkatan | 14 / 8 |

---

## 9. Pertanyaan terbuka khusus Kaprodi

1. Apakah K-01 di dokumen pengguna memuat **aktivasi kurikulum**? Kalau tidak, brief aktivasi dan `cek_belum_aktif()`, `aktifkan()`, `tanggal_aktif` dibuang.
2. Apakah draf **UC-12** disetujui? Bila ya, salin ke `02-spesifikasi-use-case.md`.
3. Apakah Kaprodi yang **membuka kelas dan mendaftarkan mahasiswa** (A-01)? Bila ya, perlu K baru beserta use case, robustness, dan sequence-nya.
4. Apakah **label gambar robustness K-01** milik pengguna diganti sesuai saran di 7.3?
5. Pertanyaan bisnis:
   - Apakah mata kuliah dan CPL harus dari program studi yang sama?
   - Apakah penempatan hanya boleh di kurikulum yang belum aktif?
   - SKS > 0? Semester 1–8?
   - Boleh ada beberapa kurikulum aktif? Bagaimana nasib kurikulum lama? Apa arti "masa berlaku"?
   - Siapa yang menentukan versi?
   - Apakah CPL punya status?
   - Bagaimana ambang dibandingkan dengan kebijakan formula?
   - Bagaimana cara mengoreksi target yang salah?
   - Bobot dinyatakan dalam satuan apa (persen, angka mentah)?

---

## 10. Posisi terakhir: masukan dosen dan strategi Kaprodi (26 November 2026)

### 10.1 Kata dosen

- Analisis **semua aktor dan semua aksi** (sudah ada di activity diagram v2).
- **Tidak semua harus diimplementasikan atau dibuat ulang.**
- Contoh yang disebut dosen justru Kaprodi: di aplikasi yang ada **tidak ada form atau alur Kaprodi** untuk mengisi bobot CPL dan lainnya, jadi strategi tercepatnya adalah **impor Excel**.

### 10.2 Strategi per aksi Kaprodi (hasil brainstorm, belum disahkan)

| Aksi (ID activity) | Sekarang | Strategi |
|---|---|---|
| A01 Membuat kurikulum, A03 mata kuliah + SKS, A04 penempatan, A05 CPL, A06 mengusulkan bobot | Hanya lewat Admin | **IMPOR**: satu template "Kerangka Kurikulum" |
| A14 Ambang dan target | Hanya lewat Admin; importer punya `--threshold` | **IMPOR**: sheet Target di template yang sama |
| A10 Menyetujui bobot, A12 Mengaktifkan kurikulum | Belum ada | **TOMBOL**, supaya penyetuju dan waktu tercatat (menutup S-02 dan S-07) |
| A15–A17 Kelas, dosen, peserta | Importer workbook sudah membuat kelas dan peserta | **IMPOR** dari ekspor SIAKAD |
| A48–A50 Membaca dan menelusuri | Dashboard, matriks, penelusuran | **ADA** |
| A08–A09 Pemeriksaan kecukupan (GPM) | Belum ada | Tampilkan di halaman pratinjau impor: CPL yang belum punya mata kuliah pengukur |

### 10.3 Usulan isi template "Kerangka Kurikulum" (belum dibahas dengan dosen)

| Sheet | Kolom | Pemeriksaan saat pratinjau |
|---|---|---|
| Kurikulum | kode, versi, anggaran_poin (baku 144) | R-02: kode dan versi belum dipakai |
| MataKuliah | kode, nama, sks | R-06: kode unik; SKS > 0 |
| Penempatan | kode_mk, semester | R-08: sekali per kurikulum; mata kuliah ada |
| CPL | kode, pernyataan | R-10: kode unik; pernyataan wajib diisi (bukan teks pengganti) |
| Bobot | kode_mk, kode_cpl, bobot, alasan | R-12: > 0; R-13: pasangan unik; kedua kode ada |
| Target | kode_cpl, periode, ambang, target | 0–100; satu per CPL per periode |

Alur impor yang diusulkan:
1. Kaprodi mengunggah berkas.
2. Sistem memvalidasi setiap baris.
3. Sistem menampilkan **pratinjau**: galat per baris, ringkasan jumlah, dan cakupan tiap CPL.
4. Kaprodi menekan **Terapkan**. Bobot tersimpan berstatus usulan.
5. Kaprodi (setelah GPM memeriksa) menekan **Setujui**, lalu **Aktifkan kurikulum**.

Polanya mengikuti `import_cpl_workbook`: dry-run lalu apply, checksum, idempoten, dan provenance.

### 10.4 Dampak ke dokumen ICONIX Kaprodi (belum dikerjakan; tunggu keputusan pengguna dan dosen)

- Robustness dan sequence K-01 sampai K-05 sekarang dirancang memakai **form per entitas**. Bila implementasinya impor, desain dan kode tidak lagi cocok. Ini melanggar prinsip ICONIX bahwa rancangan harus bisa ditelusuri ke kode.
- Usulan pengganti:
  - Use case **"Impor kerangka kurikulum"**: unggah → validasi → pratinjau → terapkan. Boundary: Form Unggah Kerangka Kurikulum, Pratinjau Impor. Control: baca berkas, validasi baris, periksa aturan, simpan. Entity tetap sama.
  - Use case **"Setujui bobot"** dan **"Aktifkan kurikulum"**: tombol. Rancangannya bisa memakai ulang langkah 2 sequence K-05 dan sequence aktivasi.
  - K-06 bisa ikut impor (sheet Target) atau tetap form kecil.
- Class diagram: operasi `cek_*` di entity tetap terpakai. Perlu ditambah boundary impor dan, bila ada alasan tertulis, satu kelas pengolah impor (control class), karena ia mengoordinasikan banyak entity dalam satu transaksi.
- Brief lama berbasis form **jangan dihapus**. Simpan sebagai `README-v2-form.md` bila diganti, mengikuti pola `README-v1.md` yang sudah ada.

### 10.5 Keputusan yang masih ditunggu

- **Jalur cepat (workbook):** impor kerangka, bobot, dan nilai akhir; CPL langsung dihitung.
- **Jalur lengkap (CPMK):** dengan RPS, CPMK, dan asesmen.
- Saran yang sudah diberikan: jalur cepat untuk implementasi skripsi. Untuk Kaprodi, kedua jalur sama-sama butuh impor kerangka kurikulum, jadi pekerjaan Kaprodi bisa dimulai tanpa menunggu keputusan ini.

---

## 11. Langkah berikutnya yang disarankan (satu per satu)

1. Konfirmasi ke pengguna: apakah dokumen ICONIX Kaprodi **diganti ke strategi impor** (10.4), atau brief form dipertahankan sebagai rancangan ideal dan impor ditulis sebagai strategi realisasi?
2. Bila diganti: tulis teks use case "Impor kerangka kurikulum" dan "Setujui bobot" dulu, lalu minta persetujuan. Baru setelah itu buat brief robustness, sequence, dan pembaruan class diagram, dengan format brief yang sama (lihat `MASTER-CONTEXT-SEQUENCE.md` bagian 17).
3. Selesaikan pertanyaan terbuka 1–4 di bagian 9.
4. Bila diminta, buat template Excel contoh (`.xlsx`) sesuai 10.3, dengan data dummy, bukan data nyata.

## 12. Alat

- Membaca basis data: `sqlite3 -readonly obe-django/db.sqlite3 "…"`.
- PlantUML: jar lama sudah terhapus; unduh ulang versi 1.2024.7 bila perlu. Untuk robustness dan class pakai `!pragma layout smetana`.
- Skill activity diagram (bila perlu menyentuh activity): `.claude/skills/activity-diagram-proses-bisnis/`.
- Memori proyek: `~/.claude/projects/-Users-zoemohamed-project-research-system/memory/`, terutama `dosen-strategi-realisasi-impor.md`.
