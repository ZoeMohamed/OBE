# Brief: sequence diagram UC-12 (draf) — Tetapkan ambang dan target CPL

Versi 1 · 20 November 2026 · disusun menurut `../MASTER-CONTEXT-SEQUENCE.md` (v2).

Bagian 1–7 dan 9 adalah hasil analisis. **Agen ilustrator cukup mengikuti bagian 8.** Jangan menambah, menghapus, atau mengganti nama apa pun; kalau ada yang tidak jelas, kembalikan ke agen analisis.

**Penting:** teks use case UC-12 masih **draf** (lihat `../brief-robustness-UC12/README.md` bagian 0). Kalau draf itu diubah saat disetujui, brief ini ikut diperbarui.

---

## Bagian 1 — Identitas diagram

| Butir | Isi |
|---|---|
| Use case | UC-12 (draf) Tetapkan ambang dan target CPL |
| Aktor | Kaprodi |
| Kebutuhan | K-06 Menetapkan ambang dan target CPL (sequence 6) |
| Robustness sumber | Robustness diagram 6 (`../brief-robustness-UC12/README.md`) |
| Hasil yang diharapkan | Ambang dan target untuk satu CPL pada satu periode tersimpan beserta penetapnya, dan Kaprodi melihatnya di Daftar Ambang dan Target CPL |
| Prasyarat | Kaprodi sudah masuk ke sistem dan berwenang atas program studinya. CPL sudah ada (UC-03). Periode akademik dan kebijakan formula sudah terdaftar. |
| Di luar lingkup | Mengubah ambang dan target yang sudah ditetapkan; target untuk CPMK (R-19); membandingkan nilai mahasiswa dengan ambang (UC-09, UC-10). |

## Bagian 2 — Dasar domain

**Istilah** (glosarium master context 5.1): CPL, ambang, target, periode akademik, kebijakan formula.

- **Ambang**: nilai minimal agar seorang mahasiswa dinyatakan menguasai CPL.
- **Target**: persentase mahasiswa yang harus mencapai ambang agar program studi dinyatakan berhasil.

**Aturan bisnis yang dijalankan**

| ID | Aturan | Sumber | Status |
|---|---|---|---|
| R-16 | Ambang menilai mahasiswa; target menilai program studi | [B] [D] | pasti |
| R-17 | Ambang dan target ditetapkan per CPL per periode akademik | [B] [I] | pasti |
| R-18 | Ambang dan target mengacu pada kebijakan formula program studi | [I] | **perlu konfirmasi** |
| — | Satu CPL hanya punya satu ambang dan target pada satu periode | turunan R-17; perbaikan S-03 | **perlu konfirmasi** |
| — | Ambang dan target bernilai 0–100 | [D] nilai CPL berskala 0–100 dan target adalah persentase | **perlu konfirmasi** |
| — | Penetap dan waktu penetapan dicatat | [I] (kolom `set_by`, `set_at`) | pasti |

**Selisih implementasi yang menyangkut use case ini** (tidak digambar sebagai rancangan)

| ID | Di `obe-django` | Di rancangan |
|---|---|---|
| S-01 | Form hanya ada di Django Admin dan hanya bisa dibuka superuser | Kaprodi punya Form Ambang dan Target CPL sendiri |
| S-03 | Tidak ada batasan keunikan CPL + periode, dan baris langsung dikunci permanen begitu dibuat | Keunikan diperiksa (pesan 7); jalan koreksi masih pertanyaan terbuka |
| S-04 | Ambang tidak seragam (70 dan 60) | Tidak diputuskan di diagram; pertanyaan terbuka |
| S-UC12-a | Tidak ada pemeriksaan rentang 0–100 | Rentang diperiksa (pesan 6) |
| S-UC12-b | Penetap dan waktu penetapan diisi manual | Diisi otomatis dari akun yang masuk dan jam sistem |
| S-UC12-c | Bila penyimpanan gagal, Django menampilkan halaman galat umum | Form ditampilkan ulang dengan pesan galat |

## Bagian 3 — Daftar lifeline

