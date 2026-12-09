# Spesifikasi Use Case — Lingkup Inti

Dokumen ini adalah langkah pertama ICONIX untuk Sistem Pengukuran CPL.

**Lingkup.** Hanya rantai minimum yang membuat CPL dapat diukur: Kaprodi menyiapkan
kerangka kurikulum, Dosen Pengampu melaksanakan penilaian, sistem menghitung, lalu
hasilnya dibaca. Peran lain (GPM, Dosen Wali, Mahasiswa) dan modul lain (CQI, impor
workbook historis, rekomendasi AI, ekspor) berada di luar lingkup ini dan dibahas
sebagai perluasan setelah rantai inti terbukti tidak berlubang.

**Cara membaca kolom Keterlacakan.** Setiap use case menunjuk berkas dan baris pada
kode yang berjalan, sehingga klaim di dokumen ini dapat diperiksa ulang, bukan
dipercaya begitu saja.

**Catatan keadaan sekarang.** Aplikasi `obe` belum memiliki satu pun formulir tulis;
seluruh use case bertanda (A) dijalankan melalui Django Admin yang dibatasi
superuser. Batasan ini dicatat apa adanya, bukan disamarkan.

---

## Ringkasan

| ID | Use case | Aktor | Keterlacakan |
|---|---|---|---|
| UC-01 | Kelola kurikulum | Kaprodi (A) | `obe/models.py:84` |
| UC-02 | Kelola mata kuliah kurikulum | Kaprodi (A) | `obe/models.py:166,179` |
| UC-03 | Kelola CPL | Kaprodi (A) | `obe/models.py:127` |
| UC-04 | Petakan CPL–mata kuliah beserta bobot | Kaprodi (A) | `obe/models.py:202` |
| UC-05 | Susun CPMK dan petakan ke CPL | Dosen Pengampu (A) | `obe/models.py:305,332` |
| UC-06 | Kelola asesmen dan petakan ke CPMK | Dosen Pengampu (A) | `obe/models.py:402,423` |
| UC-07 | Input nilai (Draft) | Dosen Pengampu (A) | `obe/models.py:490` |
| UC-08 | Rilis nilai | Dosen Pengampu (A) | `obe/services.py:56` |
| UC-09 | Hitung capaian dan simpan snapshot | Sistem | `obe/services.py:98` |
| UC-10 | Lihat capaian CPL | Kaprodi | `obe/views.py:821` |
| UC-11 | Telusuri asal nilai CPL | Kaprodi | `obe/views.py:1019` |

---

## UC-01 — Kelola kurikulum

**Aktor:** Kaprodi
**Tujuan:** Menyediakan wadah kurikulum tempat CPL dan mata kuliah bernaung.

**Prakondisi:** Program studi sudah terdaftar.

**Alur utama**
1. Kaprodi membuat kurikulum dengan kode, versi, dan masa berlaku.
2. Sistem menyimpan kurikulum berstatus belum aktif.
3. Kaprodi mengaktifkan kurikulum.

**Pascakondisi:** Kurikulum dapat menampung CPL dan mata kuliah.

**Aturan**
- Kurikulum berstatus aktif tidak dapat diubah lagi; perubahan menuntut versi baru
  (`obe/admin.py`, himpunan `VERSIONED`).
- Kurikulum menyimpan anggaran poin `total_points` yang dipakai model N-point
  (`obe/models.py:84`, lihat UC-09).

**Keterlacakan:** `Curriculum` — `obe/models.py:84`

---

## UC-02 — Kelola mata kuliah kurikulum

**Aktor:** Kaprodi
**Tujuan:** Mendaftarkan mata kuliah beserta SKS dan semester penempatannya.

**Prakondisi:** UC-01 selesai.

**Alur utama**
1. Kaprodi mendaftarkan mata kuliah (kode, nama, SKS).
2. Kaprodi menempatkan mata kuliah itu pada kurikulum dan semester tertentu.

**Pascakondisi:** Mata kuliah siap dipetakan ke CPL.

