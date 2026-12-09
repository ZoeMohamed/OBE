# Brief: activity diagram proses bisnis pengukuran CPL (semua peran)

Versi 1 · 23 November 2026 · disusun dengan skill `activity-diagram-proses-bisnis` (`research-system/.claude/skills/`) dan mengikuti `../MASTER-CONTEXT-SEQUENCE.md` (v2).

Bagian 1–7 dan 10 adalah hasil analisis. **Agen ilustrator cukup mengikuti bagian 5, 8, dan 9.** Tabel node dan tabel alur di bagian 5 adalah acuan. PlantUML di bagian 9 dan berkas `pratinjau-AD0x.png` hanya pratinjau tata letak. Jangan menambah, menghapus, mengganti nama, atau memindah lajur aksi, dan jangan mengubah guard. Kalau ada yang tidak jelas, kembalikan ke agen analisis.

---

## Bagian 1 — Identitas

| Butir | Isi |
|---|---|
| Jenis | Activity diagram **proses bisnis usulan** (*to-be*) dengan swimlane per peran |
| Peran | Kaprodi, GPM, Dosen Pengampu, Dosen Wali, Mahasiswa, ditambah lajur Sistem |
| Kedudukan | Konteks sebelum use case. Menunjukkan siapa melakukan apa dan di mana keputusan bisnis diambil. Alur rinci tiap use case tetap di teks use case, robustness, dan sequence. |
| Hasil | Enam diagram: AD-00 ikhtisar dan AD-01 sampai AD-05 rincian |
| Sumber utama | `obe-django/SRS_OBE_CPL.md` bagian 3, 5, 9, 10, 14; `00-penurunan-kebutuhan.md`; `02-spesifikasi-use-case.md`; master context bagian 5–7 |
| Pelengkap | `obe/services.py` (`verify_rps`, `release_score`, `calculate_class`, `close_cqi`), `obe/permissions.py`, basis data (dibaca `-readonly`) |

**Proses berjalan (*as-is*) tidak dibuat.** Belum ada data wawancara atau dokumen tentang cara workbook `Asesmen_CPL_Anonim.xlsx` diisi saat ini, jadi prosesnya tidak dikarang (pertanyaan terbuka 1).

## Bagian 2 — Dasar domain

### 2.1 Peran dan tanggung jawab

| Peran | Tanggung jawab bisnis | Keputusan | Sumber |
|---|---|---|---|
| Kaprodi | Menetapkan kurikulum, mata kuliah, CPL, bobot CPL–mata kuliah, ambang dan target | Kurikulum aktif, bobot disetujui, target capaian | SRS 3 [B]; K-01..K-06 [B] |
| GPM | Memeriksa konsistensi OBE dan memantau mutu | RPS layak diverifikasi; hasil perlu CQI atau tidak | SRS 3 [B] |
| Dosen Pengampu | Menyusun RPS, CPMK, asesmen, rubrik; memberi dan merilis nilai | Desain pembelajaran dan nilai kelas yang diampu | SRS 3 [B]; UC-05..UC-08 [B] |
| Dosen Wali | Memantau capaian mahasiswa bimbingan | Saran akademik untuk CPL rendah | SRS 3 [B] |
| Mahasiswa | Mengikuti pembelajaran dan melihat hasil pribadi | Tidak membuat keputusan agregat | SRS 3, 3.1 [B] |
| Sistem | Memeriksa aturan, menghitung capaian, mengubah status | — | UC-09 [B] |

Kelima peran sama dengan isi tabel `obe_role` di basis data (KAPRODI, GPM, DOSEN_PENGAMPU, DOSEN_WALI, MAHASISWA) [I].

### 2.2 Aturan yang menentukan bentuk alur

| ID | Aturan | Sumber | Dipakai di |
|---|---|---|---|
| R-03 | Kurikulum aktif tidak diubah; perubahan lewat versi baru | [B] [I] | AD-01 (aktivasi paling akhir) |
| R-14 | Bobot diusulkan lalu disetujui; hanya yang disetujui dipakai | [B] [I] | AD-01 |
| R-15 | Bobot yang sudah disetujui tidak diubah | [I], perlu konfirmasi | AD-01 (pemeriksaan GPM sebelum persetujuan) |
| R-17 | Ambang dan target per CPL per periode | [B] [I] | AD-00 |
| PB-07 | Hanya nilai sah (Released) masuk perhitungan | SRS 2 [B] | AD-03, AD-04 |
| PB-08 | Hasil resmi disimpan sebagai snapshot | SRS 2 [B] | AD-04 |
| SRS 3.1 | Penyusun RPS bukan satu-satunya pengesah; penutup CQI berbeda dari pelaksana | [B] | AD-02, AD-05 |
| SRS 10 | RPS belum Verified tidak boleh dihitung; tanpa mahasiswa valid, perhitungan ditolak | [B] | AD-04 |

## Bagian 3 — Konvensi

Konvensi KA-1 sampai KA-10 di skill berlaku penuh. Yang paling menentukan isi diagram ini:

- **KA-3**: aksi Sistem hanya digambar bila sistem memeriksa aturan bisnis, menghitung, atau mengubah status. Menyimpan isian biasa (mata kuliah, CPL, kelas) dan menampilkan data tidak digambar.
- **KA-7**: cabang yang selesai sendiri diakhiri flow final (⊗).
- **KA-8**: aksi di AD-00 yang dirinci di diagram lain diberi simbol garpu (⋔).
- **KA-9**: pemeriksaan isian, keunikan kode, login, dan hak akses tidak digambar.

## Bagian 4 — Daftar diagram

| ID | Judul | Lajur (kiri ke kanan) | Cakupan |
|---|---|---|---|
| AD-00 | Ikhtisar proses bisnis pengukuran CPL | Kaprodi · GPM · Dosen Pengampu · Mahasiswa · Sistem · Dosen Wali | Seluruh siklus, per periode akademik |
| AD-01 | Menyiapkan kerangka kurikulum | Kaprodi · Sistem · GPM | K-01..K-05; UC-01..UC-04; SRS 5.1 |
| AD-02 | Menyusun dan memverifikasi RPS | Dosen Pengampu · Sistem · GPM | UC-05, UC-06; SRS 5.2, 9 |
| AD-03 | Melaksanakan asesmen dan merilis nilai | Mahasiswa · Dosen Pengampu · Sistem | UC-07, UC-08; SRS 5.3 |
| AD-04 | Menghitung dan membaca capaian CPL | Sistem · Kaprodi · Dosen Wali · Mahasiswa | UC-09, UC-10, UC-11; SRS 5.4, 5.5, 8 |
| AD-05 | Siklus CQI | GPM · Dosen Pengampu · Sistem | SRS 5.6 |

---

## Bagian 5 — Isi diagram

### AD-00 Ikhtisar proses bisnis pengukuran CPL