| ID | Nama | Jenis | Tanggung jawab | Justifikasi |
|---|---|---|---|---|
| L1 | Kaprodi | Aktor | Memilih CPL, periode, dan kebijakan formula, mengisi ambang dan target, menerima hasilnya | Aktor UC-12. Satu lifeline walau di robustness digambar dua kali. |
| L2 | Form Ambang dan Target CPL | Boundary | Menerima isian, memeriksa kelengkapan isian, meneruskan permintaan ke entity, menampilkan galat | Boundary masukan di robustness 6 |
| L3 | Cpl | Entity | Menjawab apakah CPL ada | Dibaca control Validasi isian target |
| L4 | Period | Entity | Menjawab apakah periode ada | Dibaca control Validasi isian target |
| L5 | FormulaPolicy | Entity | Menjawab apakah kebijakan formula ada | Dibaca control Validasi isian target |
| L6 | OutcomeTarget | Entity | Memeriksa rentang nilai dan keunikan, membuat dan menyimpan ambang dan target | Dibaca dan ditulis di robustness 6 |
| L7 | Daftar Ambang dan Target CPL | Boundary | Menampilkan ambang dan target yang baru tersimpan beserta konfirmasi | Boundary keluaran di robustness 6 |

**Tanpa control class.** Walau ada empat entity, tiga di antaranya hanya dibaca untuk memastikan keberadaan; yang ditulis hanya satu (`OutcomeTarget`). Tidak ada koordinasi penulisan lintas objek.

## Bagian 4 — Daftar pesan

Pesan bernomor adalah pemanggilan. Baris bertanda "—" di kolom No. adalah return message (KV-6), digambar karena hasilnya menentukan guard.

| No. | Dari | Ke | Operasi | Parameter | Jenis | Kondisi | Aturan |
|---|---|---|---|---|---|---|---|
| 1 | Kaprodi | Form Ambang dan Target CPL | pilih CPL, periode, kebijakan formula; isi ambang dan target; tekan Simpan | CPL, periode, kebijakan formula, ambang, target | aksi aktor | — | — |
| 2 | Form | Form | `validasi_isian()` | — | ke diri sendiri | — | kelengkapan isian [I] |
| 3 | Form | Cpl | `cek_ada(cpl) {kelas}` | CPL | sinkron, tingkat kelas | — | R-17 |
| — | Cpl | Form | `ada: ya/tidak` | — | return | — | — |
| 4 | Form | Period | `cek_ada(periode) {kelas}` | periode | sinkron, tingkat kelas | — | R-17 |
| — | Period | Form | `ada: ya/tidak` | — | return | — | — |
| 5 | Form | FormulaPolicy | `cek_ada(kebijakan_formula) {kelas}` | kebijakan formula | sinkron, tingkat kelas | — | R-18 |
| — | FormulaPolicy | Form | `ada: ya/tidak` | — | return | — | — |
| 6 | Form | OutcomeTarget | `cek_rentang(ambang, target) {kelas}` | ambang, target | sinkron, tingkat kelas | — | rentang 0–100 [D] |
| — | OutcomeTarget | Form | `dalam rentang: ya/tidak` | — | return | — | — |
| 7 | Form | OutcomeTarget | `cek_target_unik(cpl, periode) {kelas}` | CPL, periode | sinkron, tingkat kelas | — | keunikan (turunan R-17) |
| — | OutcomeTarget | Form | `unik: ya/tidak` | — | return | — | — |
| 8 | Form | OutcomeTarget | `«create» buat(cpl, periode, kebijakan_formula, ambang, target, penetap)` | enam parameter | pembuatan objek | isian valid | R-16, R-17, R-18; penetap [I] |
| 9 | Form | OutcomeTarget | `simpan()` | — | sinkron | isian valid | KV-1 |
| — | OutcomeTarget | Form | `tersimpan: ya/tidak` | — | return | isian valid | — |
| 10 | Form | Daftar Ambang dan Target CPL | `tampilkan(target_cpl)` | target yang baru tersimpan | sinkron | tersimpan | — |
| 11 | Daftar Ambang dan Target CPL | Kaprodi | tampilkan konfirmasi | — | sinkron | tersimpan | — |
| 12 | Form | Kaprodi | tampilkan ulang form dengan pesan galat | — | sinkron | gagal simpan | KV-8 |
| 13 | Form | Kaprodi | tampilkan ulang form dengan pesan galat | — | sinkron | isian tidak valid | KV-8 |