**Aturan**
- SKS dipakai membagi anggaran poin kurikulum pada UC-09, jadi nilainya bukan sekadar
  keterangan.

**Keterlacakan:** `Course` — `obe/models.py:166`; `CurriculumCourse` — `obe/models.py:179`

---

## UC-03 — Kelola CPL

**Aktor:** Kaprodi
**Tujuan:** Menetapkan capaian pembelajaran lulusan yang berlaku pada kurikulum.

**Prakondisi:** UC-01 selesai.

**Alur utama**
1. Kaprodi menuliskan kode dan pernyataan CPL.
2. Sistem mengikat CPL pada kurikulum yang dipilih.

**Pascakondisi:** CPL tersedia sebagai sasaran pemetaan.

**Keterlacakan:** `Cpl` — `obe/models.py:127`

---

## UC-04 — Petakan CPL–mata kuliah beserta bobot

**Aktor:** Kaprodi
**Tujuan:** Menetapkan mata kuliah mana yang berkontribusi pada tiap CPL dan sebesar apa.

**Prakondisi:** UC-02 dan UC-03 selesai.

**Alur utama**
1. Kaprodi memilih pasangan CPL dan mata kuliah.
2. Kaprodi mengisi bobot kontribusi dan alasannya.
3. Sistem menyimpan pemetaan berstatus usulan.
4. Kaprodi menyetujui pemetaan sehingga berstatus `Approved`.

**Pascakondisi:** Pemetaan berstatus `Approved` menjadi satu-satunya dasar sah bagi
UC-05 dan UC-09.

**Aturan**
- Bobot **bukan use case terpisah**: ia kolom `contribution` pada baris pemetaan yang
  sama. Memisahkannya menjadi dua kebutuhan hanya menggandakan jumlah tanpa menambah
  makna.
- Bobot wajib lebih besar dari nol (`CheckConstraint course_cpl_map_check_0`).
- Pemetaan berversi; satu pasangan CPL–mata kuliah hanya boleh sekali per versi.

**Keterlacakan:** `CourseCplMap` — `obe/models.py:202`

---

## UC-05 — Susun CPMK dan petakan ke CPL

**Aktor:** Dosen Pengampu
**Tujuan:** Menurunkan CPL menjadi capaian pada tingkat mata kuliah.

**Prakondisi:** UC-04 selesai dan pemetaan berstatus `Approved`.

**Alur utama**
1. Dosen Pengampu menyusun RPS untuk mata kuliah yang diampu.
2. Dosen Pengampu mendefinisikan CPMK di dalam RPS tersebut.
3. Dosen Pengampu menghubungkan CPMK ke baris pemetaan CPL–mata kuliah milik Kaprodi,
   lalu mengisi bobot kontribusinya.

**Pascakondisi:** Jalur CPMK → CPL terbentuk dan siap menerima asesmen.

**Aturan**
- **Batas kewenangan dipaksakan oleh skema.** `CpmkCplMap.course_cpl_map` menunjuk ke
  baris `CourseCplMap`, bukan langsung ke `Cpl`. Dosen Pengampu karena itu tidak dapat
  menciptakan kombinasi CPL–mata kuliah baru; ia hanya mengisi kombinasi yang sudah
  disetujui Kaprodi.
- Satu CPMK boleh mengisi lebih dari satu CPL.

**Keterlacakan:** `Cpmk` — `obe/models.py:305`; `CpmkCplMap` — `obe/models.py:332`

---

## UC-06 — Kelola asesmen dan petakan ke CPMK

**Aktor:** Dosen Pengampu
**Tujuan:** Menyiapkan alat ukur dan menyatakan CPMK mana yang diukurnya.

**Prakondisi:** UC-05 selesai.

**Alur utama**
1. Dosen Pengampu membuat asesmen (tugas, kuis, UTS, UAS, proyek) beserta skor maksimum.
2. Dosen Pengampu menghubungkan asesmen ke satu atau lebih CPMK beserta bobotnya.
3. Bila asesmen memerlukan rubrik, Dosen Pengampu menyusun kriteria dan tingkatannya.