| ID | Partisi | Jenis | Label | Sumber |
|---|---|---|---|---|
| S | Kaprodi | awal | — | — |
| N1 | Kaprodi | aksi panggil | Menyiapkan kerangka kurikulum | ⋔ AD-01; K-01..K-05 [B] |
| M1 | Kaprodi | merge | — | awal siklus tiap periode |
| N2 | Kaprodi | aksi | Menetapkan ambang dan target CPL periode | K-06, draf UC-12; R-16, R-17 [B]; A-04 |
| N3 | Kaprodi | aksi | Menyiapkan kelas, pengampu, dan peserta | 00-penurunan kebutuhan 5–6 [B]; aktor A-01 |
| N4 | Dosen Pengampu | aksi panggil | Menyusun dan mengajukan RPS | ⋔ AD-02; UC-05, UC-06 [B] |
| N5 | GPM | aksi panggil | Memverifikasi RPS | ⋔ AD-02; SRS 5.2 langkah 9 [B] |
| N6 | Mahasiswa | aksi panggil | Mengikuti perkuliahan dan asesmen | ⋔ AD-03; SRS 3, 5.3 [B] |
| N7 | Dosen Pengampu | aksi panggil | Menilai dan merilis nilai | ⋔ AD-03; UC-07, UC-08 [B] |
| N8 | Sistem | aksi panggil | Menghitung capaian CPL | ⋔ AD-04; UC-09 [B]; pemicu A-08 |
| F1 | Sistem | fork | — | — |
| N9 | Kaprodi | aksi panggil | Membaca dan menelusuri capaian CPL | ⋔ AD-04; UC-10, UC-11 [B] |
| N10 | Mahasiswa | aksi panggil | Melihat capaian CPL pribadi | ⋔ AD-04; 00-penurunan kebutuhan 12; SRS 3.1 [B] |
| FF1 | Mahasiswa | akhir alur | — | — |
| N11 | Dosen Wali | aksi panggil | Memantau capaian mahasiswa bimbingan | ⋔ AD-04; 00-penurunan kebutuhan 12; SRS 3 [B] |
| FF2 | Dosen Wali | akhir alur | — | — |
| N12 | GPM | aksi | Menilai capaian CPL terhadap target | SRS 3 (keputusan GPM), 5.6 langkah 1 [B] |
| D1 | GPM | keputusan | Ada CPL di bawah target? | SRS 5.6 [B] |
| N13 | GPM | aksi panggil | Menjalankan siklus CQI | ⋔ AD-05; SRS 5.6 [B] |
| M2 | GPM | merge | — | — |
| D2 | Kaprodi | keputusan | Ada periode akademik berikutnya? | SRS 5.6 langkah 6 [B] |
| E | Kaprodi | akhir | — | — |

| # | Dari | Ke | Guard |
|---|---|---|---|
| 1 | S | N1 | — |
| 2 | N1 | M1 | — |
| 3 | M1 | N2 | — |
| 4 | N2 | N3 | — |
| 5 | N3 | N4 | — |
| 6 | N4 | N5 | — |
| 7 | N5 | N6 | — |
| 8 | N6 | N7 | — |
| 9 | N7 | N8 | — |
| 10 | N8 | F1 | — |
| 11 | F1 | N9 | — |
| 12 | F1 | N10 | — |
| 13 | F1 | N11 | — |
| 14 | N10 | FF1 | — |
| 15 | N11 | FF2 | — |
| 16 | N9 | N12 | — |
| 17 | N12 | D1 | — |
| 18 | D1 | N13 | [ada] |
| 19 | D1 | M2 | [semua tercapai] |
| 20 | N13 | M2 | — |
| 21 | M2 | D2 | — |
| 22 | D2 | M1 | [ya] |
| 23 | D2 | E | [tidak] |

**Catatan AD-00**

1. Kerangka kurikulum (N1) disiapkan sekali per versi kurikulum. Langkah N2 sampai D2 berulang setiap periode akademik.
2. Urutan N2 dan N3 bukan ketergantungan; keduanya hanya harus selesai sebelum RPS disusun.
3. CQI (N13) dibuka pada periode ini dan baru bisa ditutup setelah pengukuran ulang pada periode berikutnya (AD-05). Itu sebabnya alurnya kembali ke M1.
4. Fork F1 **tidak punya join**. Cabang Mahasiswa dan Dosen Wali selesai sendiri di FF1 dan FF2, dan tidak menahan alur Kaprodi–GPM.

### AD-01 Menyiapkan kerangka kurikulum

| ID | Partisi | Jenis | Label | Sumber |
|---|---|---|---|---|
| S | Kaprodi | awal | — | — |
| A1 | Kaprodi | aksi | Membuat kurikulum berversi | K-01; UC-01 langkah 1; R-01 [B] |
| A2 | Sistem | aksi | Menyimpan kurikulum berstatus belum aktif | UC-01 langkah 2 [B] |
| F1 | Kaprodi | fork | — | UC-01 mendahului UC-02 dan UC-03 (`01-use-case.puml`) |
| A3 | Kaprodi | aksi | Mendaftarkan mata kuliah beserta SKS | K-02; UC-02 langkah 1; R-05, R-07 [B] |
| A4 | Kaprodi | aksi | Menempatkan mata kuliah pada kurikulum dan semester | K-03; UC-02 langkah 2; R-08 [B] |
| A5 | Kaprodi | aksi | Merumuskan CPL kurikulum | K-04; UC-03; R-09 [B] |
| J1 | Kaprodi | join | — | UC-02 dan UC-03 mendahului UC-04 |
| M1 | Kaprodi | merge | — | — |
| A6 | Kaprodi | aksi | Mengusulkan bobot kontribusi mata kuliah terhadap CPL | K-05; UC-04 langkah 1–2; R-11 [B] |
| A7 | Sistem | aksi | Menyimpan pemetaan berstatus usulan | UC-04 langkah 3; R-14 [B] |
| A8 | GPM | aksi | Memeriksa kecukupan mata kuliah pengukur tiap CPL | SRS 5.1 langkah 6 [B]; urutan A-02 |
| D1 | GPM | keputusan | Setiap CPL cukup terukur? | SRS 5.1 langkah 6 [B] |
| A9 | GPM | aksi | Menyampaikan CPL yang belum cukup terukur | SRS 5.1 langkah 6 [B]; A-02 |
| A10 | Kaprodi | aksi | Menyetujui bobot kontribusi | K-05; UC-04 langkah 4; R-14 [B] |
| A11 | Sistem | aksi | Mengubah status pemetaan menjadi Approved | UC-04 langkah 4 [B] |
| A12 | Kaprodi | aksi | Mengaktifkan kurikulum | K-01; UC-01 langkah 3; SRS 5.1 langkah 7 [B]; A-03 |
| A13 | Sistem | aksi | Mengubah status kurikulum menjadi aktif | UC-01 langkah 3; R-03 [B] |
| E | Sistem | akhir | — | — |