"Form" di tabel ini berarti Form Ambang dan Target CPL. `penetap` diisi sistem dari akun Kaprodi yang sedang masuk; waktu penetapan diisi dari jam sistem saat `buat()`.

## Bagian 5 — Pemetaan robustness ke sequence

| Control robustness | Realisasi operasi | Pemilik | Alasan desain |
|---|---|---|---|
| Validasi isian target | 2 `validasi_isian()` | Form Ambang dan Target CPL | Kelengkapan dan tipe isian adalah urusan antarmuka (KV-5) |
| Validasi isian target | 3 `cek_ada(cpl) {kelas}` | Cpl | Keberadaan CPL dijawab oleh Cpl. Operasi yang sama dengan UC-04 pesan 4. |
| Validasi isian target | 4 `cek_ada(periode) {kelas}` | Period | Keberadaan periode dijawab oleh Period |
| Validasi isian target | 5 `cek_ada(kebijakan_formula) {kelas}` | FormulaPolicy | Keberadaan kebijakan formula dijawab oleh FormulaPolicy |
| Periksa aturan target | 6 `cek_rentang(ambang, target) {kelas}` | OutcomeTarget | Nilai yang diizinkan adalah aturan bisnis entity (KV-5). Tingkat kelas karena objeknya belum dibuat. Sama polanya dengan `cek_bobot_positif` di UC-04. |
| Periksa aturan target | 7 `cek_target_unik(cpl, periode) {kelas}` | OutcomeTarget | Keunikan per CPL per periode milik OutcomeTarget. Tingkat kelas karena membandingkan dengan semua target (KV-3). |
| Simpan target | 8 `«create» buat(…)`, 9 `simpan()` | OutcomeTarget | Objek membentuk dan menyimpan dirinya sendiri, termasuk mencatat penetap dan waktunya (KV-4, KV-1) |
| Simpan target | 10 `tampilkan(target_cpl)` | Daftar Ambang dan Target CPL | Sambungan "berhasil" di robustness menjadi perpindahan ke halaman daftar |

Ketiga control robustness terealisasi; tidak ada control yang hilang.

## Bagian 6 — Keterlacakan

| Langkah use case | Pesan | Kebutuhan | Aturan dan sumbernya | Implementasi di `obe-django` (pelengkap) |
|---|---|---|---|---|
| 1 | 1 | K-06 | — | Halaman tambah `outcome_target` di Django Admin; hanya superuser (S-01); relasi diisi lewat kolom ID |
| 2 | 2–5 | K-06 | kelengkapan isian [I]; R-17; R-18 [I] | `DomainForm.is_valid()` dan `clean()`, termasuk pencarian kolom relasi `cpl`, `period`, `formula` |
| 3 | 6 | K-06 | rentang 0–100 [D] | Belum ada (S-UC12-a) |
| 3 | 7 | K-06 | keunikan | Belum ada; model `OutcomeTarget` tidak punya `unique_together` (S-03) |
| 4 | 8–9 | K-06 | R-16, R-17, R-18; penetap [I] | `DomainAdmin.save_model()`: `full_clean()` (termasuk `outcome_target_check_0`: CPL atau CPMK, salah satu) lalu `save()`. `set_by` dan `set_at` diisi manual (S-UC12-b). |
| 5 | 10–11 | K-06 | — | `response_add()`: arahkan ke halaman daftar dengan pesan berhasil |
| A3 | 12 | K-06 | — | Belum ada (S-UC12-c) |
| A1, A2 | 13 | K-06 | R-17, R-18, rentang, keunikan | Form ditampilkan ulang dengan pesan galat bawaan Django Admin, hanya untuk isian kosong dan relasi tidak ditemukan |

## Bagian 7 — Catatan desain

