# Brief: sequence diagram UC-03 — Kelola CPL

Versi 1 · 20 November 2026 · disusun menurut `../MASTER-CONTEXT-SEQUENCE.md` (v2).

Bagian 1–7 dan 9 adalah hasil analisis. **Agen ilustrator cukup mengikuti bagian 8.** Jangan menambah, menghapus, atau mengganti nama apa pun; kalau ada yang tidak jelas, kembalikan ke agen analisis.

---

## Bagian 1 — Identitas diagram

| Butir | Isi |
|---|---|
| Use case | UC-03 Kelola CPL, skenario **Tambahkan CPL pada kurikulum** |
| Aktor | Kaprodi |
| Kebutuhan | K-04 Membuat CPL (sequence 4) |
| Robustness sumber | Robustness diagram 4 (`../brief-robustness-UC03/README.md`) |
| Hasil yang diharapkan | Satu CPL baru tersimpan pada kurikulum yang dipilih, dan Kaprodi melihatnya di Daftar CPL |
| Prasyarat | Kaprodi sudah masuk ke sistem dan berwenang atas program studinya. Kurikulum tujuan sudah ada (UC-01). |
| Di luar lingkup | Mengubah CPL, dan status CPL. Teks UC-03 tidak menyebut status (lihat bagian 7). |

## Bagian 2 — Dasar domain

**Istilah** (glosarium master context 5.1): CPL, kurikulum.

**Aturan bisnis yang dijalankan**

| ID | Aturan | Sumber | Status |
|---|---|---|---|
| R-09 | CPL berlaku pada satu kurikulum | [B] [I] | pasti |
| R-10 | Kode CPL tidak boleh kembar dalam kurikulum dan versi yang sama | [I] | **perlu konfirmasi** |
| — | Kurikulum, kode, pernyataan, dan versi wajib diisi | [B] untuk kode dan pernyataan; [I] untuk versi | pasti |
| — | Pemilik CPL dicatat | [I] (kolom `owner`) | pasti |

**Selisih implementasi yang menyangkut use case ini** (tidak digambar sebagai rancangan)

| ID | Di `obe-django` | Di rancangan |
|---|---|---|
| S-01 | Form hanya ada di Django Admin dan hanya bisa dibuka superuser | Kaprodi punya Form CPL sendiri |
| S-05 | Status CPL memakai dua kata untuk keadaan yang sama (`Active` dan `Approved`) | Status tidak digambar sampai teks UC-03 memuatnya |
| S-06 | CPL tetap bisa ditambahkan ke kurikulum yang sudah disetujui | Tidak diputuskan di diagram; pertanyaan terbuka |
| S-UC03-a | Kurikulum dan pemilik diisi lewat kolom ID | Kaprodi memilih kurikulum dari daftar; pemilik diisi otomatis dari akun yang masuk |
| S-UC03-b | Bila penyimpanan gagal, Django menampilkan halaman galat umum | Form ditampilkan ulang dengan pesan galat |

## Bagian 3 — Daftar lifeline

| ID | Nama | Jenis | Tanggung jawab | Justifikasi |
|---|---|---|---|---|
| L1 | Kaprodi | Aktor | Mengisi data CPL dan menerima hasilnya | Aktor UC-03. Satu lifeline walau di robustness digambar dua kali. |
| L2 | Form CPL | Boundary | Menerima isian, memeriksa kelengkapan isian, meneruskan permintaan ke entity, menampilkan galat | Boundary masukan di robustness 4 |
| L3 | Curriculum | Entity | Menjawab apakah kurikulum ada | Entity yang dibaca control Validasi isian CPL |
| L4 | Cpl | Entity | Memeriksa keunikan kode, membuat dan menyimpan CPL baru | Entity yang dibaca dan ditulis di robustness 4 |
| L5 | Daftar CPL | Boundary | Menampilkan CPL yang baru tersimpan beserta konfirmasi | Boundary keluaran di robustness 4 |

**Tanpa control class**, dengan alasan yang sama seperti UC-01: pemeriksaan isian milik form, pemeriksaan dan penyimpanan data milik entity.

## Bagian 4 — Daftar pesan

Pesan bernomor adalah pemanggilan. Baris bertanda "—" di kolom No. adalah return message (KV-6), digambar karena hasilnya menentukan guard.

