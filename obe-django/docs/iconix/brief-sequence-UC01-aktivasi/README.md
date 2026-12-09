# Brief: sequence diagram UC-01 langkah 3 — Aktifkan kurikulum

Versi 1 · 20 November 2026 · disusun menurut `../MASTER-CONTEXT-SEQUENCE.md` (v2).

Bagian 1–7 dan 9 adalah hasil analisis. **Agen ilustrator cukup mengikuti bagian 8.** Jangan menambah, menghapus, atau mengganti nama apa pun; kalau ada yang tidak jelas, kembalikan ke agen analisis.

**Catatan lingkup:** diagram ini hanya diperlukan bila K-01 di analisis kebutuhan memuat "mengaktifkan kurikulum". Bila tidak, hapus langkah 3 dari teks UC-01, lalu brief ini dan `../brief-robustness-UC01-aktivasi/` tidak dipakai.

---

## Bagian 1 — Identitas diagram

| Butir | Isi |
|---|---|
| Use case | UC-01 Kelola kurikulum, langkah 3 **Aktifkan kurikulum** |
| Aktor | Kaprodi |
| Kebutuhan | K-01 Mengelola kurikulum (tambahan untuk sequence 1) |
| Robustness sumber | Robustness tambahan K-01 (`../brief-robustness-UC01-aktivasi/README.md`) |
| Hasil yang diharapkan | Kurikulum yang dipilih berstatus aktif dengan tanggal aktif tercatat, dan Kaprodi melihatnya di Daftar Kurikulum |
| Prasyarat | Kaprodi sudah masuk ke sistem dan berwenang atas program studinya. Kurikulum sudah dibuat dan berstatus belum aktif (UC-01 langkah 1–2, `../brief-sequence-UC01/`). |
| Di luar lingkup | Menonaktifkan kurikulum, mengganti kurikulum lama, dan membuat versi baru |

## Bagian 2 — Dasar domain

**Istilah** (glosarium master context 5.1): kurikulum.

**Aturan bisnis yang dijalankan**

| ID | Aturan | Sumber | Status |
|---|---|---|---|
| — | Kurikulum baru berstatus belum aktif | [B] UC-01 langkah 2 | pasti |
| R-03 | Kurikulum aktif tidak diubah lagi; perubahan menuntut versi baru | [B] [I] | pasti |
| — | Tanggal aktif dicatat | [I] (kolom `approved_at`) | **perlu konfirmasi** |

**Selisih implementasi yang menyangkut use case ini** (tidak digambar sebagai rancangan)

| ID | Di `obe-django` | Di rancangan |
|---|---|---|
| S-01 | Hanya superuser lewat Django Admin | Kaprodi punya Form Aktivasi Kurikulum sendiri |
| S-05 | Status aktif ditulis `Approved` atau `Active` | Satu kata: aktif |
| S-UC01-d | Tidak ada tombol Aktifkan; status diketik di kolom status (pola yang sama dengan S-07) | Aktivasi adalah tindakan sendiri, `aktifkan()` |
| S-UC01-e | `approved_at` diisi manual | Tanggal aktif dicatat sistem |
| S-UC01-f | Kurikulum aktif tampil hanya-baca; kiriman paksa ditolak dengan galat 403 | Form ditampilkan ulang dengan pesan galat |
| S-UC01-c | Bila penyimpanan gagal, Django menampilkan halaman galat umum | Form ditampilkan ulang dengan pesan galat |

## Bagian 3 — Daftar lifeline

| ID | Nama | Jenis | Tanggung jawab | Justifikasi |
|---|---|---|---|---|
| L1 | Kaprodi | Aktor | Memilih kurikulum dan meminta aktivasi, menerima hasilnya | Aktor UC-01 |
| L2 | Form Aktivasi Kurikulum | Boundary | Menerima pilihan kurikulum, meneruskan permintaan ke entity, menampilkan galat | Boundary masukan di robustness tambahan |
| L3 | Curriculum | Entity | Memeriksa statusnya sendiri, mengaktifkan dirinya, dan menyimpan | Entity yang dibaca dan ditulis di robustness tambahan |
| L4 | Daftar Kurikulum | Boundary | Menampilkan kurikulum yang baru aktif beserta konfirmasi | Boundary keluaran, sama dengan sequence 1 |