1. **Operasi rancangan.** Semua operasi di bagian 4 adalah rancangan untuk `obeliks-v2` dan **belum ada di kode**. Untuk class diagram:
   - Form Ambang dan Target CPL: `validasi_isian()`
   - Cpl: `cek_ada(cpl)` `{static}` (sudah tercatat dari UC-04)
   - Period: `cek_ada(periode)` `{static}`
   - FormulaPolicy: `cek_ada(kebijakan_formula)` `{static}`
   - OutcomeTarget: `cek_rentang(ambang, target)` `{static}`, `cek_target_unik(cpl, periode)` `{static}`, `buat(cpl, periode, kebijakan_formula, ambang, target, penetap)` «create», `simpan()`
   - Daftar Ambang dan Target CPL: `tampilkan(target_cpl)`
2. **Penyederhanaan yang dipakai.**
   - KV-4: lifeline OutcomeTarget digambar sejak atas walaupun objek barunya dibuat di pesan 8.
   - Pemeriksaan sebenarnya berhenti pada kegagalan pertama. Di diagram digabung menjadi satu `alt` dengan guard gabungan. "Data acuan" di guard berarti CPL, periode, dan kebijakan formula.
3. **Pesan 10 berjalan dari boundary ke boundary**, dengan alasan yang sama seperti pesan 7 di UC-01.
4. **Nomor alur alternatif mengikuti draf UC-12**: A1 isian atau data acuan, A2 nilai atau keunikan, A3 penyimpanan gagal. Urutannya berbeda dari sequence lain karena mengikuti teks use case-nya.
5. **Asumsi yang perlu konfirmasi:** draf UC-12 secara keseluruhan; R-18; keunikan per CPL per periode; rentang 0–100.
6. **Pertanyaan terbuka** (tidak dimasukkan ke diagram):
   - Apakah ambang dan target per CPL boleh berbeda dari angka di kebijakan formula (S-04)?
   - Apakah kebijakan formula dipilih Kaprodi, atau sistem memakai yang sedang berlaku?
   - Bagaimana memperbaiki ambang atau target yang salah ketik (S-03)?

---

## Bagian 8 — Instruksi penggambaran

### 8.1 Hasil yang diminta

- Satu diagram, kanvas putih, kira-kira **1900 × 1390 px**.
- Ekspor **PNG** dengan nama `04-sequence-UC12.png`, dan simpan file sumbernya dengan nama yang sama.
- Simpan di `obe-django/docs/iconix/`.

### 8.2 Notasi

Sama persis dengan sequence UC-01 (`../brief-sequence-UC01/README.md` bagian 8.2). Lingkaran entity sekitar 110 × 80 px supaya `FormulaPolicy` dan `OutcomeTarget` muat. **Tanpa baris kedua di bawah nama lifeline.**

Gaya: hitam putih, garis 1,5 px, tanpa isi warna, tanpa bayangan, tanpa activation bar. Label pesan Arial/Helvetica 11 px, di atas garis, dengan latar putih. Nomor pesan ditulis di depan label. Return message tidak bernomor.

### 8.3 Lifeline (7 objek, kiri ke kanan)

| ID | Simbol | Nama | x |
|---|---|---|---|
| L1 | Aktor | Kaprodi | 480 |
| L2 | Boundary | Form Ambang ↵ dan Target CPL | 700 |
| L3 | Entity | Cpl | 920 |
| L4 | Entity | Period | 1110 |
| L5 | Entity | FormulaPolicy | 1300 |
| L6 | Entity | OutcomeTarget | 1520 |
| L7 | Boundary | Daftar Ambang ↵ dan Target CPL | 1760 |

Kepala lifeline sejajar di y ≈ 110. Lifeline berakhir di y ≈ 1340.

### 8.4 Teks use case di margin kiri

Kolom x = 30 sampai 400, Arial/Helvetica 11 px, rata kiri. "Alur utama" dan "Alur alternatif" dicetak tebal.