| No. | Dari | Ke | Operasi | Parameter | Jenis | Kondisi | Aturan |
|---|---|---|---|---|---|---|---|
| 1 | Kaprodi | Form CPL | pilih kurikulum, isi kode, pernyataan, dan versi, tekan Simpan | kurikulum, kode, pernyataan, versi | aksi aktor | — | — |
| 2 | Form CPL | Form CPL | `validasi_isian()` | — | ke diri sendiri | — | kelengkapan isian [B] [I] |
| 3 | Form CPL | Curriculum | `cek_ada(kurikulum) {kelas}` | kurikulum | sinkron, tingkat kelas | — | R-09 |
| — | Curriculum | Form CPL | `ada: ya/tidak` | — | return | — | — |
| 4 | Form CPL | Cpl | `cek_kode_unik(kurikulum, kode, versi) {kelas}` | kurikulum, kode, versi | sinkron, tingkat kelas | — | R-10 |
| — | Cpl | Form CPL | `unik: ya/tidak` | — | return | — | — |
| 5 | Form CPL | Cpl | `«create» buat(kurikulum, kode, pernyataan, versi, pemilik)` | lima parameter | pembuatan objek | isian valid | R-09 |
| 6 | Form CPL | Cpl | `simpan()` | — | sinkron | isian valid | KV-1 |
| — | Cpl | Form CPL | `tersimpan: ya/tidak` | — | return | isian valid | — |
| 7 | Form CPL | Daftar CPL | `tampilkan(cpl)` | CPL baru | sinkron | tersimpan | — |
| 8 | Daftar CPL | Kaprodi | tampilkan konfirmasi | — | sinkron | tersimpan | — |
| 9 | Form CPL | Kaprodi | tampilkan ulang form dengan pesan galat | — | sinkron | gagal simpan | KV-8 |
| 10 | Form CPL | Kaprodi | tampilkan ulang form dengan pesan galat | — | sinkron | isian tidak valid | KV-8 |

`pemilik` diisi sistem dari akun Kaprodi yang sedang masuk, bukan diketik, sama dengan UC-01.

## Bagian 5 — Pemetaan robustness ke sequence

| Control robustness | Realisasi operasi | Pemilik | Alasan desain |
|---|---|---|---|
| Validasi isian CPL | 2 `validasi_isian()` | Form CPL | Kelengkapan dan tipe isian adalah urusan antarmuka (KV-5) |
| Validasi isian CPL | 3 `cek_ada(kurikulum) {kelas}` | Curriculum | Keberadaan kurikulum dijawab oleh Curriculum. Operasi yang sama dengan UC-02 pesan 13. |
| Periksa aturan CPL | 4 `cek_kode_unik(kurikulum, kode, versi) {kelas}` | Cpl | Keunikan kode adalah aturan CPL (R-10). Tingkat kelas karena membandingkan dengan semua CPL kurikulum itu (KV-3). |
| Simpan CPL | 5 `«create» buat(…)`, 6 `simpan()` | Cpl | CPL membentuk dan menyimpan dirinya sendiri (KV-4, KV-1). Pengikatan ke kurikulum (UC-03 langkah 2) terjadi di sini, lewat parameter `kurikulum`. |
| Simpan CPL | 7 `tampilkan(cpl)` | Daftar CPL | Sambungan "berhasil" di robustness menjadi perpindahan ke halaman daftar |

Ketiga control robustness terealisasi; tidak ada control yang hilang.

## Bagian 6 — Keterlacakan

| Langkah use case | Pesan | Kebutuhan | Aturan dan sumbernya | Implementasi di `obe-django` (pelengkap) |
|---|---|---|---|---|
| 1 | 1 | K-04 | — | Halaman tambah `cpl` di Django Admin; hanya superuser (S-01); kurikulum dan pemilik diisi lewat kolom ID (S-UC03-a); status diketik pengguna (S-05) |
| 2 | 2–3 | K-04 | kelengkapan isian [B] [I]; R-09 [B] [I] | `DomainForm.is_valid()` dan `clean()` (`obe/admin.py`, `class DomainForm`), termasuk pencarian kolom relasi `curriculum` |
| 3 | 4 | K-04 | R-10 [I] | `validate_unique()`; `unique_together = (curriculum, code, version)` (`obe/models.py`, `class Cpl`) |
| 4 | 5–6 | K-04 | R-09 | `DomainAdmin.save_model()`: `full_clean()` lalu `save()`, di dalam `transaction.atomic` |
| 5 | 7–8 | K-04 | — | `response_add()`: arahkan ke halaman daftar dengan pesan berhasil |
| A1 | 9 | K-04 | — | Belum ada (S-UC03-b) |
| A2, A3 | 10 | K-04 | R-09, R-10 | Form ditampilkan ulang dengan pesan galat bawaan Django Admin |

## Bagian 7 — Catatan desain

