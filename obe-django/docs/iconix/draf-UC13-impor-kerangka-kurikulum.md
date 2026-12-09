# Draf UC-13 — Impor kerangka kurikulum

**Status: draf, perlu disetujui pengguna.** Setelah disetujui, salin bagian "Teks use case" ke `02-spesifikasi-use-case.md`.

Dasar: masukan dosen 26 November 2026. Kaprodi mengisi data lewat impor Excel, bukan form per entity. Lihat `HANDOFF-KAPRODI-2026-11-26.md` bagian 10 dan `rencana-kaprodi-hemat.md`.

---

## 1. Teks use case

**UC-13 — Impor kerangka kurikulum**

**Aktor:** Kaprodi
**Tujuan:** Menyiapkan satu versi kerangka kurikulum sekaligus dari satu berkas Excel: kurikulum, profil lulusan, CPL, mata kuliah beserta SKS dan semesternya, dan usulan bobot kontribusi.

**Prakondisi:** Program studi sudah terdaftar. Kaprodi sudah mengisi template "Kerangka Kurikulum".

**Alur utama**
1. Kaprodi memilih berkas pada Form Unggah Kerangka Kurikulum, lalu menekan Unggah.
2. Sistem memastikan berkas memuat keenam sheet beserta kolomnya, dan berkas yang sama belum pernah diterapkan.
3. Sistem memeriksa setiap baris terhadap aturan kurikulum (lihat tabel Aturan).
4. Sistem menampilkan Pratinjau Impor: jumlah baris per sheet, galat per baris, dan CPL yang belum punya mata kuliah pengukur.
5. Kaprodi memeriksa pratinjau, lalu menekan Terapkan.
6. Sistem menyimpan seluruh isi berkas sekaligus: kurikulum berstatus belum aktif, profil lulusan, CPL, mata kuliah, penempatannya, dan bobot berstatus usulan, beserta pengunggah, waktu unggah, dan sidik berkas.
7. Sistem menampilkan Daftar Kurikulum beserta konfirmasi.

**Alur alternatif**
- A1. Sheet atau kolom tidak lengkap (langkah 2): form ditampilkan ulang dengan pesan galat.
- A2. Berkas yang sama sudah pernah diterapkan (langkah 2): form ditampilkan ulang dengan pesan galat. Tidak ada data yang digandakan.
- A3. Ada baris yang melanggar aturan, termasuk kurikulum dengan kode dan versi itu sudah disahkan (langkah 3): pratinjau menampilkan sheet, nomor baris, dan alasannya, dan tombol Terapkan tidak tersedia. Kaprodi memperbaiki berkas, lalu kembali ke langkah 1.
- A4. Ada CPL yang belum punya mata kuliah pengukur (langkah 4): pratinjau menampilkannya sebagai peringatan, bukan galat. Terapkan tetap bisa, karena kecukupan pengukuran diperiksa GPM sebelum kurikulum disahkan.
- A5. Kaprodi menekan Batal di pratinjau (langkah 5): tidak ada data yang disimpan.
- A6. Penyimpanan gagal (langkah 6): tidak ada data yang tersimpan sebagian; form ditampilkan ulang dengan pesan galat.
- A7. Kurikulum dengan kode dan versi itu sudah ada tetapi belum disahkan (langkah 3): pratinjau menandai berkas sebagai pengganti. Saat Terapkan, isi kurikulum itu (profil lulusan, CPL, penempatan, dan bobot usulan) diganti isi berkas baru. Alur ini dipakai untuk revisi setelah catatan GPM.

**Pascakondisi:** Satu versi kurikulum berstatus belum aktif tersedia beserta profil lulusan, CPL, mata kuliah, dan bobot berstatus usulan. GPM dapat memeriksa kecukupan pengukuran tiap CPL. Bobot baru sah dipakai setelah kurikulum disahkan (UC-14).

**Aturan**