| # | Dari | Ke | Guard |
|---|---|---|---|
| 1 | S | A1 | — |
| 2 | A1 | A2 | — |
| 3 | A2 | F1 | — |
| 4 | F1 | A3 | — |
| 5 | A3 | A4 | — |
| 6 | A4 | J1 | — |
| 7 | F1 | A5 | — |
| 8 | A5 | J1 | — |
| 9 | J1 | M1 | — |
| 10 | M1 | A6 | — |
| 11 | A6 | A7 | — |
| 12 | A7 | A8 | — |
| 13 | A8 | D1 | — |
| 14 | D1 | A9 | [belum] |
| 15 | A9 | M1 | — |
| 16 | D1 | A10 | [cukup] |
| 17 | A10 | A11 | — |
| 18 | A11 | A12 | — |
| 19 | A12 | A13 | — |
| 20 | A13 | E | — |

**Catatan AD-01**

1. Fork F1 dan join J1 diambil dari hubungan `<<precedes>>` di diagram use case: mata kuliah dan CPL sama-sama hanya bergantung pada kurikulum, dan keduanya harus ada sebelum bobot.
2. Status kurikulum ditulis "belum aktif" dan "aktif" (satu kosakata, S-05). Status pemetaan ditulis "usulan" dan "Approved", sama dengan teks UC-04.
3. Bila K-01 ternyata tidak memuat aktivasi, hapus A12 dan A13 lalu sambungkan A11 ke E.

### AD-02 Menyusun dan memverifikasi RPS

| ID | Partisi | Jenis | Label | Sumber |
|---|---|---|---|---|
| S | Dosen Pengampu | awal | — | — |
| R1 | Dosen Pengampu | aksi | Membuka kelas yang ditugaskan | SRS 5.2 langkah 1 [B] |
| R2 | Dosen Pengampu | aksi | Menyusun RPS dan rencana pertemuan | UC-05 langkah 1; SRS 5.2 langkah 6 [B]; A-11 |
| R3 | Dosen Pengampu | aksi | Merumuskan CPMK beserta level Bloom | UC-05 langkah 2; SRS 5.2 langkah 3 [B] |
| R4 | Dosen Pengampu | aksi | Memetakan CPMK ke CPL yang disetujui beserta bobotnya | UC-05 langkah 3; SRS 5.2 langkah 2 dan 4 [B] |
| R5 | Dosen Pengampu | aksi | Menyusun asesmen dan bobotnya terhadap CPMK | UC-06 langkah 1–2; SRS 5.2 langkah 7 [B]; A-12 |
| D1 | Dosen Pengampu | keputusan | Asesmen memerlukan rubrik? | UC-06 langkah 3; SRS 9 butir 8 [B] |
| R6 | Dosen Pengampu | aksi | Menyusun rubrik asesmen | UC-06 langkah 3 [B]; A-10 |
| M1 | Dosen Pengampu | merge | — | — |
| M2 | Dosen Pengampu | merge | — | titik pengajuan ulang |
| R7 | Dosen Pengampu | aksi | Mengajukan RPS | SRS 5.2 langkah 9 [B] |
| R8 | Sistem | aksi | Memeriksa kelengkapan RPS | SRS 5.2 langkah 8, bagian 9 [B]; A-06 |
| D2 | Sistem | keputusan | RPS lengkap? | SRS 5.2 langkah 8 [B] |
| R9 | Sistem | aksi | Mengubah status RPS menjadi Submitted | SRS 5.2 langkah 9 [B]; nama status [I] |
| R10 | GPM | aksi | Memeriksa konsistensi OBE pada RPS | SRS 3, 5.2 langkah 9 [B]; A-07 |
| D3 | GPM | keputusan | RPS layak? | SRS 3 (keputusan GPM) [B] |
| R11 | GPM | aksi | Mengembalikan RPS dengan catatan revisi | SRS 5.2 langkah 9 [B] |
| R12 | Sistem | aksi | Mengembalikan status RPS menjadi Draft | A-05 [I] |
| M3 | Sistem | merge | — | — |
| R13 | GPM | aksi | Memverifikasi RPS | SRS 5.2 langkah 9 [B] |
| R14 | Sistem | aksi | Mengubah status RPS menjadi Verified | SRS 9 butir 10 [B]; pencatat verifikator [I] |
| E | Sistem | akhir | — | — |
| R15 | Dosen Pengampu | aksi | Merevisi RPS | SRS 5.2 langkah 9 [B] |

| # | Dari | Ke | Guard |
|---|---|---|---|
| 1 | S | R1 | — |
| 2 | R1 | R2 | — |
| 3 | R2 | R3 | — |
| 4 | R3 | R4 | — |
| 5 | R4 | R5 | — |
| 6 | R5 | D1 | — |
| 7 | D1 | R6 | [perlu] |
| 8 | D1 | M1 | [tidak perlu] |
| 9 | R6 | M1 | — |
| 10 | M1 | M2 | — |
| 11 | M2 | R7 | — |
| 12 | R7 | R8 | — |
| 13 | R8 | D2 | — |
| 14 | D2 | M3 | [belum lengkap] |
| 15 | D2 | R9 | [lengkap] |
| 16 | R9 | R10 | — |
| 17 | R10 | D3 | — |
| 18 | D3 | R11 | [perlu revisi] |
| 19 | R11 | R12 | — |
| 20 | R12 | M3 | — |
| 21 | D3 | R13 | [layak] |
| 22 | R13 | R14 | — |
| 23 | R14 | E | — |
| 24 | M3 | R15 | — |
| 25 | R15 | M2 | — |

**Catatan AD-02**

1. Prasyarat: pemetaan CPL–mata kuliah sudah Approved (UC-05 prakondisi). Karena itu R4 berbunyi "CPL yang disetujui": Dosen Pengampu hanya mengisi kombinasi yang sudah disetujui Kaprodi.
2. Keputusan D1 berlaku untuk tiap asesmen.
3. R10: pemeriksa harus orang yang berbeda dari penyusun RPS (SRS 3.1 [B]; batasan `rps_check_0` [I]). Tulis sebagai catatan di samping R10: "Pemeriksa bukan penyusun RPS."
4. Pemeriksaan kelengkapan R8 mencakup: setiap CPMK terhubung ke CPL mata kuliah itu, setiap CPMK punya asesmen, bobot asesmen sesuai kebijakan, dan rubrik tersedia (SRS 9). Rinciannya tidak ditulis di gambar.

### AD-03 Melaksanakan asesmen dan merilis nilai