**Pascakondisi:** Asesmen siap menerima nilai.

**Aturan**
- Bila rubrik dipakai, jumlah skor maksimum seluruh kriteria wajib sama dengan skor
  maksimum asesmen (`obe/services.py:47`).

**Keterlacakan:** `Assessment` — `obe/models.py:402`; `AssessmentCpmkMap` — `obe/models.py:423`;
`Rubric` — `obe/models.py:449`

---

## UC-07 — Input nilai (Draft)

**Aktor:** Dosen Pengampu
**Tujuan:** Memasukkan perolehan mahasiswa tanpa langsung mengikatnya pada perhitungan resmi.

**Prakondisi:** UC-06 selesai dan mahasiswa terdaftar pada kelas.

**Alur utama**
1. Dosen Pengampu memasukkan skor mentah mahasiswa pada sebuah asesmen.
2. Sistem menyimpan nilai berstatus `Draft`.

**Alur alternatif**
- Skor di luar rentang 0 sampai skor maksimum: sistem menolak (`obe/services.py:62`).

**Pascakondisi:** Nilai tersimpan namun belum memengaruhi perhitungan apa pun.

**Aturan**
- Nilai yang masih `Draft` tidak pernah masuk perhitungan (lihat UC-09).
- Satu mahasiswa dapat memiliki beberapa percobaan pada asesmen yang sama
  (`unique_together` mencakup `attempt`).

**Keterlacakan:** `Score` — `obe/models.py:490`

---

## UC-08 — Rilis nilai

**Aktor:** Dosen Pengampu
**Tujuan:** Menyatakan nilai sudah final sehingga boleh dipakai perhitungan resmi.

**Prakondisi:** UC-07 selesai.

**Alur utama**
1. Dosen Pengampu memilih nilai berstatus `Draft`.
2. Sistem memeriksa rentang nilai dan, bila ada rubrik, kesesuaian total skor rubrik
   dengan skor mentah.
3. Sistem mengubah status menjadi `Released`, mencatat waktu rilis dan penilainya.
4. Sistem menulis jejak audit perubahan status.

**Alur alternatif**
- Total skor rubrik tidak sama dengan skor mentah: sistem menolak
  (`obe/services.py:70`).

**Pascakondisi:** Nilai terkunci dari penyuntingan dan sah dipakai UC-09.

**Aturan**
- Nilai `Released` tidak dapat diubah lagi (`DomainAdmin.frozen`, `obe/admin.py`).
- Batasan basis data mewajibkan waktu rilis terisi bila status `Released`
  (`score_check_1`).

**Keterlacakan:** `services.release_score()` — `obe/services.py:56`

---

## UC-09 — Hitung capaian dan simpan snapshot

**Aktor:** Sistem
**Tujuan:** Mengubah nilai asesmen menjadi capaian CPL dan mengawetkan hasilnya.

**Prakondisi:** Terdapat nilai berstatus `Released` pada kelas yang dihitung.

**Alur utama**
1. Sistem membuka satu proses perhitungan untuk sebuah kelas.
2. Untuk setiap mahasiswa dan setiap CPMK, sistem menormalkan nilai asesmen ke skala
   0–100, lalu menggabungkannya menurut bobot asesmen terhadap CPMK.
3. Sistem menggabungkan nilai CPMK menjadi nilai CPL mata kuliah menurut bobot
   CPMK terhadap CPL.
4. Sistem menyimpan hasil sebagai snapshot beserta seluruh sumber pembentuknya.
5. Sistem menutup proses perhitungan dengan status `Completed`.

**Alur alternatif**
- Percobaan terbaru sebuah asesmen masih `Draft`: pasangan mahasiswa–CPMK itu
  dikeluarkan dari perhitungan, bukan dianggap nol (`obe/services.py:133`).

**Pascakondisi:** Hasil tersimpan permanen dan tidak ikut berubah ketika pemetaan atau
kebijakan diperbarui kemudian.