| Teks (tulis persis) | Sejajar dengan pesan |
|---|---|
| **Alur utama** | di atas teks nomor 1 |
| 1. Kaprodi membuka Form Ambang dan Target CPL, memilih CPL, periode akademik, dan kebijakan formula, mengisi ambang dan target, lalu menekan Simpan. | 1 |
| 2. Sistem memeriksa kelengkapan isian dan memastikan CPL, periode, serta kebijakan formula ada. | 2–5 |
| 3. Sistem memeriksa bahwa ambang dan target bernilai 0–100 dan CPL itu belum punya target pada periode yang sama. | 6–7 |
| 4. Sistem menyimpan ambang dan target beserta penetapnya. | 8–9 |
| 5. Sistem menampilkan Daftar Ambang dan Target CPL beserta konfirmasi. | 10–11 |
| **Alur alternatif** | di atas teks A3 |
| A3. Penyimpanan gagal (langkah 4): form ditampilkan ulang dengan pesan galat. | 12 |
| A1. Isian tidak lengkap, atau CPL, periode, atau kebijakan formula tidak ada (langkah 2): form ditampilkan ulang dengan pesan galat. | 13 |
| A2. Nilai di luar 0–100, atau CPL sudah punya target pada periode itu (langkah 3): form ditampilkan ulang dengan pesan galat. | 13, di bawah A1 |

### 8.5 Pesan (urut dari atas ke bawah)

Tanda `↵` berarti pindah baris. Nilai y perkiraan; jarak antarpesan boleh disesuaikan asal urutannya sama.

| # | Dari | Ke | Jenis | Label (tulis persis) | y |
|---|---|---|---|---|---|
| 1 | Kaprodi | Form Ambang dan Target CPL | sinkron | 1. pilih CPL, periode, kebijakan formula; ↵ isi ambang, target; tekan Simpan | 210 |
| 2 | Form Ambang dan Target CPL | Form Ambang dan Target CPL | ke diri sendiri | 2. validasi_isian() | 270 |
| 3 | Form Ambang dan Target CPL | Cpl | sinkron | 3. cek_ada(cpl) {kelas} | 335 |
| — | Cpl | Form Ambang dan Target CPL | return | ada: ya/tidak | 375 |
| 4 | Form Ambang dan Target CPL | Period | sinkron | 4. cek_ada(periode) {kelas} | 430 |
| — | Period | Form Ambang dan Target CPL | return | ada: ya/tidak | 470 |
| 5 | Form Ambang dan Target CPL | FormulaPolicy | sinkron | 5. cek_ada(kebijakan_formula) {kelas} | 525 |
| — | FormulaPolicy | Form Ambang dan Target CPL | return | ada: ya/tidak | 565 |
| 6 | Form Ambang dan Target CPL | OutcomeTarget | sinkron | 6. cek_rentang(ambang, target) {kelas} | 620 |
| — | OutcomeTarget | Form Ambang dan Target CPL | return | dalam rentang: ya/tidak | 660 |
| 7 | Form Ambang dan Target CPL | OutcomeTarget | sinkron | 7. cek_target_unik(cpl, periode) {kelas} | 715 |
| — | OutcomeTarget | Form Ambang dan Target CPL | return | unik: ya/tidak | 755 |
| 8 | Form Ambang dan Target CPL | OutcomeTarget | pembuatan objek | 8. «create» buat(cpl, periode, kebijakan_formula, ↵ ambang, target, penetap) | 845 |
| 9 | Form Ambang dan Target CPL | OutcomeTarget | sinkron | 9. simpan() | 910 |
| — | OutcomeTarget | Form Ambang dan Target CPL | return | tersimpan: ya/tidak | 950 |
| 10 | Form Ambang dan Target CPL | Daftar Ambang dan Target CPL | sinkron | 10. tampilkan(target_cpl) | 1030 |
| 11 | Daftar Ambang dan Target CPL | Kaprodi | sinkron | 11. tampilkan konfirmasi | 1085 |
| 12 | Form Ambang dan Target CPL | Kaprodi | sinkron | 12. tampilkan ulang form ↵ dengan pesan galat | 1165 |
| 13 | Form Ambang dan Target CPL | Kaprodi | sinkron | 13. tampilkan ulang form ↵ dengan pesan galat | 1270 |

Banyak pesan melintasi lifeline lain di antaranya; itu benar, jangan dibelokkan.

### 8.6 Fragmen (dua `alt`, satu di dalam yang lain)