| ID | Partisi | Jenis | Label | Sumber |
|---|---|---|---|---|
| S | Dosen Pengampu | awal | — | — |
| P1 | Dosen Pengampu | aksi | Melaksanakan perkuliahan sesuai RPS | SRS 5.3 langkah 1 [B] |
| M1 | Dosen Pengampu | merge | — | awal tiap asesmen |
| P2 | Dosen Pengampu | aksi | Memberikan asesmen | SRS 5.3 langkah 1 [B] |
| P3 | Mahasiswa | aksi | Mengerjakan asesmen | SRS 3 (Mahasiswa mengikuti pembelajaran) [B] |
| M2 | Dosen Pengampu | merge | — | kembali bila syarat rilis tidak terpenuhi |
| M3 | Dosen Pengampu | merge | — | kembali bila nilai perlu dikoreksi |
| P4 | Dosen Pengampu | aksi | Memasukkan skor mentah dan skor rubrik | UC-07 langkah 1; SRS 5.3 langkah 2 [B] |
| P5 | Sistem | aksi | Menyimpan nilai berstatus Draft | UC-07 langkah 2 [B] |
| P6 | Dosen Pengampu | aksi | Memeriksa nilai Draft | SRS 5.3 langkah 4 [B] |
| D1 | Dosen Pengampu | keputusan | Nilai sudah benar? | SRS 5.3 langkah 4–5 [B] |
| P7 | Dosen Pengampu | aksi | Merilis nilai | UC-08 langkah 1 [B] |
| P8 | Sistem | aksi | Memeriksa syarat rilis | UC-08 langkah 2 [B]; syarat RPS Verified [I] |
| D2 | Sistem | keputusan | Syarat rilis terpenuhi? | UC-08 alur alternatif [B] |
| P9 | Sistem | aksi | Mengubah status nilai menjadi Released | UC-08 langkah 3–4; PB-07 [B] |
| D3 | Dosen Pengampu | keputusan | Masih ada asesmen? | SRS 5.3 [B] |
| E | Dosen Pengampu | akhir | — | — |

| # | Dari | Ke | Guard |
|---|---|---|---|
| 1 | S | P1 | — |
| 2 | P1 | M1 | — |
| 3 | M1 | P2 | — |
| 4 | P2 | P3 | — |
| 5 | P3 | M2 | — |
| 6 | M2 | M3 | — |
| 7 | M3 | P4 | — |
| 8 | P4 | P5 | — |
| 9 | P5 | P6 | — |
| 10 | P6 | D1 | — |
| 11 | D1 | M3 | [perlu koreksi] |
| 12 | D1 | P7 | [sudah benar] |
| 13 | P7 | P8 | — |
| 14 | P8 | D2 | — |
| 15 | D2 | M2 | [tidak terpenuhi] |
| 16 | D2 | P9 | [terpenuhi] |
| 17 | P9 | D3 | — |
| 18 | D3 | M1 | [ya] |
| 19 | D3 | E | [tidak] |

**Catatan AD-03**

1. Prasyarat: RPS kelas sudah Verified dan mahasiswa terdaftar di kelas (UC-07 prakondisi).
2. Catatan di samping P9: "Waktu rilis, penilai, dan jejak audit dicatat." (UC-08 langkah 3–4).
3. Penolakan skor di luar rentang (UC-07 alur alternatif) tidak digambar, karena itu pemeriksaan isian (KA-9).
4. Syarat rilis P8: rentang nilai sah dan, bila ada rubrik, total skor rubrik sama dengan skor mentah (UC-08 langkah 2).

### AD-04 Menghitung dan membaca capaian CPL

| ID | Partisi | Jenis | Label | Sumber |
|---|---|---|---|---|
| S | Sistem | awal | — | — |
| H1 | Sistem | aksi | Memeriksa RPS Verified dan nilai Released kelas | SRS 5.4 langkah 1, bagian 10 [B]; pemicu A-08 |
| D1 | Sistem | keputusan | Syarat perhitungan terpenuhi? | SRS 10 [B] |
| E1 | Sistem | akhir | — | — |
| H2 | Sistem | aksi | Menghitung nilai CPMK dari nilai asesmen | UC-09 langkah 2; SRS 6.1 [B] |
| H3 | Sistem | aksi | Menghitung nilai CPL tiap mata kuliah | UC-09 langkah 3; SRS 6.2 [B] |
| H4 | Sistem | aksi | Menghitung nilai CPL mahasiswa dari poin dan paket | SRS 6.3–6.4 [B]; anggaran 144 poin [P] |
| H5 | Sistem | aksi | Membandingkan nilai dengan ambang dan menghitung cakupan | SRS 5.4 langkah 6–7, 6.6 [B] |
| H6 | Sistem | aksi | Menyimpan snapshot beserta jejak sumbernya | UC-09 langkah 4–5; PB-08 [B] |
| F1 | Sistem | fork | — | — |
| K1 | Kaprodi | aksi | Memilih angkatan dan konteks analisis | UC-10 langkah 1–2 [B] |
| K2 | Kaprodi | aksi | Membaca nilai, cakupan, dan capaian kohort | UC-10 langkah 3; SRS 8.1 [B] |
| D2 | Kaprodi | keputusan | Perlu menelusuri asal nilai? | UC-11 [B] |
| K3 | Kaprodi | aksi | Menelusuri asal nilai CPL | UC-11 [B] |
| M1 | Kaprodi | merge | — | — |
| W1 | Dosen Wali | aksi | Membaca capaian CPL mahasiswa bimbingan | 00-penurunan kebutuhan 12; SRS 3 [B] |
| D3 | Dosen Wali | keputusan | Ada CPL di bawah ambang? | SRS 3 (keputusan Dosen Wali) [B] |
| W2 | Dosen Wali | aksi | Memberi saran akademik | SRS 3 [B] |
| M2 | Dosen Wali | merge | — | — |
| U1 | Mahasiswa | aksi | Melihat capaian CPL pribadi | 00-penurunan kebutuhan 12; SRS 3.1 [B] |
| J1 | Mahasiswa | join | — | — |
| E2 | Mahasiswa | akhir | — | — |

| # | Dari | Ke | Guard |
|---|---|---|---|
| 1 | S | H1 | — |
| 2 | H1 | D1 | — |
| 3 | D1 | E1 | [tidak terpenuhi] |
| 4 | D1 | H2 | [terpenuhi] |
| 5 | H2 | H3 | — |
| 6 | H3 | H4 | — |
| 7 | H4 | H5 | — |
| 8 | H5 | H6 | — |
| 9 | H6 | F1 | — |
| 10 | F1 | K1 | — |
| 11 | K1 | K2 | — |
| 12 | K2 | D2 | — |
| 13 | D2 | K3 | [ya] |
| 14 | D2 | M1 | [tidak] |
| 15 | K3 | M1 | — |
| 16 | F1 | W1 | — |
| 17 | W1 | D3 | — |
| 18 | D3 | W2 | [ada] |
| 19 | D3 | M2 | [tidak ada] |
| 20 | W2 | M2 | — |
| 21 | F1 | U1 | — |
| 22 | M1 | J1 | — |
| 23 | M2 | J1 | — |
| 24 | U1 | J1 | — |
| 25 | J1 | E2 | — |