**Aturan yang menentukan kebenaran angka**
- Hanya nilai `Released` yang dipakai.
- Mata kuliah yang tidak diambil mahasiswa tidak menaikkan pembagi, dan tidak
  diperlakukan sebagai nilai nol.
- Nilai nol yang sah tetap dihitung sebagai nol.
- Pada perhitungan kumulatif, mata kuliah yang diulang memakai penawaran terbaru.
- Pembulatan memakai `ROUND_HALF_UP` dua angka desimal.
- Anggaran poin kurikulum (`Curriculum.total_points`, baku 144) dibagi ke CPL menurut
  proporsi SKS mata kuliah yang memetakannya, lalu dibagi lagi ke mata kuliah, dan
  terakhir ke CPMK sebagai bilangan bulat
  (`services.cpl_point_budget()` — `obe/services.py:235`).

**Keterlacakan:** `services.calculate_class()` — `obe/services.py:98`;
`CalculationRun` — `obe/models.py:689`; `Achievement` — `obe/models.py:703`

---

## UC-10 — Lihat capaian CPL

**Aktor:** Kaprodi
**Tujuan:** Membaca capaian CPL program studi pada konteks akademik yang dipilih.

**Prakondisi:** UC-09 menghasilkan snapshot berstatus `Completed`.

**Alur utama**
1. Kaprodi memilih angkatan sebagai konteks wajib.
2. Kaprodi mempersempit konteks dengan kurikulum, periode atau semester, dan mata kuliah.
3. Sistem menampilkan nilai tiap CPL pada skala 0–100 beserta tingkat cakupannya.

**Alur alternatif**
- Angkatan belum dipilih: seluruh kendali lain terkunci dan halaman menahan diri
  menampilkan angka.
- Angkatan di luar cakupan sumber data terpilih: sistem menyebutkan cakupan sumber itu,
  bukan menampilkan halaman kosong tanpa keterangan.

**Pascakondisi:** Capaian terbaca beserta konteks yang membentuknya.

**Aturan**
- Nilai CPL dan cakupan ditampilkan terpisah, karena nilai tinggi dengan cakupan rendah
  bukan kabar baik.
- Cakupan data pengguna mengikuti perannya (`obe/permissions.py`).

**Keterlacakan:** `views.dashboard` — `obe/views.py:821`; `views.matrix` — `obe/views.py:826`

---

## UC-11 — Telusuri asal nilai CPL

**Aktor:** Kaprodi
**Tujuan:** Memastikan sebuah angka capaian dapat dipertanggungjawabkan sampai ke sumbernya.

**Prakondisi:** UC-09 menghasilkan snapshot.

**Alur utama**
1. Kaprodi memilih satu hasil capaian.
2. Sistem menampilkan seluruh sumber pembentuknya: nilai asesmen, pemetaan yang dipakai,
   koefisien, dan nilai ternormalisasi.

**Pascakondisi:** Angka capaian tertelusuri sampai skor mentah.

**Aturan**
- Sumber disimpan pada saat perhitungan, sehingga penelusuran memperlihatkan keadaan
  ketika angka itu dibuat, bukan keadaan sekarang.

**Keterlacakan:** `views.trace` — `obe/views.py:1019`; `AchievementSource` — `obe/models.py:725`

---

## Di luar lingkup inti

Dicatat agar jelas disengaja, bukan terlupa.

| Kelompok | Alasan ditunda |
|---|---|
| GPM: periksa, verifikasi, kembalikan RPS | Rantai inti sudah berjalan tanpa pemeriksaan mutu; ini lapisan kendali, bukan pembentuk angka |
| Dosen Wali dan Mahasiswa: baca capaian individual | Pembaca tambahan atas hasil yang sama |
| CQI: temuan, akar masalah, tindakan, bukti, penutupan | Tindak lanjut setelah pengukuran, bukan bagian pengukuran |
| Impor data historis dari workbook | Jalur data kedua yang berdampingan dengan jalur CPMK |
| Rekomendasi AI | Pelengkap, tidak memengaruhi angka capaian |
| Ekspor laporan | Keluaran atas hasil yang sudah ada |