| Aturan | Diperiksa | Sumber | Status |
|---|---|---|---|
| R-01 Kurikulum dimiliki satu program studi | langkah 6 | [B] [I] | pasti |
| R-02 Kode dan versi kurikulum belum dipakai di program studi, kecuali kurikulum itu belum disahkan (A7) | langkah 3 | [I], keputusan pengguna | perlu konfirmasi |
| R-03 Kurikulum yang sudah disahkan tidak diubah lewat impor | langkah 3 | [B] [I] | pasti |
| R-04 Anggaran poin baku 144 bila dikosongkan | langkah 3 | [P] [I] | pasti |
| R-06 Kode mata kuliah unik dalam program studi. Mata kuliah yang kodenya sudah terdaftar dipakai ulang bila nama dan SKS-nya sama; bila berbeda, galat | langkah 3 | [I], keputusan pengguna | disetujui pengguna |
| R-07 SKS diisi sendiri dan lebih dari 0; tidak ditebak dari bobot | langkah 3 | [P] [B] | SKS > 0 perlu konfirmasi |
| R-08 Mata kuliah ditempatkan sekali per kurikulum, pada semester tertentu | langkah 3 | [B] [I] | sebagian perlu konfirmasi |
| R-10 Kode CPL unik dalam kurikulum; pernyataan CPL wajib diisi | langkah 3 | [I], [B] SRS 4.2 | perlu konfirmasi |
| Kode profil lulusan unik dalam kurikulum; pernyataan wajib diisi | langkah 3 | [B] SRS 5.1, [I] | perlu konfirmasi |
| Kode CPL dan kode profil di sheet PetaProfil ada di berkas; pasangannya unik; alasan wajib diisi | langkah 3 | [B] SRS 4.2, [I] | perlu konfirmasi |
| R-11 Kode mata kuliah dan kode CPL di sheet Bobot ada di berkas | langkah 3 | [B] [I] | pasti |
| R-12 Bobot lebih dari 0 | langkah 3 | [I] | perlu konfirmasi |
| R-13 Satu pasangan mata kuliah–CPL hanya sekali | langkah 3 | [I] | perlu konfirmasi |
| R-14 Bobot disimpan sebagai usulan dan belum dipakai menghitung | langkah 6 | [B] [I] | pasti |
| Semua isi berkas tersimpan, atau tidak sama sekali | langkah 6 | [I] pola importer lama | usulan |
| Asal data dicatat: pengunggah, waktu, nama berkas, sidik berkas | langkah 6 | [B] PB-03, SRS 11 | pasti |

**Di luar lingkup UC-13**
- Mengesahkan kurikulum (bobot menjadi sah, kurikulum aktif, angkatan ditautkan). Ini UC-14, supaya penyetuju dan waktunya tercatat.
- Ambang dan target CPL. Tetap UC-12, karena ditetapkan setiap periode, sedangkan kerangka kurikulum sekali per versi.
- Kelas, penugasan dosen, dan peserta kelas. Ini tugas Admin Akademik (SRS 3).

---

## 2. Template "Kerangka Kurikulum"

| Sheet | Kolom | Menjadi entity |
|---|---|---|
| Kurikulum | kode, versi, anggaran_poin | `Curriculum` (satu baris) |
| ProfilLulusan | kode, pernyataan | `GraduateProfile` |
| CPL | kode, pernyataan | `Cpl` |
| PetaProfil | kode_cpl, kode_profil, alasan | `CplProfileMap` |
| MataKuliah | kode, nama, sks, semester | `Course` dan `CurriculumCourse` |
| Bobot | kode_mk, kode_cpl, bobot, alasan | `CourseCplMap` |

- Penempatan digabung ke sheet MataKuliah. Setiap mata kuliah di berkas ini pasti ditempatkan di kurikulum yang sedang diimpor, jadi Kaprodi cukup mengisi satu sheet. Di sistem tetap dua entity.
- Profil lulusan bukan prasyarat angka CPL, jadi kecukupannya tidak diperiksa. Ia ikut di template karena SRS 5.1 langkah 2–3 memintanya, dan biayanya hanya dua sheet.

---

## 3. Keterlacakan

| Dari | Ke |
|---|---|
| K-01 (tambah), K-02, K-03, K-04, K-05 (usulan) | UC-13 |
| SRS 5.1 langkah 1–5 | langkah 1–6 |
| Activity v2 A01–A07 | langkah 1–6 |
| Activity v2 A08 (GPM memeriksa kecukupan) | langkah 4 dan alternatif A4 |
| Activity v2 A09 → A06 (revisi setelah catatan GPM) | alternatif A7 |
| UC-01 bagian tambah, UC-02, UC-03, UC-04 langkah 1–3 | digantikan UC-13; nomor lama dipensiunkan, tidak dipakai ulang |
| UC-01 langkah 3 (aktivasi), UC-04 langkah 4 (persetujuan) | pindah ke UC-14 |

**Implementasi:** belum ada di `obe-django`. Polanya mengikuti `obe/importers.py` (dry-run, sidik berkas, satu transaksi, asal data). Importer lama tidak bisa dipakai ulang begitu saja: bobotnya masuk `ImportedCourseCplMap`, bukan `CourseCplMap`; SKS ditebak dari bobot; dan pernyataan CPL diisi teks pengganti.

---

## 4. Keputusan pengguna (26 November 2026)

1. Revisi setelah catatan GPM dilakukan dengan mengunggah ulang selama kurikulum belum disahkan (alternatif A7).
2. Mata kuliah lama dipakai ulang bila kode, nama, dan SKS-nya sama (R-06).