1. **Operasi rancangan.** Semua operasi di bagian 4 adalah rancangan untuk `obeliks-v2` dan **belum ada di kode**. Untuk class diagram:
   - Form CPL: `validasi_isian()`
   - Curriculum: `cek_ada(kurikulum)` `{static}` (sudah tercatat dari UC-02)
   - Cpl: `cek_kode_unik(kurikulum, kode, versi)` `{static}`, `buat(kurikulum, kode, pernyataan, versi, pemilik)` «create», `simpan()`
   - Daftar CPL: `tampilkan(cpl)`
2. **Penyederhanaan yang dipakai.**
   - KV-4: lifeline Cpl digambar sejak atas walaupun CPL baru dibuat di pesan 5.
   - Pemeriksaan sebenarnya berhenti pada kegagalan pertama. Di diagram digabung menjadi satu `alt` dengan guard gabungan, sama dengan UC-01.
3. **Dua langkah teks UC-03 menjadi satu penyimpanan.** "Sistem mengikat CPL pada kurikulum" bukan tindakan terpisah; kurikulum ikut tersimpan sebagai bagian CPL di pesan 5–6. Sama dengan keputusan di robustness 4.
4. **Pesan 7 berjalan dari boundary ke boundary**, dengan alasan yang sama seperti pesan 7 di UC-01.
5. **Status CPL sengaja tidak digambar.** Kode mewajibkan status dan mengunci CPL yang berstatus `Active` atau `Approved`, tetapi teks UC-03 tidak menyebut status sama sekali. Bila status perlu masuk, teks UC-03 diperbarui lebih dulu.
6. **Teks use case di margin** adalah versi yang diperhalus dari `02-spesifikasi-use-case.md`, yang hanya berisi dua kalimat. `02-spesifikasi` perlu diperbarui agar sama.
7. **Asumsi yang perlu konfirmasi:** R-10, kode CPL unik dalam kurikulum dan versi yang sama. Hanya bersumber dari implementasi.
8. **Pertanyaan terbuka** (tidak dimasukkan ke diagram):
   - CPL baru berstatus apa, dan kapan CPL dikunci?
   - Bolehkah CPL ditambahkan ke kurikulum yang sudah aktif (S-06)?

---

## Bagian 8 — Instruksi penggambaran

### 8.1 Hasil yang diminta

- Satu diagram, kanvas putih, kira-kira **1600 × 1120 px** (landscape).
- Ekspor **PNG** dengan nama `04-sequence-UC03.png`, dan simpan file sumbernya dengan nama yang sama.
- Simpan di `obe-django/docs/iconix/`.

### 8.2 Notasi

Sama persis dengan sequence UC-01 (`../brief-sequence-UC01/README.md` bagian 8.2). Lingkaran entity sekitar 110 × 80 px. **Tanpa baris kedua di bawah nama lifeline.**

Gaya: hitam putih, garis 1,5 px, tanpa isi warna, tanpa bayangan, tanpa activation bar. Label pesan Arial/Helvetica 11 px, di atas garis, dengan latar putih. Nomor pesan ditulis di depan label. Return message tidak bernomor.

### 8.3 Lifeline (5 objek, kiri ke kanan)

| ID | Simbol | Nama | x |
|---|---|---|---|
| L1 | Aktor | Kaprodi | 480 |
| L2 | Boundary | Form CPL | 720 |
| L3 | Entity | Curriculum | 960 |
| L4 | Entity | Cpl | 1200 |
| L5 | Boundary | Daftar CPL | 1440 |

Kepala lifeline sejajar di y ≈ 110. Lifeline berakhir di y ≈ 1070.

### 8.4 Teks use case di margin kiri

Kolom x = 30 sampai 400, Arial/Helvetica 11 px, rata kiri. "Alur utama" dan "Alur alternatif" dicetak tebal.

| Teks (tulis persis) | Sejajar dengan pesan |
|---|---|
| **Alur utama** | di atas teks nomor 1 |
| 1. Kaprodi membuka Form CPL, memilih kurikulum, mengisi kode, pernyataan, dan versi CPL, lalu menekan Simpan. | 1 |
| 2. Sistem memeriksa kelengkapan isian dan memastikan kurikulum ada. | 2–3 |
| 3. Sistem memeriksa bahwa kode CPL belum dipakai di kurikulum dan versi itu. | 4 |
| 4. Sistem membuat CPL baru yang terikat pada kurikulum itu, lalu menyimpannya. | 5–6 |
| 5. Sistem menampilkan Daftar CPL beserta konfirmasi. | 7–8 |
| **Alur alternatif** | di atas teks A1 |
| A1. Penyimpanan gagal (langkah 4): form ditampilkan ulang dengan pesan galat. | 9 |
| A2. Isian tidak lengkap atau kurikulum tidak ada (langkah 2): form ditampilkan ulang dengan pesan galat. | 10 |
| A3. Kode CPL sudah dipakai (langkah 3): form ditampilkan ulang dengan pesan galat. | 10, di bawah A2 |