**`alt` luar**
- Bingkai y ≈ 790 sampai y ≈ 1305, x ≈ 440 sampai x ≈ 1840.
- Bagian atas (pesan 8 sampai 12), syarat: `[isian lengkap, data acuan ada, nilai dalam rentang, dan target belum ada]`
- Garis pemisah putus-putus di y ≈ 1225.
- Bagian bawah (pesan 13), syarat: `[isian tidak lengkap, data acuan tidak ada, nilai di luar rentang, atau target sudah ada]`

**`alt` dalam**, di dalam bagian atas `alt` luar
- Bingkai y ≈ 980 sampai y ≈ 1195, x ≈ 460 sampai x ≈ 1820.
- Bagian atas (pesan 10–11), syarat: `[tersimpan]`
- Garis pemisah putus-putus di y ≈ 1120.
- Bagian bawah (pesan 12), syarat: `[gagal simpan]`

### 8.7 Catatan (1)

Di kanan lifeline OutcomeTarget, sekitar x 1550–1730, y 805–875. Hubungkan dengan garis putus-putus tipis ke ujung pesan 8. Isinya (tulis persis):

> Penetap dan waktu penetapan dicatat.

### 8.8 Larangan

1. **Tepat 7 lifeline.** Jangan menambah lifeline "Admin", "DomainForm", "Controller", "Sistem", "Database", "Cpmk", "AppUser", atau "Validator".
2. **Jangan menulis keterangan teknologi di bawah nama lifeline.**
3. **Tulis nama operasi persis**, termasuk akhiran `{kelas}` dan awalan `«create»`.
4. **Jangan memakai nama method Django** seperti `is_valid()`, `clean()`, `full_clean()`, `get()`, `save()`, atau `save_model()`.
5. **Kaprodi hanya bertukar pesan dengan boundary**, yaitu pesan 1, 11, 12, dan 13.
6. **Jangan menambah aturan** seperti "ambang harus 70", "target minimal 75", atau "ambang sama dengan kebijakan formula".
7. **Jangan menambah langkah menghitung capaian, mengubah target, atau menyetujui target.**
8. **Jangan mengarang kalimat pesan galat.** Pakai "tampilkan ulang form dengan pesan galat".
9. **Jangan menambah return message selain enam yang ada di bagian 8.5.**
10. **Jangan memberi warna** dan jangan memberi judul besar di kanvas.

### 8.9 Cek sebelum menyerahkan

- [ ] 7 lifeline: 1 aktor, 2 boundary, 4 entity, urutan kiri ke kanan sesuai 8.3.
- [ ] 13 pesan bernomor 1–13 dan 6 return message tanpa nomor, urut dari atas ke bawah.
- [ ] Pesan 2 berupa pesan ke diri sendiri.
- [ ] Pesan 8 berlabel `«create»`; pesan 3–7 berakhiran `{kelas}`.
- [ ] Dua fragmen `alt`, yang dalam berada di bagian atas yang luar.
- [ ] Satu catatan, terhubung ke pesan 8.
- [ ] Teks use case di margin kiri, sejajar dengan pesannya.
- [ ] `FormulaPolicy` dan `OutcomeTarget` terbaca utuh di dalam lingkarannya.
- [ ] Tidak ada nama kelas atau method Django di gambar.
- [ ] PNG terbaca jelas saat diperbesar 100%.

### 8.10 Referensi (PlantUML)