**Tanpa control class.** Aktivasi hanya menyentuh satu objek.

## Bagian 4 — Daftar pesan

Pesan bernomor adalah pemanggilan. Baris bertanda "—" di kolom No. adalah return message (KV-6), digambar karena hasilnya menentukan guard.

| No. | Dari | Ke | Operasi | Parameter | Jenis | Kondisi | Aturan |
|---|---|---|---|---|---|---|---|
| 1 | Kaprodi | Form Aktivasi Kurikulum | pilih kurikulum, tekan Aktifkan | kurikulum | aksi aktor | — | — |
| 2 | Form Aktivasi Kurikulum | Curriculum | `cek_belum_aktif()` | — | sinkron | — | R-03 |
| — | Curriculum | Form Aktivasi Kurikulum | `belum aktif: ya/tidak` | — | return | — | — |
| 3 | Form Aktivasi Kurikulum | Curriculum | `aktifkan()` | — | sinkron | belum aktif | R-03; tanggal aktif [I] |
| 4 | Form Aktivasi Kurikulum | Curriculum | `simpan()` | — | sinkron | belum aktif | KV-1 |
| — | Curriculum | Form Aktivasi Kurikulum | `tersimpan: ya/tidak` | — | return | belum aktif | — |
| 5 | Form Aktivasi Kurikulum | Daftar Kurikulum | `tampilkan(kurikulum)` | kurikulum yang baru aktif | sinkron | tersimpan | — |
| 6 | Daftar Kurikulum | Kaprodi | tampilkan konfirmasi | — | sinkron | tersimpan | — |
| 7 | Form Aktivasi Kurikulum | Kaprodi | tampilkan ulang form dengan pesan galat | — | sinkron | gagal simpan | KV-8 |
| 8 | Form Aktivasi Kurikulum | Kaprodi | tampilkan ulang form dengan pesan galat | — | sinkron | sudah aktif | KV-8 |

## Bagian 5 — Pemetaan robustness ke sequence

| Control robustness | Realisasi operasi | Pemilik | Alasan desain |
|---|---|---|---|
| Periksa status kurikulum | 2 `cek_belum_aktif()` | Curriculum | Status milik kurikulum itu sendiri. Operasi tingkat objek, dikirim ke kurikulum yang dipilih. Polanya sama dengan `cek_belum_disetujui()` di UC-04. |
| Simpan aktivasi | 3 `aktifkan()` | Curriculum | Perubahan status adalah aturan bisnis kurikulum. Sama polanya dengan `setujui()` di UC-04. |
| Simpan aktivasi | 4 `simpan()` | Curriculum | KV-1 |
| Simpan aktivasi | 5 `tampilkan(kurikulum)` | Daftar Kurikulum | Sambungan "berhasil" di robustness |

Kedua control robustness terealisasi; tidak ada control yang hilang.

## Bagian 6 — Keterlacakan

| Langkah use case | Pesan | Kebutuhan | Aturan dan sumbernya | Implementasi di `obe-django` (pelengkap) |
|---|---|---|---|---|
| 3 (dipecah: 1) | 1 | K-01 | — | Membuka halaman ubah kurikulum di Django Admin; tidak ada tombol Aktifkan (S-UC01-d) |
| 3 (dipecah: 2) | 2 | K-01 | R-03 [B] [I] | `DomainAdmin.frozen()`: `curriculum` termasuk `VERSIONED`, baris `Approved`/`Active` dikunci |
| 3 (dipecah: 3) | 3–4 | K-01 | R-03; tanggal aktif [I] | Pengguna mengetik status dan `approved_at`, lalu `save_model()` (S-UC01-d, S-UC01-e) |
| 3 (dipecah: 4) | 5–6 | K-01 | — | `response_change()`: arahkan ke halaman daftar dengan pesan berhasil |
| A1 | 7 | K-01 | — | Belum ada (S-UC01-c) |
| A2 | 8 | K-01 | R-03 | Form hanya-baca tanpa tombol Simpan (S-UC01-f) |

## Bagian 7 — Catatan desain