### 8.5 Pesan (urut dari atas ke bawah)

Tanda `↵` berarti pindah baris. Nilai y perkiraan; jarak antarpesan boleh disesuaikan asal urutannya sama.

| # | Dari | Ke | Jenis | Label (tulis persis) | y |
|---|---|---|---|---|---|
| 1 | Kaprodi | Form CPL | sinkron | 1. pilih kurikulum; isi kode, ↵ pernyataan, versi; tekan Simpan | 210 |
| 2 | Form CPL | Form CPL | ke diri sendiri | 2. validasi_isian() | 265 |
| 3 | Form CPL | Curriculum | sinkron | 3. cek_ada(kurikulum) {kelas} | 340 |
| — | Curriculum | Form CPL | return | ada: ya/tidak | 380 |
| 4 | Form CPL | Cpl | sinkron | 4. cek_kode_unik(kurikulum, kode, versi) {kelas} | 440 |
| — | Cpl | Form CPL | return | unik: ya/tidak | 480 |
| 5 | Form CPL | Cpl | pembuatan objek | 5. «create» buat(kurikulum, kode, ↵ pernyataan, versi, pemilik) | 565 |
| 6 | Form CPL | Cpl | sinkron | 6. simpan() | 630 |
| — | Cpl | Form CPL | return | tersimpan: ya/tidak | 670 |
| 7 | Form CPL | Daftar CPL | sinkron | 7. tampilkan(cpl) | 750 |
| 8 | Daftar CPL | Kaprodi | sinkron | 8. tampilkan konfirmasi | 805 |
| 9 | Form CPL | Kaprodi | sinkron | 9. tampilkan ulang form ↵ dengan pesan galat | 885 |
| 10 | Form CPL | Kaprodi | sinkron | 10. tampilkan ulang form ↵ dengan pesan galat | 990 |

Pesan 4, 5, 6, dan 8 melintasi lifeline lain di antaranya; itu benar, jangan dibelokkan.

### 8.6 Fragmen (dua `alt`, satu di dalam yang lain)

**`alt` luar**
- Bingkai y ≈ 515 sampai y ≈ 1025, x ≈ 440 sampai x ≈ 1520.
- Bagian atas (pesan 5 sampai 9), syarat: `[isian lengkap, kurikulum ada, dan kode belum dipakai]`
- Garis pemisah putus-putus di y ≈ 945.
- Bagian bawah (pesan 10), syarat: `[isian tidak lengkap, kurikulum tidak ada, atau kode sudah dipakai]`

**`alt` dalam**, di dalam bagian atas `alt` luar
- Bingkai y ≈ 700 sampai y ≈ 915, x ≈ 460 sampai x ≈ 1500.
- Bagian atas (pesan 7–8), syarat: `[tersimpan]`
- Garis pemisah putus-putus di y ≈ 840.
- Bagian bawah (pesan 9), syarat: `[gagal simpan]`

### 8.7 Catatan

Tidak ada catatan di diagram ini.

### 8.8 Larangan

1. **Tepat 5 lifeline.** Jangan menambah lifeline "Admin", "DomainForm", "Controller", "Sistem", "Database", "Program", "AppUser", atau "Validator".
2. **Jangan menulis keterangan teknologi di bawah nama lifeline.**
3. **Tulis nama operasi persis**, termasuk akhiran `{kelas}` dan awalan `«create»`.
4. **Jangan memakai nama method Django** seperti `is_valid()`, `clean()`, `full_clean()`, `validate_unique()`, `get()`, `save()`, atau `save_model()`.
5. **Kaprodi hanya bertukar pesan dengan boundary**, yaitu pesan 1, 8, 9, dan 10.
6. **Jangan menambah status CPL**, langkah "aktifkan CPL", atau "setujui CPL". Teks UC-03 tidak memuatnya.
7. **Jangan menambah aturan** seperti "kode harus berformat CPL-xx" atau "kurikulum harus aktif".
8. **Jangan mengarang kalimat pesan galat.** Pakai "tampilkan ulang form dengan pesan galat".
9. **Jangan menambah return message selain tiga yang ada di bagian 8.5.**
10. **Jangan memberi warna** dan jangan memberi judul besar di kanvas.

### 8.9 Cek sebelum menyerahkan