**Catatan AD-04**

1. Catatan di samping S: "Dimulai setelah nilai kelas dirilis." Siapa pemicunya belum pasti (A-08).
2. Catatan di samping H6: "Status perhitungan Completed."
3. Catatan di samping K2: "Nilai dan cakupan ditampilkan terpisah." (UC-10 aturan).
4. Catatan di samping U1: "Hanya data diri sendiri." (SRS 3.1).
5. Di diagram ini ketiga pembaca digabung kembali di J1 supaya aktivitas punya satu akhir. Di AD-00 cabang Mahasiswa dan Dosen Wali berakhir sendiri, karena di sana alur utama masih berlanjut ke CQI.
6. Saran akademik W2 dilakukan Dosen Wali di luar sistem.

### AD-05 Siklus CQI

| ID | Partisi | Jenis | Label | Sumber |
|---|---|---|---|---|
| S | GPM | awal | — | — |
| Q1 | GPM | aksi | Membuka CPL yang belum mencapai target | SRS 5.6 langkah 1 [B] |
| Q2 | GPM | aksi | Menelusuri penyebab gap | SRS 5.6 langkah 2 [B] |
| Q3 | GPM | aksi | Mencatat temuan dan akar masalah | SRS 5.6 langkah 3 [B] |
| M1 | GPM | merge | — | — |
| Q4 | GPM | aksi | Menetapkan PIC, tindakan, bukti, dan tenggat | SRS 5.6 langkah 4 [B] |
| Q5 | Sistem | aksi | Mencatat CQI berstatus Open beserta tindakannya | SRS 5.6 langkah 4 [B]; nama status [I] |
| Q6 | Dosen Pengampu | aksi | Melaksanakan tindakan perbaikan | SRS 5.6 langkah 5 [B]; PIC A-09 |
| Q7 | Dosen Pengampu | aksi | Mengunggah bukti pelaksanaan | SRS 5.6 langkah 5 [B] |
| Q8 | Sistem | aksi | Mengubah status tindakan menjadi Completed | [I] |
| Q9 | Sistem | aksi panggil | Mengukur ulang capaian pada periode berikutnya | ⋔ AD-04; SRS 5.6 langkah 6 [B] |
| Q10 | GPM | aksi | Menilai efektivitas tindakan | SRS 5.6 langkah 7; SRS 3.1 [B] |
| D1 | GPM | keputusan | Tindakan efektif dan bukti lengkap? | SRS 5.6 langkah 8 [B] |
| Q11 | GPM | aksi | Menutup CQI | SRS 5.6 langkah 8 [B] |
| Q12 | Sistem | aksi | Mengubah status CQI menjadi Closed | [I] |
| E | Sistem | akhir | — | — |

| # | Dari | Ke | Guard |
|---|---|---|---|
| 1 | S | Q1 | — |
| 2 | Q1 | Q2 | — |
| 3 | Q2 | Q3 | — |
| 4 | Q3 | M1 | — |
| 5 | M1 | Q4 | — |
| 6 | Q4 | Q5 | — |
| 7 | Q5 | Q6 | — |
| 8 | Q6 | Q7 | — |
| 9 | Q7 | Q8 | — |
| 10 | Q8 | Q9 | — |
| 11 | Q9 | Q10 | — |
| 12 | Q10 | D1 | — |
| 13 | D1 | M1 | [belum] |
| 14 | D1 | Q11 | [ya] |
| 15 | Q11 | Q12 | — |
| 16 | Q12 | E | — |

**Catatan AD-05**

1. Catatan di samping Q10: "Penilai bukan PIC." (SRS 3.1 [B]; `close_cqi` menolak pemilik CQI menutup sendiri [I]).
2. Catatan di samping Q12: "Jejak audit dicatat."
3. Bila tindakan belum efektif, GPM menetapkan tindakan lanjutan pada CQI yang sama (alur 13). CQI tetap berstatus Open.

---

## Bagian 6 — Keterlacakan

| Kebutuhan / use case | Aksi |
|---|---|
| K-01 Mengelola kurikulum (UC-01) | AD-01 A1, A2, A12, A13 |
| K-02 Mendaftarkan mata kuliah (UC-02 langkah 1) | AD-01 A3 |
| K-03 Memetakan mata kuliah ke kurikulum (UC-02 langkah 2) | AD-01 A4 |
| K-04 Membuat CPL (UC-03) | AD-01 A5 |
| K-05 Menetapkan bobot kontribusi (UC-04) | AD-01 A6, A7, A10, A11 |
| K-06 Menetapkan ambang dan target (draf UC-12) | AD-00 N2 |
| Kebutuhan 5–6: buka kelas, daftarkan mahasiswa | AD-00 N3 |
| UC-05 Susun CPMK dan petakan ke CPL | AD-02 R2, R3, R4 |
| UC-06 Kelola asesmen dan petakan ke CPMK | AD-02 R5, D1, R6 |
| UC-07 Input nilai (Draft) | AD-03 P4, P5 |
| UC-08 Rilis nilai | AD-03 P7, P8, D2, P9 |
| UC-09 Hitung capaian dan simpan snapshot | AD-04 H1–H6 |
| UC-10 Lihat capaian CPL | AD-04 K1, K2 |
| UC-11 Telusuri asal nilai CPL | AD-04 K3 |
| Kebutuhan 12: Dosen Wali dan Mahasiswa melihat nilai CPL | AD-04 W1, U1 |
| GPM: verifikasi RPS (di luar lingkup inti UC) | AD-02 R10–R13 |
| CQI (di luar lingkup inti UC) | AD-05 |

Semua use case UC-01 sampai UC-11 dan semua kebutuhan K-01 sampai K-06 muncul paling sedikit sekali.

**Pembanding dari basis data `obe-django`** (dibaca `-readonly`, 23 November 2026), untuk menunjukkan bahwa status di diagram memang dipakai:

| Data | Isi |
|---|---|
| RPS | 69 Verified, 5 Draft; 65 persetujuan Submitted → Verified |
| Nilai | 1.819 Released, 50 Draft |
| Perhitungan | 64 berstatus Completed |
| CQI | 237 Open, 2 Closed; semua pemiliknya berperan Dosen Pengampu; 2 verifikasi Effective |

## Bagian 7 — Asumsi, selisih, dan pertanyaan terbuka

### 7.1 Asumsi

