# Draf UC-14 — Sahkan kurikulum

**Status: draf, perlu disetujui pengguna.** Setelah disetujui, salin bagian "Teks use case" ke `02-spesifikasi-use-case.md`.

Dasar: SRS 5.1 langkah 7 ("kurikulum disahkan dan ditautkan ke angkatan") dan SRS 13 butir 1 ("Kaprodi menyetujui struktur Kurikulum → CPL → MK"). Persetujuan bobot dan aktivasi kurikulum dijadikan satu tombol. Lihat `rencana-kaprodi-hemat.md`.

---

## 1. Teks use case

**UC-14 — Sahkan kurikulum**

**Aktor:** Kaprodi
**Tujuan:** Menjadikan kerangka kurikulum hasil impor sebagai kurikulum resmi: bobot sah dipakai menghitung, kurikulum aktif, dan angkatan penggunanya ditautkan.

**Prakondisi:** Kerangka kurikulum sudah diimpor (UC-13) dan masih belum aktif. GPM sudah memeriksa kecukupan mata kuliah pengukur tiap CPL.

**Alur utama**
1. Kaprodi memilih kurikulum yang belum aktif pada Daftar Kurikulum, lalu membuka Form Pengesahan Kurikulum.
2. Sistem menampilkan ringkasan kerangka: jumlah mata kuliah, CPL, dan bobot usulan, serta cakupan tiap CPL.
3. Kaprodi mengisi tahun angkatan yang memakai kurikulum ini, lalu menekan Sahkan.
4. Sistem memeriksa bahwa kurikulum masih belum aktif, setiap CPL punya paling sedikit satu mata kuliah pengukur, dan angkatan itu belum memakai kurikulum lain.
5. Sistem menyetujui seluruh bobot usulan, mengaktifkan kurikulum, dan menautkan angkatan sekaligus, beserta penyetuju dan waktunya.
6. Sistem menampilkan Daftar Kurikulum beserta konfirmasi.

**Alur alternatif**
- A1. Kurikulum sudah aktif (langkah 4): form ditampilkan ulang dengan pesan galat.
- A2. Masih ada CPL tanpa mata kuliah pengukur (langkah 4): form ditampilkan ulang dengan pesan galat beserta daftar CPL itu. Kaprodi memperbaikinya lewat UC-13 (unggah ulang).
- A3. Angkatan sudah memakai kurikulum lain (langkah 4): form ditampilkan ulang dengan pesan galat.
- A4. Penyimpanan gagal (langkah 5): tidak ada perubahan yang tersimpan sebagian; form ditampilkan ulang dengan pesan galat.

**Pascakondisi:** Kurikulum aktif dan tidak dapat diubah lagi. Bobotnya sah dipakai menghitung dan menjadi rujukan pemetaan CPMK oleh Dosen Pengampu. Angkatan penggunanya tercatat.

**Aturan**

| Aturan | Diperiksa | Sumber | Status |
|---|---|---|---|
| R-03 Kurikulum aktif tidak diubah; perubahan lewat versi baru | langkah 4 | [B] [I] | pasti |
| R-14 Hanya bobot yang disetujui yang dipakai menghitung | langkah 5 | [B] [I] | pasti |
| R-15 Bobot yang sudah disetujui tidak diubah | langkah 5 | [I] | perlu konfirmasi |
| Persetujuan seluruh bobot dan aktivasi kurikulum terjadi sekaligus | langkah 5 | [B] SRS 5.1 langkah 7, SRS 13 butir 1 | usulan |
| Setiap CPL punya paling sedikit satu mata kuliah pengukur | langkah 4 | [B] SRS 5.1 langkah 6, asumsi A-02 | perlu konfirmasi |
| Satu angkatan mengikuti satu versi kurikulum | langkah 4 | [B] SRS 4.1, [I] | pasti |
| Penyetuju dan waktu pengesahan dicatat | langkah 5 | menutup S-02 dan S-07 | pasti |

**Di luar lingkup UC-14:** membatalkan pengesahan, dan menyetujui sebagian bobot saja.

---

## 2. Keterlacakan

| Dari | Ke |
|---|---|
| K-01 (aktivasi), K-05 (persetujuan) | UC-14 |
| SRS 5.1 langkah 7, SRS 13 butir 1 | langkah 3–5 |
| Activity v2 A10–A13 | langkah 3–5 (A10 dan A12 menjadi satu tombol) |
| UC-01 langkah 3, UC-04 langkah 4 | digantikan UC-14 |

**Rancangan yang dipakai ulang:**
- `brief-sequence-UC01-aktivasi/`: `cek_belum_aktif()` dan `aktifkan()` pada Curriculum.
- `brief-sequence-UC04/` langkah 2: `cek_belum_disetujui()` dan `setujui(penyetuju)` pada CourseCplMap.

**Tambahan:** entity Cohort (angkatan) untuk penautan, dan pemeriksaan "setiap CPL punya mata kuliah pengukur".

**Implementasi:** belum ada di `obe-django`. Model `Curriculum` sudah punya `status` dan `approved_at`, dan `Cohort` sudah menunjuk ke `Curriculum`.