- [ ] 5 lifeline: 1 aktor, 2 boundary, 2 entity, urutan kiri ke kanan sesuai 8.3.
- [ ] 10 pesan bernomor 1–10 dan 3 return message tanpa nomor, urut dari atas ke bawah.
- [ ] Pesan 2 berupa pesan ke diri sendiri.
- [ ] Pesan 5 berlabel `«create»`; pesan 3 dan 4 berakhiran `{kelas}`.
- [ ] Dua fragmen `alt`, yang dalam berada di bagian atas yang luar.
- [ ] Teks use case di margin kiri, sejajar dengan pesannya.
- [ ] Tidak ada nama kelas atau method Django di gambar.
- [ ] PNG terbaca jelas saat diperbesar 100%.

### 8.10 Referensi (PlantUML)

```plantuml
@startuml 04-sequence-UC03
' Sequence diagram -- ICONIX langkah 3
' Use case: UC-03 Kelola CPL (K-04)
' Rancangan untuk obeliks-v2, mengikuti MASTER-CONTEXT-SEQUENCE v2
skinparam shadowing false
skinparam monochrome true
hide footbox

actor "Kaprodi" as KP
boundary "Form CPL" as F
entity "Curriculum" as C
entity "Cpl" as CP
boundary "Daftar CPL" as D

note left of KP
  **Alur utama**
  1. Kaprodi membuka Form CPL, memilih
  kurikulum, mengisi kode, pernyataan, dan
  versi CPL, lalu menekan Simpan.
end note
KP -> F : 1. pilih kurikulum; isi kode,\npernyataan, versi; tekan Simpan

note left of KP
  2. Sistem memeriksa kelengkapan isian
  dan memastikan kurikulum ada.
end note
F -> F : 2. validasi_isian()
F -> C : 3. cek_ada(kurikulum) {kelas}
C --> F : ada: ya/tidak

note left of KP
  3. Sistem memeriksa bahwa kode CPL belum
  dipakai di kurikulum dan versi itu.
end note
F -> CP : 4. cek_kode_unik(kurikulum, kode, versi) {kelas}
CP --> F : unik: ya/tidak

alt isian lengkap, kurikulum ada, dan kode belum dipakai
  note left of KP
    4. Sistem membuat CPL baru yang terikat
    pada kurikulum itu, lalu menyimpannya.
  end note
  F -> CP : 5. «create» buat(kurikulum, kode,\npernyataan, versi, pemilik)
  F -> CP : 6. simpan()
  CP --> F : tersimpan: ya/tidak
  alt tersimpan
    note left of KP
      5. Sistem menampilkan Daftar CPL
      beserta konfirmasi.
    end note
    F -> D : 7. tampilkan(cpl)
    D -> KP : 8. tampilkan konfirmasi
  else gagal simpan
    note left of KP
      **Alur alternatif**
      A1. Penyimpanan gagal (langkah 4): form
      ditampilkan ulang dengan pesan galat.
    end note
    F -> KP : 9. tampilkan ulang form\ndengan pesan galat
  end
else isian tidak lengkap, kurikulum tidak ada, atau kode sudah dipakai
  note left of KP
    A2. Isian tidak lengkap atau kurikulum tidak
    ada (langkah 2): form ditampilkan ulang
    dengan pesan galat.
    A3. Kode CPL sudah dipakai (langkah 3):
    form ditampilkan ulang dengan pesan galat.
  end note
  F -> KP : 10. tampilkan ulang form\ndengan pesan galat
end
@enduml
```

---

## Bagian 9 — Hasil quality gate

| Butir | Hasil | Catatan |
|---|---|---|
| A. Kebenaran sumber | lolos | Use case, robustness 4, dan K-04 sesuai bagian 1 |
| B. Kebenaran objek | lolos | 5 lifeline; tanpa control class |
| C. Kebenaran operasi | lolos | Ketiga control robustness terealisasi; semua operasi ditandai sebagai rancangan |
| D. Kebenaran alur | lolos | Pesan berhasil hanya setelah `simpan()` mengembalikan tersimpan; tiga alur gagal tercakup |
| E. Kebenaran UML | lolos | Arah panah, return, pesan ke diri sendiri, dan fragmen bersarang benar |
| F. Konsistensi lintas diagram | lolos dengan catatan | `cek_ada(kurikulum)` sama dengan UC-02; teks margin lebih rinci dari `02-spesifikasi` |
| G. Dasar domain | lolos dengan catatan | R-10 hanya bersumber [I]; status CPL dan S-06 tidak digambar |

**Vonis: PASS WITH DOCUMENTED ASSUMPTIONS**

Asumsi yang harus dikonfirmasi: R-10, dan dua pertanyaan terbuka di bagian 7 butir 8.