| ID | Asumsi | Alasan | Diagram |
|---|---|---|---|
| A-01 | Kaprodi membuka kelas, menugaskan pengampu, dan mendaftarkan mahasiswa | `00-penurunan` bagian 7 temuan 1 melekatkannya sementara ke Kaprodi; SRS 3 dan 4.1 menyebut Admin Akademik | AD-00 N3 |
| A-02 | GPM memeriksa kecukupan pemetaan **sebelum** Kaprodi menyetujui bobot | Urutan tidak tertulis; dipilih karena bobot yang sudah disetujui tidak bisa diubah (R-15) | AD-01 A8, A9 |
| A-03 | Kurikulum diaktifkan setelah pemetaan disetujui | SRS 5.1 langkah 7; R-03; menutup celah S-06 | AD-01 A12 |
| A-04 | Ambang dan target ditetapkan setiap periode, sebelum RPS disusun | R-17 per periode; SRS 5.1 menyebut target sebagai keluaran tahap A | AD-00 N2 |
| A-05 | RPS yang dikembalikan kembali berstatus Draft | Implementasi tidak punya status "dikembalikan" | AD-02 R12 |
| A-06 | Kelengkapan RPS diperiksa saat diajukan | SRS 5.2 langkah 8 mendahului langkah 9; implementasi memeriksa saat verifikasi | AD-02 R8 |
| A-07 | Verifikator RPS adalah GPM | Implementasi `verify_rps` hanya untuk GPM [I]; SRS 5.2 menyebut "GPM/Kaprodi" | AD-02 R10–R13 |
| A-08 | Perhitungan dimulai setelah nilai kelas dirilis | UC-09 beraktor Sistem tanpa pemicu tertulis; implementasi mengizinkan Kaprodi, GPM, dan Dosen Pengampu [I] | AD-00 N8, AD-04 S |
| A-09 | PIC tindakan CQI adalah Dosen Pengampu | Data: semua 239 CQI dimiliki Dosen Pengampu [I]; SRS 5.6 hanya menyebut "PIC" | AD-05 Q6, Q7 |
| A-10 | Rubrik hanya untuk asesmen yang membutuhkannya | UC-06 langkah 3, SRS 9 butir 8; implementasi mewajibkan rubrik untuk semua asesmen | AD-02 D1, R6 |
| A-11 | Rencana pertemuan berisi 16 pertemuan | Hanya ada di implementasi `verify_rps` [I] | AD-02 R2 |
| A-12 | Total bobot asesmen sama dengan 1 | Implementasi [I]; SRS hanya menyebut "sesuai kebijakan prodi" | AD-02 R5 |

### 7.2 Selisih implementasi (tidak digambar sebagai rancangan)

| ID | Perilaku `obe-django` | Sikap rancangan |
|---|---|---|
| S-AD-1 | Tidak ada form tulis untuk peran mana pun; semua pengelolaan lewat Django Admin yang hanya bisa dibuka superuser (S-01) | Setiap peran melakukan aksinya sendiri |
| S-AD-2 | Kelengkapan RPS baru diperiksa saat GPM memverifikasi | Diperiksa saat diajukan (A-06) |
| S-AD-3 | Rubrik Published wajib untuk setiap asesmen | Rubrik bila perlu (A-10) |
| S-AD-4 | RPS tidak punya status "dikembalikan" dan tidak menyimpan catatan revisi | Catatan revisi ada di R11 |
| S-AD-5 | Pemeriksaan kecukupan pemetaan oleh GPM tidak tercatat di data | Digambar sebagai aksi GPM (A8) |
| S-AD-6 | Persetujuan bobot tidak punya perintah sendiri (S-07) | Menyetujui adalah aksi terpisah (A10) |

### 7.3 Pertanyaan terbuka

1. Apakah pembimbing juga meminta **proses berjalan** (*as-is*)? Kalau ya, perlu keterangan siapa yang mengisi workbook nilai saat ini, kapan, dan siapa yang membacanya.
2. Siapa yang membuka kelas dan mendaftarkan mahasiswa: Kaprodi atau Admin Akademik (A-01)? Bila Admin Akademik, tambahkan lajurnya di AD-00 dan pindahkan N3 ke sana.
3. Siapa yang memicu perhitungan capaian (A-08)?
4. Apakah K-01 memuat aktivasi kurikulum? Kalau tidak, ikuti catatan AD-01 butir 3.
5. Apakah Kaprodi ikut memverifikasi RPS bersama GPM (A-07)?
6. Apakah Kaprodi berperan di siklus CQI, misalnya mengesahkan penutupan?

### 7.4 Di luar diagram

| Hal | Alasan |
|---|---|
| Profil Lulusan (SRS 5.1 langkah 2–3) | Tidak ada di K-01..K-06 dan tidak memengaruhi angka capaian |
| Sub-CPMK dan rincian pertemuan | `00-penurunan` bagian 6: nilai CPL tidak melewatinya; cukup terwakili di R2 |
| Rekomendasi AI | Pelengkap; PB-10: tidak boleh mengubah data otomatis |
| Impor workbook historis | Jalur data kedua, bukan proses usulan |
| Ekspor laporan, login, hak akses | KA-9; bukan pembentuk proses |
| Pimpinan/Reviewer | Tidak punya peran di sistem (`obe_role`) |

---

## Bagian 8 — Instruksi penggambaran

### 8.1 Hasil yang diminta

| Diagram | Berkas | Kanvas putih (kira-kira) |
|---|---|---|
| AD-00 | `00-activity-AD00-ikhtisar.png` | 2000 × 1150 px |
| AD-01 | `00-activity-AD01-kerangka-kurikulum.png` | 1600 × 950 px |
| AD-02 | `00-activity-AD02-rps.png` | 1500 × 1200 px |
| AD-03 | `00-activity-AD03-asesmen-nilai.png` | 1000 × 1000 px |
| AD-04 | `00-activity-AD04-capaian.png` | 1400 × 950 px |
| AD-05 | `00-activity-AD05-cqi.png` | 1000 × 950 px |

Simpan di `obe-django/docs/iconix/`. Simpan juga berkas sumbernya dengan nama yang sama.

### 8.2 Notasi

| Elemen | Bentuk |
|---|---|
| Lajur | Kolom tegak sama lebar, nama peran di kepala (tebal, 14 px), dipisah garis tegak 1,5 px |
| Awal | Lingkaran hitam penuh, 20 px |
| Akhir | Lingkaran hitam di dalam cincin, 24 px |
| Akhir alur | Lingkaran dengan tanda X, 22 px |
| Aksi | Persegi panjang bersudut bulat (radius 10 px), teks 11–12 px di tengah |
| Aksi panggil | Aksi dengan simbol garpu ⋔ kecil di pojok kanan bawah |
| Keputusan dan merge | Belah ketupat 28 px; pertanyaan keputusan ditulis di sebelah kirinya, 10–11 px |
| Fork dan join | Batang hitam 6 px |
| Alur | Garis utuh siku-siku, kepala panah terbuka |
| Guard | `[ … ]` 10 px di dekat pangkal alur |
| Catatan | Persegi dengan sudut terlipat, dihubungkan garis putus-putus ke node |