1. **Diagram terpisah dari sequence 1.** Robustness-nya terpisah, jadi sequence-nya juga terpisah supaya pasangan robustness–sequence tetap satu lawan satu. Bila dosen meminta satu sequence per use case, diagram ini bisa digabung ke `../brief-sequence-UC01/` sebagai "Langkah 2 — Aktifkan kurikulum", seperti dua langkah di sequence UC-02 dan UC-04.
2. **Operasi rancangan.** Semua operasi di bagian 4 adalah rancangan untuk `obeliks-v2` dan **belum ada di kode**. Untuk class diagram:
   - Form Aktivasi Kurikulum: tidak punya operasi sendiri di diagram ini
   - Curriculum: `cek_belum_aktif()`, `aktifkan()` (ditambahkan ke operasi dari sequence 1)
   - Daftar Kurikulum: `tampilkan(kurikulum)` (sudah tercatat dari sequence 1)
   - Atribut `tanggal_aktif` di Curriculum untuk class diagram.
3. **Tanpa `validasi_isian()`.** Kaprodi hanya memilih kurikulum dan menekan Aktifkan; tidak ada isian.
4. **Lifeline Curriculum mewakili kurikulum yang dipilih.** Tidak ada `«create»` di diagram ini.
5. **Pesan 5 berjalan dari boundary ke boundary**, dengan alasan yang sama seperti pesan 7 di sequence 1.
6. **Teks use case di margin** memecah langkah 3 UC-01 menjadi empat langkah kecil, dinomori 1–4 untuk diagram ini. `02-spesifikasi` perlu diperbarui agar sama.
7. **Asumsi yang perlu konfirmasi:** K-01 memang memuat aktivasi; tanggal aktif dicatat sistem.
8. **Pertanyaan terbuka** (tidak dimasukkan ke diagram): bolehkah lebih dari satu kurikulum aktif dalam satu program studi; apakah kurikulum lama otomatis berhenti berlaku; apakah "masa berlaku" ikut menentukan kapan boleh diaktifkan.

---

## Bagian 8 — Instruksi penggambaran

### 8.1 Hasil yang diminta

- Satu diagram, kanvas putih, kira-kira **1320 × 940 px**.
- Ekspor **PNG** dengan nama `04-sequence-UC01-aktivasi.png`, dan simpan file sumbernya dengan nama yang sama.
- Simpan di `obe-django/docs/iconix/`.

### 8.2 Notasi

Sama persis dengan sequence UC-01 (`../brief-sequence-UC01/README.md` bagian 8.2). **Tanpa baris kedua di bawah nama lifeline.**

Gaya: hitam putih, garis 1,5 px, tanpa isi warna, tanpa bayangan, tanpa activation bar. Label pesan Arial/Helvetica 11 px, di atas garis, dengan latar putih. Nomor pesan ditulis di depan label. Return message tidak bernomor.

### 8.3 Lifeline (4 objek, kiri ke kanan)

| ID | Simbol | Nama | x |
|---|---|---|---|
| L1 | Aktor | Kaprodi | 480 |
| L2 | Boundary | Form Aktivasi ↵ Kurikulum | 720 |
| L3 | Entity | Curriculum | 960 |
| L4 | Boundary | Daftar Kurikulum | 1200 |

Kepala lifeline sejajar di y ≈ 110. Lifeline berakhir di y ≈ 890.

### 8.4 Teks use case di margin kiri

Kolom x = 30 sampai 400, Arial/Helvetica 11 px, rata kiri. "Alur utama" dan "Alur alternatif" dicetak tebal.

| Teks (tulis persis) | Sejajar dengan pesan |
|---|---|
| **Alur utama** | di atas teks nomor 1 |
| 1. Kaprodi membuka Form Aktivasi Kurikulum, memilih kurikulum, lalu menekan Aktifkan. | 1 |
| 2. Sistem memastikan kurikulum belum aktif. | 2 |
| 3. Sistem menandai kurikulum aktif dan mencatat tanggal aktifnya, lalu menyimpannya. | 3–4 |
| 4. Sistem menampilkan Daftar Kurikulum beserta konfirmasi. | 5–6 |
| **Alur alternatif** | di atas teks A1 |
| A1. Penyimpanan gagal (langkah 3): form ditampilkan ulang dengan pesan galat. | 7 |
| A2. Kurikulum sudah aktif (langkah 2): form ditampilkan ulang dengan pesan galat. | 8 |

