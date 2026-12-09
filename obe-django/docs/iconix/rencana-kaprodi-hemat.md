# Rencana hemat aktor Kaprodi — seluruh SRS tercakup

**Status: usulan, 26 November 2026.** Tujuannya mencakup semua tuntutan SRS untuk Kaprodi dengan dokumen dan kode sesedikit mungkin.

Prinsip:
- Analisis tetap mencakup semua aksi. Activity v2 tidak diubah.
- Satu use case untuk satu pekerjaan Kaprodi, bukan satu use case per entity.
- Yang dibangun hanya yang belum ada dan tidak bisa diganti impor.

---

## 1. Cakupan SRS untuk Kaprodi

| SRS | Tuntutan | Strategi | Use case |
|---|---|---|---|
| 3, 5.1 langkah 1 | Membuat versi kurikulum | IMPOR | UC-13 |
| 5.1 langkah 2–3 | Profil lulusan dan hubungannya dengan CPL | IMPOR | UC-13 |
| 3, 4.2 | CPL (kode dan pernyataan) | IMPOR | UC-13 |
| 4.1, 5.1 langkah 4 | Mata kuliah, SKS, semester | IMPOR | UC-13 |
| 3, 5.1 langkah 5 | Peta mata kuliah–CPL, bobot, alasan | IMPOR | UC-13 |
| 5.1 langkah 6 | GPM memeriksa kecukupan pengukuran | tampil di pratinjau dan diperiksa saat pengesahan | UC-13, UC-14 |
| 3, 5.1 langkah 7, 13 butir 1 | Kurikulum disahkan dan ditautkan ke angkatan | TOMBOL | UC-14 |
| 3, 6.7 | Target capaian: ambang dan target | FORM kecil | UC-12 |
| 5.6 langkah 1–2, 8.1–8.3 | Membaca capaian, CPL di bawah target, menelusuri asal nilai | ADA | UC-10 |
| 8.4 | Laporan evaluasi | ADA sebagian (ekspor CSV, daftar CQI); laporan khusus TUNDA | — |
| 3, 4.1 | Kelas, penugasan dosen, peserta, periode | LUAR: tugas Admin Akademik; pada jalur cepat sudah dibuat importer workbook | — |
| 4.1 | Program studi | LUAR: data awal | — |
| 14 butir 1, 2, 7 | Keputusan ambang, target, dan bobot | LUAR: diputuskan dalam rapat; hasilnya diisi lewat UC-12 dan UC-13 | — |

Celah kecil yang ditunda: dashboard belum punya "daftar CPL yang perlu perhatian" (SRS 8.1). Penelusuran sudah bisa dibuka dari detail kelas, dan CQI dari menu.

---

## 2. Use case Kaprodi setelah dihemat

| UC | Nama | Strategi | Menggantikan | Teks | Robustness | Sequence | Kode |
|---|---|---|---|---|---|---|---|
| UC-13 | Impor kerangka kurikulum | IMPOR | UC-01 (tambah), UC-02, UC-03, UC-04 langkah 1–3 | draf ✔ | belum | belum | baru, sedang |
| UC-14 | Sahkan kurikulum | TOMBOL | UC-01 langkah 3, UC-04 langkah 4 | draf ✔ | belum | belum (pakai ulang) | baru, kecil |
| UC-12 | Tetapkan ambang dan target CPL | FORM | — | draf ✔ | ✔ | ✔ | baru, kecil |
| UC-10 | Lihat dan telusuri capaian CPL | ADA | menyerap UC-11 | ✔ (perlu digabung) | belum | belum | ADA |

- Nomor yang dipensiunkan: UC-01, UC-02, UC-03, UC-04, UC-11. Nomor ini tidak dipakai ulang.
- Brief form K-01..K-05 tidak dihapus. Masing-masing disimpan sebagai `README-v2-form.md` ketika brief penggantinya selesai.

**Penghematan:**

| | Rancangan form | Rencana ini |
|---|---|---|
| Use case Kaprodi | 7 | 4 |
| Robustness yang masih harus dibuat | 2 (UC-10, UC-11) | 3 (UC-13, UC-14, UC-10) |
| Sequence yang masih harus dibuat | 2 (UC-10, UC-11) | 3 (UC-13, UC-14, UC-10) |
| Halaman tulis baru di kode | 8 (form tiap entity, persetujuan, aktivasi, target) | 3 (unggah impor, tombol sahkan, form target) |

Jumlah dokumennya hampir sama. Yang hemat adalah kodenya: dari 8 halaman tulis menjadi 3, dan semua dokumen cocok dengan yang dibangun.

---

## 3. Urutan kerja (satu per satu)

Dokumen:
1. Setujui teks UC-13 (`draf-UC13-impor-kerangka-kurikulum.md`) dan UC-14 (`draf-UC14-sahkan-kurikulum.md`).
2. Brief robustness UC-13, lalu sequence UC-13.
3. Brief robustness dan sequence UC-14, dengan memakai ulang sequence aktivasi dan langkah 2 sequence K-05.
4. Gabungkan teks UC-10 dan UC-11, lalu buat robustness dan sequence-nya mengikuti halaman yang sudah ada.
5. Perbarui class diagram Kaprodi sekali di akhir, lalu diagram use case dan `02-spesifikasi-use-case.md`.

Kode (setelah sesi alur Dosen selesai, supaya tidak bentrok):

6. Halaman unggah, pratinjau, dan terapkan (UC-13).
7. Tombol Sahkan (UC-14).
8. Form ambang dan target (UC-12).
9. Template Excel contoh berisi data dummy, bukan data nyata.

---

## 4. Keputusan dalam rencana ini (bisa ditolak)

| No | Keputusan | Dasar | Menjawab |
|---|---|---|---|
| 1 | Kelas, penugasan dosen, dan peserta bukan tugas Kaprodi | SRS 3: Admin Akademik. Asumsi A-01 dibalik | pertanyaan terbuka 3 |
| 2 | Persetujuan bobot dan aktivasi kurikulum menjadi satu tombol "Sahkan" | SRS 5.1 langkah 7, SRS 13 butir 1 | pertanyaan terbuka 1: aktivasi termasuk |
| 3 | UC-11 digabung ke UC-10 | Activity A48–A50 adalah satu alur dengan keputusan "perlu menelusuri?" | — |
| 4 | Profil lulusan masuk template | SRS 5.1 langkah 2–3; biayanya dua sheet | — |
| 5 | Ambang dan target tetap form (UC-12) | Dokumennya sudah jadi, dan ditetapkan setiap periode | — |
| 6 | Unggah ulang boleh selama belum disahkan; mata kuliah lama dipakai ulang | Keputusan pengguna 26 November 2026 | — |