Gaya: hitam putih, garis 1,5 px, tanpa warna dan bayangan, Arial/Helvetica.

### 8.3 Tata letak

Ikuti `pratinjau-AD0x.png` di folder ini, dengan perbedaan berikut:

| Diagram | Pratinjau PlantUML | Gambar akhir |
|---|---|---|
| AD-00 | Ada batang join setelah cabang Kaprodi, Mahasiswa, dan Dosen Wali | **Tidak ada join.** Panah dari N9 langsung ke N12. |
| AD-00, AD-05 | Simbol ⋔ berupa huruf di akhir label | Gambar simbol garpu di pojok kanan bawah kotak aksi, di luar teks |
| AD-02 | Garis "perlu revisi" dan "layak" bersilangan di lajur Sistem | Letakkan R12 tepat di bawah R11 dan R14 tepat di bawah R13 supaya tidak bersilangan |
| AD-04 | Join di lajur Mahasiswa | Join boleh direntangkan melewati lajur Kaprodi sampai Mahasiswa |
| Semua | Catatan diagram tidak ada di pratinjau | Tambahkan catatan yang disebut di bagian 5 |

Garis balik (alur ke merge di atasnya) lewat tepi kiri lajur dan masuk ke merge dari samping.

### 8.4 Larangan

1. Jangan menambah lajur, termasuk Admin Akademik, Database, atau Aplikasi.
2. Jangan menambah aksi "Menampilkan …", "Login", atau "Mengisi form".
3. Jangan mengganti label aksi, pertanyaan keputusan, atau guard.
4. Jangan memindahkan aksi ke lajur lain.
5. Jangan menggabungkan keputusan dan merge dalam satu belah ketupat.
6. Jangan memakai object node, warna, atau judul besar di kanvas.
7. Jangan menulis nama kelas, tabel, atau method (misalnya `verify_rps`, `CourseCplMap`).

### 8.5 Cek sebelum menyerahkan

| Diagram | Aksi | Keputusan | Merge | Fork/join | Akhir | Akhir alur | Alur |
|---|---|---|---|---|---|---|---|
| AD-00 | 13 (10 aksi panggil) | 2 | 2 | 1 fork, tanpa join | 1 | 2 | 23 |
| AD-01 | 13 | 1 | 1 | 1 fork, 1 join | 1 | 0 | 20 |
| AD-02 | 15 | 3 | 3 | 0 | 1 | 0 | 25 |
| AD-03 | 9 | 3 | 3 | 0 | 1 | 0 | 19 |
| AD-04 | 12 | 3 | 2 | 1 fork, 1 join | 2 | 0 | 25 |
| AD-05 | 12 (1 aksi panggil) | 1 | 1 | 0 | 1 | 0 | 16 |

- [ ] Setiap keputusan punya guard di semua alur keluarnya.
- [ ] Urutan lajur sama dengan bagian 4.
- [ ] Simbol ⋔ ada di semua aksi panggil (10 di AD-00, 1 di AD-05).
- [ ] Catatan dari bagian 5 sudah ditambahkan.

---

## Bagian 9 — Referensi PlantUML

Dirender dengan PlantUML 1.2024.7: `java -jar plantuml.jar -tpng berkas.puml`. Hasilnya `pratinjau-AD00.png` sampai `pratinjau-AD05.png` di folder ini.

**AD-00**

```plantuml
@startuml 00-activity-AD00-ikhtisar
' AD-00 Ikhtisar proses bisnis pengukuran CPL (usulan)
skinparam monochrome true
skinparam shadowing false
skinparam defaultFontName Arial
skinparam ArrowThickness 1.5
skinparam swimlaneWidth same
|Kaprodi|
|GPM|
|Dosen Pengampu|
|Mahasiswa|
|Sistem|
|Dosen Wali|
|Kaprodi|
start
:Menyiapkan kerangka kurikulum ⋔;
repeat
  :Menetapkan ambang dan target CPL periode;
  :Menyiapkan kelas, pengampu, dan peserta;
  |Dosen Pengampu|
  :Menyusun dan mengajukan RPS ⋔;
  |GPM|
  :Memverifikasi RPS ⋔;
  |Mahasiswa|
  :Mengikuti perkuliahan dan asesmen ⋔;
  |Dosen Pengampu|
  :Menilai dan merilis nilai ⋔;
  |Sistem|
  :Menghitung capaian CPL ⋔;
  fork
    |Kaprodi|
    :Membaca dan menelusuri capaian CPL ⋔;
  fork again
    |Mahasiswa|
    :Melihat capaian CPL pribadi ⋔;
    end
  fork again
    |Dosen Wali|
    :Memantau capaian mahasiswa bimbingan ⋔;
    end
  end fork
  |GPM|
  :Menilai capaian CPL terhadap target;
  if (Ada CPL di bawah target?) then ([ada])
    :Menjalankan siklus CQI ⋔;
  else ([semua tercapai])
  endif
  |Kaprodi|
repeat while (Ada periode akademik berikutnya?) is ([ya]) not ([tidak])
stop
@enduml
```

**AD-01**

```plantuml
@startuml 00-activity-AD01-kerangka-kurikulum
' AD-01 Menyiapkan kerangka kurikulum (K-01..K-05)
skinparam monochrome true
skinparam shadowing false
skinparam defaultFontName Arial
skinparam ArrowThickness 1.5
skinparam swimlaneWidth same
|Kaprodi|
|Sistem|
|GPM|
|Kaprodi|
start
:Membuat kurikulum berversi;
|Sistem|
:Menyimpan kurikulum berstatus belum aktif;
|Kaprodi|
fork
  :Mendaftarkan mata kuliah beserta SKS;
  :Menempatkan mata kuliah pada kurikulum dan semester;
fork again
  :Merumuskan CPL kurikulum;
end fork
repeat
  :Mengusulkan bobot kontribusi mata kuliah terhadap CPL;
  |Sistem|
  :Menyimpan pemetaan berstatus usulan;
  |GPM|
  :Memeriksa kecukupan mata kuliah pengukur tiap CPL;
  backward:Menyampaikan CPL yang belum cukup terukur;
repeat while (Setiap CPL cukup terukur?) is ([belum]) not ([cukup])
|Kaprodi|
:Menyetujui bobot kontribusi;
|Sistem|
:Mengubah status pemetaan menjadi Approved;
|Kaprodi|
:Mengaktifkan kurikulum;
|Sistem|
:Mengubah status kurikulum menjadi aktif;
stop
@enduml
```

**AD-02**