### 8.5 Pesan (urut dari atas ke bawah)

| # | Dari | Ke | Jenis | Label (tulis persis) | y |
|---|---|---|---|---|---|
| 1 | Kaprodi | Form Aktivasi Kurikulum | sinkron | 1. pilih kurikulum; tekan Aktifkan | 200 |
| 2 | Form Aktivasi Kurikulum | Curriculum | sinkron | 2. cek_belum_aktif() | 270 |
| — | Curriculum | Form Aktivasi Kurikulum | return | belum aktif: ya/tidak | 310 |
| 3 | Form Aktivasi Kurikulum | Curriculum | sinkron | 3. aktifkan() | 395 |
| 4 | Form Aktivasi Kurikulum | Curriculum | sinkron | 4. simpan() | 460 |
| — | Curriculum | Form Aktivasi Kurikulum | return | tersimpan: ya/tidak | 500 |
| 5 | Form Aktivasi Kurikulum | Daftar Kurikulum | sinkron | 5. tampilkan(kurikulum) | 580 |
| 6 | Daftar Kurikulum | Kaprodi | sinkron | 6. tampilkan konfirmasi | 635 |
| 7 | Form Aktivasi Kurikulum | Kaprodi | sinkron | 7. tampilkan ulang form ↵ dengan pesan galat | 715 |
| 8 | Form Aktivasi Kurikulum | Kaprodi | sinkron | 8. tampilkan ulang form ↵ dengan pesan galat | 820 |

Pesan 5 dan 6 melintasi lifeline lain di antaranya; itu benar, jangan dibelokkan.

### 8.6 Fragmen (dua `alt`, satu di dalam yang lain)

**`alt` luar**
- Bingkai y ≈ 345 sampai y ≈ 855, x ≈ 440 sampai x ≈ 1280.
- Bagian atas (pesan 3 sampai 7), syarat: `[belum aktif]`
- Garis pemisah putus-putus di y ≈ 775.
- Bagian bawah (pesan 8), syarat: `[sudah aktif]`

**`alt` dalam**, di dalam bagian atas `alt` luar
- Bingkai y ≈ 530 sampai y ≈ 745, x ≈ 460 sampai x ≈ 1260.
- Bagian atas (pesan 5–6), syarat: `[tersimpan]`
- Garis pemisah putus-putus di y ≈ 670.
- Bagian bawah (pesan 7), syarat: `[gagal simpan]`

### 8.7 Catatan (1)

Di kanan lifeline Curriculum, sekitar x 990–1170, y 360–430. Hubungkan dengan garis putus-putus tipis ke ujung pesan 3. Isinya (tulis persis):

> Status menjadi aktif; tanggal aktif dicatat.

### 8.8 Larangan

1. **Tepat 4 lifeline.** Jangan menambah lifeline "Admin", "DomainForm", "Controller", "Sistem", "Database", "Program", "Cpl", atau "Course".
2. **Jangan menulis keterangan teknologi di bawah nama lifeline.**
3. **Jangan menulis "Approved", "Active", "ubah status", atau "status = aktif".** Pakai `aktifkan()`.
4. **Jangan memakai nama method Django** seperti `get()`, `save()`, atau `save_model()`.
5. **Jangan menambah `validasi_isian()` atau `«create»`.**
6. **Kaprodi hanya bertukar pesan dengan boundary**, yaitu pesan 1, 6, 7, dan 8.
7. **Jangan menambah aturan** seperti "kurikulum harus punya CPL", "hanya satu kurikulum aktif", atau "kurikulum lama dinonaktifkan".
8. **Jangan mengarang kalimat pesan galat.** Pakai "tampilkan ulang form dengan pesan galat".
9. **Jangan menambah return message selain dua yang ada di bagian 8.5.**
10. **Jangan memberi warna** dan jangan memberi judul besar di kanvas.

### 8.9 Cek sebelum menyerahkan