```plantuml
@startuml 04-sequence-UC12
' Sequence diagram -- ICONIX langkah 3
' Use case: UC-12 (draf) Tetapkan ambang dan target CPL (K-06)
' Rancangan untuk obeliks-v2, mengikuti MASTER-CONTEXT-SEQUENCE v2
skinparam shadowing false
skinparam monochrome true
hide footbox

actor "Kaprodi" as KP
boundary "Form Ambang\ndan Target CPL" as F
entity "Cpl" as CP
entity "Period" as PE
entity "FormulaPolicy" as FP
entity "OutcomeTarget" as OT
boundary "Daftar Ambang\ndan Target CPL" as D

note left of KP
  **Alur utama**
  1. Kaprodi membuka Form Ambang dan Target
  CPL, memilih CPL, periode akademik, dan
  kebijakan formula, mengisi ambang dan
  target, lalu menekan Simpan.
end note
KP -> F : 1. pilih CPL, periode, kebijakan formula;\nisi ambang, target; tekan Simpan

note left of KP
  2. Sistem memeriksa kelengkapan isian dan
  memastikan CPL, periode, serta kebijakan
  formula ada.
end note
F -> F : 2. validasi_isian()
F -> CP : 3. cek_ada(cpl) {kelas}
CP --> F : ada: ya/tidak
F -> PE : 4. cek_ada(periode) {kelas}
PE --> F : ada: ya/tidak
F -> FP : 5. cek_ada(kebijakan_formula) {kelas}
FP --> F : ada: ya/tidak

note left of KP
  3. Sistem memeriksa bahwa ambang dan target
  bernilai 0–100 dan CPL itu belum punya
  target pada periode yang sama.
end note
F -> OT : 6. cek_rentang(ambang, target) {kelas}
OT --> F : dalam rentang: ya/tidak
F -> OT : 7. cek_target_unik(cpl, periode) {kelas}
OT --> F : unik: ya/tidak

alt isian lengkap, data acuan ada, nilai dalam rentang, dan target belum ada
  note left of KP
    4. Sistem menyimpan ambang dan target
    beserta penetapnya.
  end note
  F -> OT : 8. «create» buat(cpl, periode, kebijakan_formula,\nambang, target, penetap)
  note right of OT
    Penetap dan waktu
    penetapan dicatat.
  end note
  F -> OT : 9. simpan()
  OT --> F : tersimpan: ya/tidak
  alt tersimpan
    note left of KP
      5. Sistem menampilkan Daftar Ambang dan
      Target CPL beserta konfirmasi.
    end note
    F -> D : 10. tampilkan(target_cpl)
    D -> KP : 11. tampilkan konfirmasi
  else gagal simpan
    note left of KP
      **Alur alternatif**
      A3. Penyimpanan gagal (langkah 4): form
      ditampilkan ulang dengan pesan galat.
    end note
    F -> KP : 12. tampilkan ulang form\ndengan pesan galat
  end
else isian tidak lengkap, data acuan tidak ada, nilai di luar rentang, atau target sudah ada
  note left of KP
    A1. Isian tidak lengkap, atau CPL, periode,
    atau kebijakan formula tidak ada (langkah 2):
    form ditampilkan ulang dengan pesan galat.
    A2. Nilai di luar 0–100, atau CPL sudah punya
    target pada periode itu (langkah 3): form
    ditampilkan ulang dengan pesan galat.
  end note
  F -> KP : 13. tampilkan ulang form\ndengan pesan galat
end
@enduml
```

---

## Bagian 9 — Hasil quality gate

| Butir | Hasil | Catatan |
|---|---|---|
| A. Kebenaran sumber | lolos dengan catatan | Teks use case masih draf UC-12 |
| B. Kebenaran objek | lolos | 7 lifeline; tanpa control class, alasan di bagian 3 |
| C. Kebenaran operasi | lolos | Ketiga control robustness terealisasi; semua operasi ditandai sebagai rancangan |
| D. Kebenaran alur | lolos | Pesan berhasil hanya setelah `simpan()` mengembalikan tersimpan; tiga alur gagal tercakup |
| E. Kebenaran UML | lolos | Arah panah, return, pesan ke diri sendiri, dan fragmen bersarang benar |
| F. Konsistensi lintas diagram | lolos | Sesuai robustness 6; `cek_ada(cpl)` sama dengan UC-04 |
| G. Dasar domain | lolos dengan catatan | R-18, keunikan, dan rentang belum dikonfirmasi; S-03 dan S-04 tidak digambar sebagai rancangan |

**Vonis: PASS WITH DOCUMENTED ASSUMPTIONS**

Asumsi yang harus dikonfirmasi: persetujuan draf UC-12, R-18, keunikan per CPL per periode, rentang 0–100, dan tiga pertanyaan terbuka di bagian 7 butir 6.