```plantuml
@startuml 00-activity-AD02-rps
' AD-02 Menyusun dan memverifikasi RPS (UC-05, UC-06)
skinparam monochrome true
skinparam shadowing false
skinparam defaultFontName Arial
skinparam ArrowThickness 1.5
skinparam swimlaneWidth same
|Dosen Pengampu|
|Sistem|
|GPM|
|Dosen Pengampu|
start
:Membuka kelas yang ditugaskan;
:Menyusun RPS dan rencana pertemuan;
:Merumuskan CPMK beserta level Bloom;
:Memetakan CPMK ke CPL yang disetujui beserta bobotnya;
:Menyusun asesmen dan bobotnya terhadap CPMK;
if (Asesmen memerlukan rubrik?) then ([perlu])
  :Menyusun rubrik asesmen;
else ([tidak perlu])
endif
repeat
  :Mengajukan RPS;
  |Sistem|
  :Memeriksa kelengkapan RPS;
  if (RPS lengkap?) then ([belum lengkap])
  else ([lengkap])
    |Sistem|
    :Mengubah status RPS menjadi Submitted;
    |GPM|
    :Memeriksa konsistensi OBE pada RPS;
    if (RPS layak?) then ([perlu revisi])
      |GPM|
      :Mengembalikan RPS dengan catatan revisi;
      |Sistem|
      :Mengembalikan status RPS menjadi Draft;
    else ([layak])
      |GPM|
      :Memverifikasi RPS;
      |Sistem|
      :Mengubah status RPS menjadi Verified;
      stop
    endif
  endif
  |Dosen Pengampu|
  :Merevisi RPS;
repeat while
@enduml
```

**AD-03**

```plantuml
@startuml 00-activity-AD03-asesmen-nilai
' AD-03 Melaksanakan asesmen dan merilis nilai (UC-07, UC-08)
skinparam monochrome true
skinparam shadowing false
skinparam defaultFontName Arial
skinparam ArrowThickness 1.5
skinparam swimlaneWidth same
|Mahasiswa|
|Dosen Pengampu|
|Sistem|
|Dosen Pengampu|
start
:Melaksanakan perkuliahan sesuai RPS;
repeat
  :Memberikan asesmen;
  |Mahasiswa|
  :Mengerjakan asesmen;
  |Dosen Pengampu|
  repeat
    repeat
      :Memasukkan skor mentah dan skor rubrik;
      |Sistem|
      :Menyimpan nilai berstatus Draft;
      |Dosen Pengampu|
      :Memeriksa nilai Draft;
    repeat while (Nilai sudah benar?) is ([perlu koreksi]) not ([sudah benar])
    :Merilis nilai;
    |Sistem|
    :Memeriksa syarat rilis;
  repeat while (Syarat rilis terpenuhi?) is ([tidak terpenuhi]) not ([terpenuhi])
  :Mengubah status nilai menjadi Released;
  |Dosen Pengampu|
repeat while (Masih ada asesmen?) is ([ya]) not ([tidak])
stop
@enduml
```

**AD-04**

```plantuml
@startuml 00-activity-AD04-capaian
' AD-04 Menghitung dan membaca capaian CPL (UC-09, UC-10, UC-11)
skinparam monochrome true
skinparam shadowing false
skinparam defaultFontName Arial
skinparam ArrowThickness 1.5
skinparam swimlaneWidth same
|Sistem|
|Kaprodi|
|Dosen Wali|
|Mahasiswa|
|Sistem|
start
:Memeriksa RPS Verified dan nilai Released kelas;
if (Syarat perhitungan terpenuhi?) then ([tidak terpenuhi])
  stop
else ([terpenuhi])
endif
:Menghitung nilai CPMK dari nilai asesmen;
:Menghitung nilai CPL tiap mata kuliah;
:Menghitung nilai CPL mahasiswa dari poin dan paket;
:Membandingkan nilai dengan ambang dan menghitung cakupan;
:Menyimpan snapshot beserta jejak sumbernya;
fork
  |Kaprodi|
  :Memilih angkatan dan konteks analisis;
  :Membaca nilai, cakupan, dan capaian kohort;
  if (Perlu menelusuri asal nilai?) then ([ya])
    :Menelusuri asal nilai CPL;
  else ([tidak])
  endif
fork again
  |Dosen Wali|
  :Membaca capaian CPL mahasiswa bimbingan;
  if (Ada CPL di bawah ambang?) then ([ada])
    :Memberi saran akademik;
  else ([tidak ada])
  endif
fork again
  |Mahasiswa|
  :Melihat capaian CPL pribadi;
end fork
stop
@enduml
```

**AD-05**

```plantuml
@startuml 00-activity-AD05-cqi
' AD-05 Siklus CQI (SRS 5.6)
skinparam monochrome true
skinparam shadowing false
skinparam defaultFontName Arial
skinparam ArrowThickness 1.5
skinparam swimlaneWidth same
|GPM|
|Dosen Pengampu|
|Sistem|
|GPM|
start
:Membuka CPL yang belum mencapai target;
:Menelusuri penyebab gap;
:Mencatat temuan dan akar masalah;
repeat
  :Menetapkan PIC, tindakan, bukti, dan tenggat;
  |Sistem|
  :Mencatat CQI berstatus Open beserta tindakannya;
  |Dosen Pengampu|
  :Melaksanakan tindakan perbaikan;
  :Mengunggah bukti pelaksanaan;
  |Sistem|
  :Mengubah status tindakan menjadi Completed;
  :Mengukur ulang capaian pada periode berikutnya ⋔;
  |GPM|
  :Menilai efektivitas tindakan;
repeat while (Tindakan efektif dan bukti lengkap?) is ([belum]) not ([ya])
:Menutup CQI;
|Sistem|
:Mengubah status CQI menjadi Closed;
stop
@enduml
```

---

## Bagian 10 — Hasil pemeriksaan

| Butir | Hasil | Catatan |
|---|---|---|
| A. Setiap aksi punya sumber dan label | lolos | Diperiksa `cek_brief.py` |
| B. Setiap aksi di lajur peran yang melakukannya | lolos dengan catatan | Aktor N3, R10–R13, Q6–Q7, dan pemicu perhitungan masih asumsi (A-01, A-07, A-08, A-09) |
| C. Struktur UML (masuk/keluar tiap node, guard, keterjangkauan) | lolos | `cek_brief.py`: keenam diagram LOLOS |
| D. Tanpa langkah layar, validasi isian, atau nama teknis | lolos | — |
| E. Istilah dan status sama dengan use case, robustness, dan sequence | lolos | Belum aktif/aktif, usulan/Approved, Draft/Released |
| F. Aturan [I] tercatat sebagai asumsi; selisih tidak digambar | lolos | Bagian 7.1 dan 7.2 |

**Vonis: PASS WITH DOCUMENTED ASSUMPTIONS.** Dua belas asumsi di bagian 7.1 perlu dikonfirmasi ke Kaprodi atau pembimbing, terutama A-01 (siapa membuka kelas) dan A-08 (siapa memicu perhitungan).