- [ ] 4 lifeline: 1 aktor, 2 boundary, 1 entity, urutan kiri ke kanan sesuai 8.3.
- [ ] 8 pesan bernomor 1–8 dan 2 return message tanpa nomor, urut dari atas ke bawah.
- [ ] Tidak ada pesan ke diri sendiri dan tidak ada `«create»`.
- [ ] Dua fragmen `alt`, yang dalam berada di bagian atas yang luar.
- [ ] Satu catatan, terhubung ke pesan 3.
- [ ] Teks use case di margin kiri, sejajar dengan pesannya.
- [ ] Tidak ada nama kelas atau method Django di gambar.
- [ ] PNG terbaca jelas saat diperbesar 100%.

### 8.10 Referensi (PlantUML)

```plantuml
@startuml 04-sequence-UC01-aktivasi
' Sequence diagram -- ICONIX langkah 3
' Use case: UC-01 Kelola kurikulum, langkah 3 Aktifkan kurikulum (K-01)
' Rancangan untuk obeliks-v2, mengikuti MASTER-CONTEXT-SEQUENCE v2
skinparam shadowing false
skinparam monochrome true
hide footbox

actor "Kaprodi" as KP
boundary "Form Aktivasi\nKurikulum" as F
entity "Curriculum" as C
boundary "Daftar Kurikulum" as D

note left of KP
  **Alur utama**
  1. Kaprodi membuka Form Aktivasi Kurikulum,
  memilih kurikulum, lalu menekan Aktifkan.
end note
KP -> F : 1. pilih kurikulum; tekan Aktifkan

note left of KP
  2. Sistem memastikan kurikulum belum aktif.
end note
F -> C : 2. cek_belum_aktif()
C --> F : belum aktif: ya/tidak

alt belum aktif
  note left of KP
    3. Sistem menandai kurikulum aktif dan
    mencatat tanggal aktifnya, lalu
    menyimpannya.
  end note
  F -> C : 3. aktifkan()
  note right of C
    Status menjadi aktif;
    tanggal aktif dicatat.
  end note
  F -> C : 4. simpan()
  C --> F : tersimpan: ya/tidak
  alt tersimpan
    note left of KP
      4. Sistem menampilkan Daftar Kurikulum
      beserta konfirmasi.
    end note
    F -> D : 5. tampilkan(kurikulum)
    D -> KP : 6. tampilkan konfirmasi
  else gagal simpan
    note left of KP
      **Alur alternatif**
      A1. Penyimpanan gagal (langkah 3): form
      ditampilkan ulang dengan pesan galat.
    end note
    F -> KP : 7. tampilkan ulang form\ndengan pesan galat
  end
else sudah aktif
  note left of KP
    A2. Kurikulum sudah aktif (langkah 2):
    form ditampilkan ulang dengan pesan galat.
  end note
  F -> KP : 8. tampilkan ulang form\ndengan pesan galat
end
@enduml
```

---

## Bagian 9 — Hasil quality gate

| Butir | Hasil | Catatan |
|---|---|---|
| A. Kebenaran sumber | lolos dengan catatan | Langkah 3 UC-01 tertulis di spesifikasi; perlu dipastikan juga ada di K-01 analisis kebutuhan |
| B. Kebenaran objek | lolos | 4 lifeline; tanpa control class |
| C. Kebenaran operasi | lolos | Kedua control robustness terealisasi; semua operasi ditandai sebagai rancangan |
| D. Kebenaran alur | lolos | Aktivasi hanya setelah status dipastikan belum aktif; pesan berhasil hanya setelah tersimpan |
| E. Kebenaran UML | lolos | Arah panah, return, dan fragmen bersarang benar |
| F. Konsistensi lintas diagram | lolos | Sesuai robustness tambahan K-01; pola sama dengan langkah 2 UC-04 |
| G. Dasar domain | lolos dengan catatan | Tanggal aktif hanya bersumber [I]; S-05 dan S-UC01-d tidak digambar sebagai rancangan |

**Vonis: PASS WITH DOCUMENTED ASSUMPTIONS**

Asumsi yang harus dikonfirmasi: K-01 memuat aktivasi, tanggal aktif dicatat sistem, dan pertanyaan terbuka di bagian 7 butir 8.
