# Brief: activity diagram end-to-end proses bisnis pengukuran CPL (semua aktor, satu lembar)

Versi 2 · 23 November 2026 · menggantikan versi 1 (enam diagram terpisah, sekarang di `v1-enam-diagram/`).
Disusun dengan skill `activity-diagram-proses-bisnis` (`research-system/.claude/skills/`) dan mengikuti `../MASTER-CONTEXT-SEQUENCE.md` (v2).

**Untuk agen ilustrator:** hasil akhirnya **satu activity diagram end-to-end untuk semua aktor, dalam satu halaman PDF**. Ikuti bagian 5 (isi) dan bagian 8 (cara menggambar). Gambar acuan yang sudah sesuai brief ini ada di `acuan-activity-e2e.pdf` (juga `.png` dan `.svg`). Tiru tata letaknya.

Tabel node, alur, dan letak di brief ini dicetak otomatis dari `sumber/e2e_data.py`, berkas yang sama yang menghasilkan gambar acuan. Jadi tabel dan gambar acuan pasti cocok.

Jangan menambah, menghapus, mengganti nama, atau memindah lajur aksi, dan jangan mengubah guard. Kalau ada yang tidak jelas, kembalikan ke agen analisis.

---

## Bagian 1 — Identitas

| Butir | Isi |
|---|---|
| Jenis | **Satu** activity diagram proses bisnis **usulan** (*to-be*), end-to-end, dengan swimlane per peran |
| Peran (lajur) | Kaprodi · GPM · Sistem · Dosen Pengampu · Mahasiswa · Dosen Wali |
| Cakupan | Dari penyiapan kurikulum sampai siklus CQI, berulang setiap periode akademik |
| Hasil | `00-activity-e2e-proses-bisnis.pdf`: **satu halaman A1 lanskap (841 × 594 mm)**, vektor |
| Sumber utama | `obe-django/SRS_OBE_CPL.md` bagian 3, 5, 9, 10, 14; `00-penurunan-kebutuhan.md`; `02-spesifikasi-use-case.md`; master context bagian 5–7 |
| Pelengkap | `obe/services.py` (`verify_rps`, `release_score`, `calculate_class`, `close_cqi`), `obe/permissions.py`, basis data (dibaca `-readonly`) |

**Mengapa A1.** Diagram ini memuat 64 aksi. Di A1 lanskap dengan dua kolom, teks aksi tetap 8 pt. Di A3, teks yang sama hanya sekitar 4 pt dan tidak terbaca saat dicetak.

**Proses berjalan (*as-is*) tidak dibuat.** Belum ada data tentang cara workbook nilai diisi saat ini (pertanyaan terbuka 1).

## Bagian 2 — Dasar domain

### 2.1 Peran dan tanggung jawab

| Peran | Tanggung jawab bisnis | Keputusan | Sumber |
|---|---|---|---|
| Kaprodi | Menetapkan kurikulum, mata kuliah, CPL, bobot, ambang dan target; menyiapkan kelas | Kurikulum aktif, bobot disetujui, target | SRS 3 [B]; K-01..K-06 [B] |
| GPM | Memeriksa konsistensi OBE dan memantau mutu | RPS layak; hasil perlu CQI atau tidak; CQI efektif | SRS 3 [B] |
| Sistem | Memeriksa aturan, menghitung capaian, mengubah status | — | UC-09 [B] |
| Dosen Pengampu | Menyusun RPS, CPMK, asesmen, rubrik; menilai; melaksanakan tindakan CQI | Desain pembelajaran dan nilai kelasnya | SRS 3 [B]; UC-05..UC-08 [B] |
| Mahasiswa | Mengikuti pembelajaran dan melihat hasil pribadi | Tidak membuat keputusan agregat | SRS 3, 3.1 [B] |
| Dosen Wali | Memantau capaian mahasiswa bimbingan | Saran akademik untuk CPL rendah | SRS 3 [B] |

Kelima peran manusia sama dengan isi tabel `obe_role` (KAPRODI, GPM, DOSEN_PENGAMPU, DOSEN_WALI, MAHASISWA) [I].

### 2.2 Aturan yang menentukan bentuk alur

| ID | Aturan | Sumber | Terlihat di |
|---|---|---|---|
| R-03 | Kurikulum aktif tidak diubah; perubahan lewat versi baru | [B] [I] | Aktivasi (A12) paling akhir di tahap 1 |
| R-14 | Bobot diusulkan lalu disetujui | [B] [I] | A06 → A10 |
| R-15 | Bobot yang sudah disetujui tidak diubah | [I], perlu konfirmasi | Pemeriksaan GPM (A08) sebelum persetujuan |
| R-17 | Ambang dan target per CPL per periode | [B] [I] | A14 di awal setiap periode |
| PB-07 | Hanya nilai Released masuk perhitungan | SRS 2 [B] | Tahap 5 mulai setelah semua nilai dirilis |
| PB-08 | Hasil resmi disimpan sebagai snapshot | SRS 2 [B] | A47 |
| SRS 3.1 | Penyusun RPS bukan pengesah tunggal; penutup CQI bukan pelaksana | [B] | Catatan di A27 dan A55 |
| SRS 5.6 | CQI ditutup setelah pengukuran ulang pada periode berikutnya | [B] | D10–A57 dijalankan pada putaran periode berikutnya |

## Bagian 3 — Konvensi

Konvensi KA-1 sampai KA-10 di skill berlaku. Yang paling menentukan:

- **KA-3**: aksi Sistem hanya untuk memeriksa aturan bisnis, menghitung, atau mengubah status. Menyimpan isian biasa dan menampilkan data tidak digambar.
- **KA-7**: cabang yang selesai sendiri diakhiri flow final (⊗).
- **KA-9**: pemeriksaan isian, keunikan kode, login, dan hak akses tidak digambar.

Tambahan untuk diagram satu lembar:

| Kode | Konvensi |
|---|---|
| KA-11 | Diagram dibagi **dua kolom** di satu halaman. Kedua kolom punya enam lajur yang sama, dengan urutan yang sama. Sambungan antarkolom memakai **konektor** UML: lingkaran berhuruf. Konektor keluar dan masuk yang berhuruf sama adalah satu alur. |
| KA-12 | Tahap ditandai **pita mendatar**: garis putus-putus melintang kolom dan label tahap tegak di kolom "Tahap" paling kiri. Pita hanya penanda baca, bukan bagian semantik UML. |
| KA-13 | Pertanyaan keputusan ditulis miring (italic), dilipat bila panjang, dan diletakkan di sisi belah ketupat yang tidak dipakai alur. |

## Bagian 4 — Gambaran alur

| Tahap | Kolom | Ringkasan | Node |
|---|---|---|---|
| 1 Penyiapan kurikulum | kiri | Kaprodi membuat kurikulum; mata kuliah dan CPL disusun paralel; bobot diusulkan, diperiksa GPM, disetujui; kurikulum diaktifkan. Sekali per versi kurikulum. | S, A01–A13 |
| 2 Penyiapan periode | kiri | Awal setiap periode: ambang dan target, buka kelas, tugaskan pengampu, daftarkan mahasiswa | M02, A14–A17 |
| 3 Penyusunan dan verifikasi RPS | kiri | Dosen menyusun RPS, CPMK, asesmen, rubrik; Sistem memeriksa kelengkapan; GPM memverifikasi atau mengembalikan | A18–A32 |
| 4 Pembelajaran dan penilaian | kanan | Perkuliahan (dosen dan mahasiswa paralel); tiap asesmen: dikerjakan, dinilai, dikoreksi, dirilis | A33–A42 |
| 5 Pengukuran capaian | kanan | Sistem menghitung CPMK → CPL mata kuliah → CPL mahasiswa, membandingkan dengan ambang, menyimpan snapshot | A43–A47 |
| 6 Pembacaan capaian | kanan | Kaprodi, Dosen Wali, dan Mahasiswa membaca hasil secara paralel | A48–A53 |
| 7 Evaluasi dan CQI | kanan | GPM menilai CQI yang masih terbuka, lalu membuka CQI untuk CPL di bawah target; Dosen melaksanakan tindakan; kembali ke periode berikutnya lewat konektor B | A54–A64, D13, E |

---

## Bagian 5 — Isi diagram

### AD-E2E Proses bisnis end-to-end pengukuran CPL

| ID | Partisi | Jenis | Label | Sumber |
|---|---|---|---|---|
| S | Kaprodi | awal | — | — |
| A01 | Kaprodi | aksi | Membuat kurikulum berversi | K-01; UC-01 langkah 1; R-01 [B] |
| A02 | Sistem | aksi | Menyimpan kurikulum berstatus belum aktif | UC-01 langkah 2 [B] |
| F1 | Kaprodi | fork | — | UC-01 mendahului UC-02 dan UC-03 [B] |
| A03 | Kaprodi | aksi | Mendaftarkan mata kuliah beserta SKS | K-02; UC-02 langkah 1; R-05, R-07 [B] |
| A05 | Kaprodi | aksi | Merumuskan CPL kurikulum | K-04; UC-03; R-09 [B] |
| A04 | Kaprodi | aksi | Menempatkan mata kuliah pada kurikulum dan semester | K-03; UC-02 langkah 2; R-08 [B] |
| J1 | Kaprodi | join | — | UC-02 dan UC-03 mendahului UC-04 [B] |
| M01 | Kaprodi | merge | — | — |
| A06 | Kaprodi | aksi | Mengusulkan bobot kontribusi mata kuliah terhadap CPL | K-05; UC-04 langkah 1–2; R-11 [B] |
| A07 | Sistem | aksi | Menyimpan pemetaan berstatus usulan | UC-04 langkah 3; R-14 [B] |
| A08 | GPM | aksi | Memeriksa kecukupan mata kuliah pengukur tiap CPL | SRS 5.1 langkah 6 [B]; urutan A-02 |
| D01 | GPM | keputusan | Setiap CPL cukup terukur? | SRS 5.1 langkah 6 [B] |
| A09 | GPM | aksi | Menyampaikan CPL yang belum cukup terukur | SRS 5.1 langkah 6 [B]; A-02 |
| A10 | Kaprodi | aksi | Menyetujui bobot kontribusi | K-05; UC-04 langkah 4; R-14 [B] |
| A11 | Sistem | aksi | Mengubah status pemetaan menjadi Approved | UC-04 langkah 4 [B] |
| A12 | Kaprodi | aksi | Mengaktifkan kurikulum | K-01; UC-01 langkah 3; SRS 5.1 langkah 7 [B]; A-03 |
| A13 | Sistem | aksi | Mengubah status kurikulum menjadi aktif | UC-01 langkah 3; R-03 [B] |
| M02 | Kaprodi | merge | — | awal tiap periode akademik |
| A14 | Kaprodi | aksi | Menetapkan ambang dan target CPL periode | K-06, draf UC-12; R-16, R-17 [B]; A-04 |
| A15 | Kaprodi | aksi | Membuka kelas untuk angkatan dan periode | 00-penurunan kebutuhan 5 [B]; aktor A-01 |
| A16 | Kaprodi | aksi | Menugaskan dosen pengampu ke kelas | 00-penurunan bagian 6; SRS 5.2 langkah 1 [B]; aktor A-01 |
| A17 | Kaprodi | aksi | Mendaftarkan mahasiswa ke kelas | 00-penurunan kebutuhan 6 [B]; aktor A-01 |
| A18 | Dosen Pengampu | aksi | Membuka kelas yang ditugaskan | SRS 5.2 langkah 1 [B] |
| A19 | Dosen Pengampu | aksi | Menyusun RPS dan rencana pertemuan | UC-05 langkah 1; SRS 5.2 langkah 6 [B]; A-11 |
| A20 | Dosen Pengampu | aksi | Merumuskan CPMK beserta level Bloom | UC-05 langkah 2; SRS 5.2 langkah 3 [B] |
| A21 | Dosen Pengampu | aksi | Memetakan CPMK ke CPL yang disetujui beserta bobotnya | UC-05 langkah 3; SRS 5.2 langkah 2 dan 4 [B] |
| A22 | Dosen Pengampu | aksi | Menyusun asesmen dan bobotnya terhadap CPMK | UC-06 langkah 1–2; SRS 5.2 langkah 7 [B]; A-12 |
| D02 | Dosen Pengampu | keputusan | Asesmen memerlukan rubrik? | UC-06 langkah 3; SRS 9 butir 8 [B] |
| A23 | Dosen Pengampu | aksi | Menyusun rubrik asesmen | UC-06 langkah 3 [B]; A-10 |
| M03 | Dosen Pengampu | merge | — | — |
| M04 | Dosen Pengampu | merge | — | titik pengajuan ulang |
| A24 | Dosen Pengampu | aksi | Mengajukan RPS | SRS 5.2 langkah 9 [B] |
| A25 | Sistem | aksi | Memeriksa kelengkapan RPS | SRS 5.2 langkah 8, bagian 9 [B]; A-06 |
| D03 | Sistem | keputusan | RPS lengkap? | SRS 5.2 langkah 8 [B] |
| A26 | Sistem | aksi | Mengubah status RPS menjadi Submitted | SRS 5.2 langkah 9 [B]; nama status [I] |
| A27 | GPM | aksi | Memeriksa konsistensi OBE pada RPS | SRS 3, 5.2 langkah 9 [B]; A-07 |
| D04 | GPM | keputusan | RPS layak? | SRS 3 (keputusan GPM) [B] |
| A31 | GPM | aksi | Memverifikasi RPS | SRS 5.2 langkah 9 [B] |
| A28 | GPM | aksi | Mengembalikan RPS dengan catatan revisi | SRS 5.2 langkah 9 [B] |
| A29 | Sistem | aksi | Mengembalikan status RPS menjadi Draft | A-05 [I] |
| M05 | Dosen Pengampu | merge | — | — |
| A30 | Dosen Pengampu | aksi | Merevisi RPS | SRS 5.2 langkah 9 [B] |
| A32 | Sistem | aksi | Mengubah status RPS menjadi Verified | SRS 9 butir 10 [B]; pencatat verifikator [I] |
| F2 | Dosen Pengampu | fork | — | SRS 3 (Mahasiswa mengikuti pembelajaran) [B] |
| A33 | Dosen Pengampu | aksi | Melaksanakan perkuliahan sesuai RPS | SRS 5.3 langkah 1 [B] |
| A34 | Mahasiswa | aksi | Mengikuti perkuliahan | SRS 3 (Mahasiswa) [B] |
| J2 | Dosen Pengampu | join | — | — |
| M06 | Dosen Pengampu | merge | — | awal tiap asesmen |
| A35 | Dosen Pengampu | aksi | Memberikan asesmen | SRS 5.3 langkah 1 [B] |
| A36 | Mahasiswa | aksi | Mengerjakan asesmen | SRS 3 (Mahasiswa) [B] |
| M07 | Dosen Pengampu | merge | — | kembali bila syarat rilis tidak terpenuhi |
| M08 | Dosen Pengampu | merge | — | kembali bila nilai perlu dikoreksi |
| A37 | Dosen Pengampu | aksi | Memasukkan skor mentah dan skor rubrik | UC-07 langkah 1; SRS 5.3 langkah 2 [B] |
| A38 | Sistem | aksi | Menyimpan nilai berstatus Draft | UC-07 langkah 2 [B] |
| A39 | Dosen Pengampu | aksi | Memeriksa nilai Draft | SRS 5.3 langkah 4 [B] |
| D05 | Dosen Pengampu | keputusan | Nilai sudah benar? | SRS 5.3 langkah 4–5 [B] |
| A40 | Dosen Pengampu | aksi | Merilis nilai | UC-08 langkah 1 [B] |
| A41 | Sistem | aksi | Memeriksa syarat rilis | UC-08 langkah 2 [B]; syarat RPS Verified [I] |
| D06 | Sistem | keputusan | Syarat rilis terpenuhi? | UC-08 alur alternatif [B] |
| A42 | Sistem | aksi | Mengubah status nilai menjadi Released | UC-08 langkah 3–4; PB-07 [B] |
| D07 | Dosen Pengampu | keputusan | Masih ada asesmen? | SRS 5.3 [B] |
| A43 | Sistem | aksi | Menghitung nilai CPMK dari nilai asesmen | UC-09 langkah 2; SRS 6.1 [B]; pemicu A-08 |
| A44 | Sistem | aksi | Menghitung nilai CPL tiap mata kuliah | UC-09 langkah 3; SRS 6.2 [B] |
| A45 | Sistem | aksi | Menghitung nilai CPL mahasiswa dari poin dan paket | SRS 6.3–6.4 [B]; anggaran 144 poin [P] |
| A46 | Sistem | aksi | Membandingkan nilai dengan ambang dan menghitung cakupan | SRS 5.4 langkah 6–7, 6.6 [B] |
| A47 | Sistem | aksi | Menyimpan snapshot beserta jejak sumbernya | UC-09 langkah 4–5; PB-08 [B] |
| F3 | Sistem | fork | — | — |
| A48 | Kaprodi | aksi | Memilih angkatan dan konteks analisis | UC-10 langkah 1–2 [B] |
| A49 | Kaprodi | aksi | Membaca nilai, cakupan, dan capaian kohort | UC-10 langkah 3; SRS 8.1 [B] |
| D08 | Kaprodi | keputusan | Perlu menelusuri asal nilai? | UC-11 [B] |
| A50 | Kaprodi | aksi | Menelusuri asal nilai CPL | UC-11 [B] |
| M09 | Kaprodi | merge | — | — |
| A51 | Dosen Wali | aksi | Membaca capaian CPL mahasiswa bimbingan | 00-penurunan kebutuhan 12; SRS 3 [B] |
| D09 | Dosen Wali | keputusan | Ada CPL di bawah ambang? | SRS 3 (keputusan Dosen Wali) [B] |
| A52 | Dosen Wali | aksi | Memberi saran akademik | SRS 3 [B] |
| M10 | Dosen Wali | merge | — | — |
| FF1 | Dosen Wali | akhir alur | — | — |
| A53 | Mahasiswa | aksi | Melihat capaian CPL pribadi | 00-penurunan kebutuhan 12; SRS 3.1 [B] |
| FF2 | Mahasiswa | akhir alur | — | — |
| A54 | GPM | aksi | Menilai capaian CPL terhadap target | SRS 3 (keputusan GPM), 5.6 langkah 1 [B] |
| D10 | GPM | keputusan | Ada CQI berstatus Open? | SRS 5.6 langkah 6–7 [B] |
| A55 | GPM | aksi | Menilai efektivitas tindakan CQI | SRS 5.6 langkah 7; SRS 3.1 [B] |
| D11 | GPM | keputusan | Tindakan efektif dan bukti lengkap? | SRS 5.6 langkah 8 [B] |
| A56 | GPM | aksi | Menutup CQI | SRS 5.6 langkah 8 [B] |
| A57 | Sistem | aksi | Mengubah status CQI menjadi Closed | [I]; jejak audit |
| M11 | GPM | merge | — | — |
| D12 | GPM | keputusan | Ada CPL di bawah target? | SRS 5.6 langkah 1 [B] |
| A58 | GPM | aksi | Menelusuri penyebab gap | SRS 5.6 langkah 2 [B] |
| A59 | GPM | aksi | Mencatat temuan dan akar masalah | SRS 5.6 langkah 3 [B] |
| A60 | GPM | aksi | Menetapkan PIC, tindakan, bukti, dan tenggat | SRS 5.6 langkah 4 [B] |
| A61 | Sistem | aksi | Mencatat CQI berstatus Open beserta tindakannya | SRS 5.6 langkah 4 [B]; nama status [I] |
| A62 | Dosen Pengampu | aksi | Melaksanakan tindakan perbaikan | SRS 5.6 langkah 5 [B]; PIC A-09 |
| A63 | Dosen Pengampu | aksi | Mengunggah bukti pelaksanaan | SRS 5.6 langkah 5 [B] |
| A64 | Sistem | aksi | Mengubah status tindakan menjadi Completed | [I] |
| M12 | GPM | merge | — | — |
| D13 | Kaprodi | keputusan | Ada periode akademik berikutnya? | SRS 5.6 langkah 6 [B] |
| E | Kaprodi | akhir | — | — |

**Alur.** Alur yang menyeberang kolom ditulis sebagai satu alur: A32 → F2 lewat konektor A, dan D13 → M02 [ya] lewat konektor B.

| # | Dari | Ke | Guard |
|---|---|---|---|
| 1 | S | A01 | — |
| 2 | A01 | A02 | — |
| 3 | A02 | F1 | — |
| 4 | F1 | A03 | — |
| 5 | F1 | A05 | — |
| 6 | A03 | A04 | — |
| 7 | A05 | J1 | — |
| 8 | A04 | J1 | — |
| 9 | J1 | M01 | — |
| 10 | M01 | A06 | — |
| 11 | A06 | A07 | — |
| 12 | A07 | A08 | — |
| 13 | A08 | D01 | — |
| 14 | D01 | A09 | [belum] |
| 15 | D01 | A10 | [cukup] |
| 16 | A09 | M01 | — |
| 17 | A10 | A11 | — |
| 18 | A11 | A12 | — |
| 19 | A12 | A13 | — |
| 20 | A13 | M02 | — |
| 21 | M02 | A14 | — |
| 22 | A14 | A15 | — |
| 23 | A15 | A16 | — |
| 24 | A16 | A17 | — |
| 25 | A17 | A18 | — |
| 26 | A18 | A19 | — |
| 27 | A19 | A20 | — |
| 28 | A20 | A21 | — |
| 29 | A21 | A22 | — |
| 30 | A22 | D02 | — |
| 31 | D02 | A23 | [perlu] |
| 32 | D02 | M03 | [tidak perlu] |
| 33 | A23 | M03 | — |
| 34 | M03 | M04 | — |
| 35 | M04 | A24 | — |
| 36 | A24 | A25 | — |
| 37 | A25 | D03 | — |
| 38 | D03 | A26 | [lengkap] |
| 39 | D03 | M05 | [belum lengkap] |
| 40 | A26 | A27 | — |
| 41 | A27 | D04 | — |
| 42 | D04 | A31 | [layak] |
| 43 | D04 | A28 | [perlu revisi] |
| 44 | A31 | A32 | — |
| 45 | A28 | A29 | — |
| 46 | A29 | M05 | — |
| 47 | M05 | A30 | — |
| 48 | A30 | M04 | — |
| 49 | A32 | F2 | — |
| 50 | F2 | A33 | — |
| 51 | F2 | A34 | — |
| 52 | A33 | J2 | — |
| 53 | A34 | J2 | — |
| 54 | J2 | M06 | — |
| 55 | M06 | A35 | — |
| 56 | A35 | A36 | — |
| 57 | A36 | M07 | — |
| 58 | M07 | M08 | — |
| 59 | M08 | A37 | — |
| 60 | A37 | A38 | — |
| 61 | A38 | A39 | — |
| 62 | A39 | D05 | — |
| 63 | D05 | M08 | [perlu koreksi] |
| 64 | D05 | A40 | [sudah benar] |
| 65 | A40 | A41 | — |
| 66 | A41 | D06 | — |
| 67 | D06 | M07 | [tidak terpenuhi] |
| 68 | D06 | A42 | [terpenuhi] |
| 69 | A42 | D07 | — |
| 70 | D07 | M06 | [ya] |
| 71 | D07 | A43 | [tidak] |
| 72 | A43 | A44 | — |
| 73 | A44 | A45 | — |
| 74 | A45 | A46 | — |
| 75 | A46 | A47 | — |
| 76 | A47 | F3 | — |
| 77 | F3 | A48 | — |
| 78 | F3 | A51 | — |
| 79 | F3 | A53 | — |
| 80 | A48 | A49 | — |
| 81 | A49 | D08 | — |
| 82 | D08 | A50 | [ya] |
| 83 | D08 | M09 | [tidak] |
| 84 | A50 | M09 | — |
| 85 | M09 | A54 | — |
| 86 | A51 | D09 | — |
| 87 | D09 | A52 | [ada] |
| 88 | D09 | M10 | [tidak ada] |
| 89 | A52 | M10 | — |
| 90 | M10 | FF1 | — |
| 91 | A53 | FF2 | — |
| 92 | A54 | D10 | — |
| 93 | D10 | A55 | [ada] |
| 94 | D10 | M11 | [tidak ada] |
| 95 | A55 | D11 | — |
| 96 | D11 | A56 | [ya] |
| 97 | D11 | M11 | [belum] |
| 98 | A56 | A57 | — |
| 99 | A57 | M11 | — |
| 100 | M11 | D12 | — |
| 101 | D12 | A58 | [ada] |
| 102 | D12 | M12 | [tidak ada] |
| 103 | A58 | A59 | — |
| 104 | A59 | A60 | — |
| 105 | A60 | A61 | — |
| 106 | A61 | A62 | — |
| 107 | A62 | A63 | — |
| 108 | A63 | A64 | — |
| 109 | A64 | M12 | — |
| 110 | M12 | D13 | — |
| 111 | D13 | M02 | [ya] |
| 112 | D13 | E | [tidak] |

**Catatan yang digambar** (kotak catatan bersudut lipat, garis putus-putus ke node):

| Ke node | Teks catatan | Dasar |
|---|---|---|
| A18 | Digambar untuk satu kelas; berlaku untuk setiap kelas. | Penyederhanaan diagram |
| A27 | Pemeriksa bukan penyusun RPS. | SRS 3.1 [B]; `rps_check_0` [I] |
| A42 | Waktu rilis, penilai, dan jejak audit dicatat. | UC-08 langkah 3–4 [B] |
| A47 | Status perhitungan Completed. | UC-09 langkah 5 [B] |
| A49 | Nilai dan cakupan ditampilkan terpisah. | UC-10 aturan [B] |
| A53 | Hanya data diri sendiri. | SRS 3.1 [B] |
| A52 | Dilakukan di luar sistem. | SRS 3 [B] |
| A55 | Penilai bukan PIC; memakai hasil pengukuran periode ini. | SRS 3.1, 5.6 langkah 6–7 [B] |

**Cara membaca putaran.** Tahap 1 dijalankan sekali. Tahap 2 sampai 7 berulang setiap periode akademik (D13 [ya] → konektor B → M02). Pada putaran pertama, D10 "Ada CQI berstatus Open?" menjawab [tidak ada]. CQI yang dibuka di tahap 7 dinilai efektivitasnya pada putaran berikutnya, setelah capaian diukur ulang. Itulah urutan SRS 5.6 langkah 6–8.

---

## Bagian 6 — Keterlacakan

| Kebutuhan / use case | Node |
|---|---|
| K-01 Mengelola kurikulum (UC-01) | A01, A02, A12, A13 |
| K-02 Mendaftarkan mata kuliah (UC-02 langkah 1) | A03 |
| K-03 Memetakan mata kuliah ke kurikulum (UC-02 langkah 2) | A04 |
| K-04 Membuat CPL (UC-03) | A05 |
| K-05 Menetapkan bobot kontribusi (UC-04) | A06, A07, A10, A11 (diperiksa GPM: A08, D01, A09) |
| K-06 Menetapkan ambang dan target (draf UC-12) | A14 |
| Kebutuhan 5–6: buka kelas, daftarkan mahasiswa | A15, A16, A17 |
| UC-05 Susun CPMK dan petakan ke CPL | A19, A20, A21 |
| UC-06 Kelola asesmen dan petakan ke CPMK | A22, D02, A23 |
| Verifikasi RPS oleh GPM (di luar lingkup inti UC) | A24–A32, D03, D04 |
| UC-07 Input nilai (Draft) | A37, A38 |
| UC-08 Rilis nilai | A40, A41, D06, A42 |
| Mahasiswa mengikuti pembelajaran | A34, A36 |
| UC-09 Hitung capaian dan simpan snapshot | A43–A47 |
| UC-10 Lihat capaian CPL | A48, A49 |
| UC-11 Telusuri asal nilai CPL | D08, A50 |
| Kebutuhan 12: Dosen Wali dan Mahasiswa melihat nilai CPL | A51, A53 (saran: A52) |
| CQI (di luar lingkup inti UC) | A54–A64, D10–D12 |

Semua UC-01 sampai UC-11 dan K-01 sampai K-06 muncul paling sedikit sekali.

**Pembanding dari basis data `obe-django`** (dibaca `-readonly`, 23 November 2026): RPS 69 Verified, 5 Draft; nilai 1.819 Released, 50 Draft; 64 perhitungan Completed; CQI 237 Open, 2 Closed, semua pemiliknya Dosen Pengampu. Status di diagram memang dipakai.

## Bagian 7 — Asumsi, selisih, dan pertanyaan terbuka

### 7.1 Asumsi

| ID | Asumsi | Alasan | Node |
|---|---|---|---|
| A-01 | Kaprodi membuka kelas, menugaskan pengampu, dan mendaftarkan mahasiswa | `00-penurunan` bagian 7 temuan 1; SRS 3 dan 4.1 menyebut Admin Akademik | A15–A17 |
| A-02 | GPM memeriksa kecukupan pemetaan sebelum Kaprodi menyetujui bobot | Urutan tidak tertulis; bobot yang sudah disetujui tidak bisa diubah (R-15) | A08, D01, A09 |
| A-03 | Kurikulum diaktifkan setelah pemetaan disetujui | SRS 5.1 langkah 7; R-03; menutup celah S-06 | A12 |
| A-04 | Ambang dan target ditetapkan setiap periode, sebelum RPS disusun | R-17 | A14 |
| A-05 | RPS yang dikembalikan kembali berstatus Draft | Implementasi tidak punya status "dikembalikan" | A29 |
| A-06 | Kelengkapan RPS diperiksa saat diajukan | SRS 5.2 langkah 8 mendahului langkah 9; implementasi memeriksa saat verifikasi | A25 |
| A-07 | Verifikator RPS adalah GPM | `verify_rps` hanya untuk GPM [I]; SRS 5.2 menyebut "GPM/Kaprodi" | A27–A31 |
| A-08 | Perhitungan dimulai setelah semua asesmen kelas dirilis | UC-09 tanpa pemicu tertulis; implementasi mengizinkan Kaprodi, GPM, Dosen Pengampu [I] | D07 → A43 |
| A-09 | PIC tindakan CQI adalah Dosen Pengampu | Data: semua 239 CQI dimiliki Dosen Pengampu [I] | A62, A63 |
| A-10 | Rubrik hanya untuk asesmen yang membutuhkannya | UC-06 langkah 3, SRS 9 butir 8; implementasi mewajibkan rubrik untuk semua | D02, A23 |
| A-11 | Rencana pertemuan berisi 16 pertemuan | Hanya di `verify_rps` [I] | A19 |
| A-12 | Total bobot asesmen sama dengan 1 | Implementasi [I]; SRS: "sesuai kebijakan prodi" | A22 |
| A-13 | Efektivitas CQI dinilai di awal tahap 7 putaran berikutnya | SRS 5.6 langkah 6–7: pengukuran ulang dulu, baru dinilai | D10–A57 |

### 7.2 Selisih implementasi (tidak digambar sebagai rancangan)

| ID | Perilaku `obe-django` | Sikap rancangan |
|---|---|---|
| S-AD-1 | Tidak ada form tulis untuk peran mana pun; semua lewat Django Admin superuser (S-01) | Setiap peran melakukan aksinya sendiri |
| S-AD-2 | Kelengkapan RPS baru diperiksa saat verifikasi | Diperiksa saat diajukan (A-06) |
| S-AD-3 | Rubrik Published wajib untuk setiap asesmen | Rubrik bila perlu (A-10) |
| S-AD-4 | RPS tanpa status "dikembalikan" dan tanpa catatan revisi | Catatan revisi ada di A28 |
| S-AD-5 | Pemeriksaan kecukupan pemetaan oleh GPM tidak tercatat | Digambar sebagai A08 |
| S-AD-6 | Persetujuan bobot tidak punya perintah sendiri (S-07) | Menyetujui adalah aksi tersendiri (A10) |

### 7.3 Pertanyaan terbuka

1. Apakah pembimbing juga meminta **proses berjalan** (*as-is*)? Kalau ya, perlu keterangan siapa yang mengisi workbook nilai saat ini dan siapa yang membacanya.
2. Siapa yang membuka kelas dan mendaftarkan mahasiswa: Kaprodi atau Admin Akademik (A-01)? Bila Admin Akademik, tambahkan lajur ketujuh dan pindahkan A15–A17 ke sana.
3. Siapa yang memicu perhitungan capaian (A-08)?
4. Apakah K-01 memuat aktivasi kurikulum? Kalau tidak, hapus A12 dan A13, lalu sambungkan A11 langsung ke M02.
5. Apakah Kaprodi ikut memverifikasi RPS (A-07) atau berperan di CQI?
6. Bila diagram harus dicetak A3 di buku skripsi, apakah boleh dipecah menjadi dua halaman, yaitu kolom kiri dan kolom kanan dengan konektor yang sama?

### 7.4 Di luar diagram

| Hal | Alasan |
|---|---|
| Profil Lulusan (SRS 5.1 langkah 2–3) | Tidak ada di K-01..K-06 dan tidak memengaruhi angka capaian |
| Sub-CPMK dan rincian pertemuan | `00-penurunan` bagian 6; cukup terwakili di A19 |
| Rekomendasi AI, impor workbook, ekspor laporan | Pelengkap atau jalur data lain |
| Login dan hak akses | KA-9 |
| Pimpinan/Reviewer, Admin Akademik | Tidak punya peran di sistem (`obe_role`) |

---

## Bagian 8 — Instruksi penggambaran

### 8.1 Hasil yang diminta

| Butir | Isi |
|---|---|
| Berkas | `obe-django/docs/iconix/00-activity-e2e-proses-bisnis.pdf`, beserta berkas sumber alat gambar dengan nama yang sama |
| Halaman | **Tepat satu halaman**, A1 lanskap 841 × 594 mm, vektor (bukan gambar raster) |
| Gaya | Hitam putih, tanpa warna dan bayangan, Arial/Helvetica |

### 8.2 Tata letak halaman

| Bagian | Ukuran |
|---|---|
| Margin | 10 mm di keempat sisi |
| Judul | Baris atas setinggi 8 mm. Kiri: "Activity diagram proses bisnis pengukuran CPL (usulan) — end-to-end, semua aktor", tebal 12 pt. Kanan: keterangan konektor, 7 pt. |
| Kolom halaman | Dua kolom, masing-masing 405,5 mm lebar, jarak antarkolom 10 mm, tinggi 566 mm |
| Kepala lajur | Tinggi 9 mm, nama peran tebal 10 pt. Sel paling kiri berisi "Tahap". |
| Kolom "Tahap" | Lebar 10 mm di kiri setiap kolom halaman; label tahap tegak (dibaca dari bawah ke atas), tebal 9 pt |
| Lajur | Enam lajur sama lebar (65,9 mm), urutan kiri ke kanan: **Kaprodi · GPM · Sistem · Dosen Pengampu · Mahasiswa · Dosen Wali**, sama di kedua kolom |
| Baris | Kolom kiri dibagi 33 baris (16,9 mm per baris); kolom kanan 41 baris (13,6 mm per baris). Baris 0 di atas. |
| Pita tahap | Kolom kiri: tahap 1 = baris 0–11, tahap 2 = 12–16, tahap 3 = 17–32. Kolom kanan: tahap 4 = 0–14, tahap 5 = 15–20, tahap 6 = 21–25, tahap 7 = 26–40. |

### 8.3 Notasi

| Elemen | Bentuk |
|---|---|
| Awal | Lingkaran hitam penuh, diameter 4,6 mm |
| Akhir | Lingkaran hitam di dalam cincin, diameter 5,6 mm |
| Akhir alur | Lingkaran dengan tanda X, diameter 5 mm |
| Aksi | Persegi panjang bersudut bulat (radius 2 mm), garis 0,4 mm, teks 8 pt di tengah, dilipat bila perlu |
| Keputusan dan merge | Belah ketupat, diagonal 6,6 mm |
| Fork dan join | Batang hitam, tebal 1,6 mm |
| Konektor | Lingkaran diameter 6 mm berisi huruf tebal (A atau B) |
| Alur | Garis utuh 0,35 mm, siku-siku, kepala panah terbuka 2,2 mm |
| Guard | `[ … ]` 7 pt di dekat pangkal alur |
| Pertanyaan keputusan | Miring 7 pt, di sisi belah ketupat yang kosong (KA-13) |
| Catatan | Kotak bersudut lipat, teks 7 pt, garis putus-putus ke node |
| Pita tahap | Garis putus-putus 0,3 mm melintang kolom |

### 8.4 Letak setiap node

"Posisi dalam lajur" diukur dari tengah lajur, dalam pecahan lebar lajur. Contoh: "kiri 0.23, lebar 0.46" berarti pusat kotak 0,23 × 65,9 mm di kiri tengah lajur, dan lebar kotak 0,46 × 65,9 mm. Aksi tanpa keterangan lebar memakai lebar 0.86.

| ID | Kolom | Baris | Lajur | Posisi dalam lajur |
|---|---|---|---|---|
| S | kiri | 0 | Kaprodi | tengah |
| A01 | kiri | 1 | Kaprodi | tengah, lebar 0.86 |
| A02 | kiri | 1 | Sistem | tengah, lebar 0.86 |
| F1 | kiri | 2 | Kaprodi | batang dari Kaprodi -0.44 sampai Kaprodi +0.44 |
| A03 | kiri | 3 | Kaprodi | kiri 0.23, lebar 0.46 |
| A05 | kiri | 3 | Kaprodi | kanan 0.25, lebar 0.44 |
| A04 | kiri | 4 | Kaprodi | kiri 0.23, lebar 0.46 |
| J1 | kiri | 5 | Kaprodi | batang dari Kaprodi -0.44 sampai Kaprodi +0.44 |
| M01 | kiri | 6 | Kaprodi | tengah |
| A06 | kiri | 7 | Kaprodi | tengah, lebar 0.86 |
| A07 | kiri | 7 | Sistem | tengah, lebar 0.86 |
| A08 | kiri | 8 | GPM | kanan 0.20, lebar 0.56 |
| D01 | kiri | 9 | GPM | kanan 0.20 |
| A09 | kiri | 9 | GPM | kiri 0.27, lebar 0.42 |
| A10 | kiri | 10 | Kaprodi | tengah, lebar 0.86 |
| A11 | kiri | 10 | Sistem | tengah, lebar 0.86 |
| A12 | kiri | 11 | Kaprodi | tengah, lebar 0.86 |
| A13 | kiri | 11 | Sistem | tengah, lebar 0.86 |
| M02 | kiri | 12 | Kaprodi | tengah |
| CBi | kiri | 12 | Kaprodi | kiri 0.36 |
| A14 | kiri | 13 | Kaprodi | tengah, lebar 0.86 |
| A15 | kiri | 14 | Kaprodi | tengah, lebar 0.86 |
| A16 | kiri | 15 | Kaprodi | tengah, lebar 0.86 |
| A17 | kiri | 16 | Kaprodi | tengah, lebar 0.86 |
| A18 | kiri | 17 | Dosen Pengampu | tengah, lebar 0.86 |
| A19 | kiri | 18 | Dosen Pengampu | tengah, lebar 0.86 |
| A20 | kiri | 19 | Dosen Pengampu | tengah, lebar 0.86 |
| A21 | kiri | 20 | Dosen Pengampu | tengah, lebar 0.86 |
| A22 | kiri | 21 | Dosen Pengampu | kiri 0.15, lebar 0.64 |
| D02 | kiri | 22 | Dosen Pengampu | kiri 0.15 |
| A23 | kiri | 22 | Dosen Pengampu | kanan 0.27, lebar 0.42 |
| M03 | kiri | 23 | Dosen Pengampu | kiri 0.15 |
| M04 | kiri | 24 | Dosen Pengampu | kiri 0.15 |
| A24 | kiri | 25 | Dosen Pengampu | kiri 0.15, lebar 0.60 |
| A25 | kiri | 25 | Sistem | tengah, lebar 0.86 |
| D03 | kiri | 26 | Sistem | tengah |
| A26 | kiri | 27 | Sistem | tengah, lebar 0.86 |
| A27 | kiri | 27 | GPM | tengah, lebar 0.86 |
| D04 | kiri | 28 | GPM | tengah |
| A31 | kiri | 29 | GPM | kiri 0.25, lebar 0.46 |
| A28 | kiri | 29 | GPM | kanan 0.25, lebar 0.46 |
| A29 | kiri | 30 | Sistem | tengah, lebar 0.86 |
| M05 | kiri | 30 | Dosen Pengampu | kanan 0.30 |
| A30 | kiri | 31 | Dosen Pengampu | kanan 0.30, lebar 0.30 |
| A32 | kiri | 31 | Sistem | tengah, lebar 0.86 |
| CAo | kiri | 32 | Sistem | tengah |
| CAi | kanan | 0 | Dosen Pengampu | tengah |
| F2 | kanan | 1 | Dosen Pengampu | batang dari Dosen Pengampu -0.35 sampai Mahasiswa +0.35 |
| A33 | kanan | 2 | Dosen Pengampu | tengah, lebar 0.86 |
| A34 | kanan | 2 | Mahasiswa | tengah, lebar 0.86 |
| J2 | kanan | 3 | Dosen Pengampu | batang dari Dosen Pengampu -0.35 sampai Mahasiswa +0.35 |
| M06 | kanan | 4 | Dosen Pengampu | tengah |
| A35 | kanan | 5 | Dosen Pengampu | tengah, lebar 0.86 |
| A36 | kanan | 5 | Mahasiswa | tengah, lebar 0.86 |
| M07 | kanan | 6 | Dosen Pengampu | tengah |
| M08 | kanan | 7 | Dosen Pengampu | tengah |
| A37 | kanan | 8 | Dosen Pengampu | tengah, lebar 0.86 |
| A38 | kanan | 8 | Sistem | tengah, lebar 0.86 |
| A39 | kanan | 9 | Dosen Pengampu | tengah, lebar 0.86 |
| D05 | kanan | 10 | Dosen Pengampu | tengah |
| A40 | kanan | 11 | Dosen Pengampu | tengah, lebar 0.86 |
| A41 | kanan | 11 | Sistem | tengah, lebar 0.86 |
| D06 | kanan | 12 | Sistem | tengah |
| A42 | kanan | 13 | Sistem | tengah, lebar 0.86 |
| D07 | kanan | 14 | Dosen Pengampu | tengah |
| A43 | kanan | 15 | Sistem | tengah, lebar 0.86 |
| A44 | kanan | 16 | Sistem | tengah, lebar 0.86 |
| A45 | kanan | 17 | Sistem | tengah, lebar 0.86 |
| A46 | kanan | 18 | Sistem | tengah, lebar 0.86 |
| A47 | kanan | 19 | Sistem | tengah, lebar 0.86 |
| F3 | kanan | 20 | Sistem | batang dari Kaprodi -0.20 sampai Dosen Wali +0.20 |
| A48 | kanan | 21 | Kaprodi | tengah, lebar 0.86 |
| A49 | kanan | 22 | Kaprodi | tengah, lebar 0.86 |
| D08 | kanan | 23 | Kaprodi | tengah |
| A50 | kanan | 24 | Kaprodi | tengah, lebar 0.86 |
| M09 | kanan | 25 | Kaprodi | tengah |
| A51 | kanan | 21 | Dosen Wali | tengah, lebar 0.86 |
| D09 | kanan | 22 | Dosen Wali | tengah |
| A52 | kanan | 23 | Dosen Wali | tengah, lebar 0.86 |
| M10 | kanan | 24 | Dosen Wali | tengah |
| FF1 | kanan | 25 | Dosen Wali | tengah |
| A53 | kanan | 21 | Mahasiswa | tengah, lebar 0.86 |
| FF2 | kanan | 22 | Mahasiswa | tengah |
| A54 | kanan | 26 | GPM | tengah, lebar 0.86 |
| D10 | kanan | 27 | GPM | tengah |
| A55 | kanan | 28 | GPM | tengah, lebar 0.86 |
| D11 | kanan | 29 | GPM | tengah |
| A56 | kanan | 30 | GPM | kanan 0.27, lebar 0.42 |
| A57 | kanan | 30 | Sistem | tengah, lebar 0.86 |
| M11 | kanan | 31 | GPM | tengah |
| D12 | kanan | 32 | GPM | tengah |
| A58 | kanan | 33 | GPM | tengah, lebar 0.86 |
| A59 | kanan | 34 | GPM | tengah, lebar 0.86 |
| A60 | kanan | 35 | GPM | tengah, lebar 0.86 |
| A61 | kanan | 35 | Sistem | tengah, lebar 0.86 |
| A62 | kanan | 36 | Dosen Pengampu | tengah, lebar 0.86 |
| A63 | kanan | 37 | Dosen Pengampu | tengah, lebar 0.86 |
| A64 | kanan | 37 | Sistem | tengah, lebar 0.86 |
| M12 | kanan | 38 | GPM | tengah |
| D13 | kanan | 39 | Kaprodi | tengah |
| CBo | kanan | 39 | Kaprodi | kiri 0.36 |
| E | kanan | 40 | Kaprodi | tengah |

### 8.5 Jalur garis khusus

Alur yang tidak tercantum di sini mengikuti aturan bawaan:
- Bila dua node berada di baris yang sama, garis lurus mendatar dari sisi ke sisi.
- Bila node tujuan ada di bawah, garis keluar dari bawah, turun ke tengah jarak antarbaris, mendatar, lalu turun ke atas node tujuan.

| Alur | Guard | Jalur garis |
|---|---|---|
| D01 → A09 | [belum] | keluar dari sisi kiri; masuk dari sisi kanan |
| A09 → M01 | — | keluar dari sisi kiri; mendatar ke tepi kiri lajur Kaprodi (±2.5 mm); tegak ke baris 6; masuk dari sisi kiri |
| D02 → A23 | [perlu] | keluar dari sisi kanan; masuk dari sisi kiri |
| A23 → M03 | — | keluar dari sisi bawah; tegak ke baris 23; masuk dari sisi kanan |
| D03 → M05 | [belum lengkap] | keluar dari sisi kanan; mendatar ke lajur Dosen Pengampu +0.30; masuk dari sisi atas |
| D04 → A31 | [layak] | keluar dari sisi kiri; mendatar ke lajur GPM -0.25; masuk dari sisi atas |
| D04 → A28 | [perlu revisi] | keluar dari sisi kanan; mendatar ke lajur GPM +0.25; masuk dari sisi atas |
| A28 → A29 | — | keluar dari sisi bawah; tegak ke baris 29.5; mendatar ke tengah lajur Sistem; masuk dari sisi atas |
| A31 → A32 | — | keluar dari sisi bawah; tegak ke baris 30.55; mendatar ke tengah lajur Sistem; masuk dari sisi atas |
| A30 → M04 | — | keluar dari sisi kanan; mendatar ke tepi kanan lajur Dosen Pengampu (±1.6 mm); tegak ke baris 24; masuk dari sisi kanan |
| A36 → M07 | — | keluar dari sisi bawah; tegak ke baris 5.55; mendatar ke tengah lajur Dosen Pengampu; masuk dari sisi atas |
| D05 → M08 | [perlu koreksi] | keluar dari sisi kanan; mendatar ke tepi kanan lajur Dosen Pengampu (±3.5 mm); tegak ke baris 7; masuk dari sisi kanan |
| D06 → M07 | [tidak terpenuhi] | keluar dari sisi kiri; mendatar ke tepi kiri lajur Sistem (±2.5 mm); tegak ke baris 6; masuk dari sisi kiri |
| A42 → D07 | — | keluar dari sisi kanan; mendatar ke tengah lajur Dosen Pengampu; masuk dari sisi atas |
| D07 → A43 | [tidak] | keluar dari sisi bawah; tegak ke baris 14.5; mendatar ke tengah lajur Sistem; masuk dari sisi atas |
| D07 → M06 | [ya] | keluar dari sisi kanan; mendatar ke tepi kanan lajur Mahasiswa (±2.5 mm); tegak ke baris 4; masuk dari sisi kanan |
| D08 → M09 | [tidak] | keluar dari sisi kanan; mendatar ke tepi kanan lajur Kaprodi (±3 mm); tegak ke baris 25; masuk dari sisi kanan |
| D09 → M10 | [tidak ada] | keluar dari sisi kanan; mendatar ke tepi kanan lajur Dosen Wali (±3 mm); tegak ke baris 24; masuk dari sisi kanan |
| D10 → M11 | [tidak ada] | keluar dari sisi kiri; mendatar ke tepi kiri lajur GPM (±2.5 mm); tegak ke baris 31; masuk dari sisi kiri |
| D11 → A56 | [ya] | keluar dari sisi kanan; mendatar ke lajur GPM +0.27; masuk dari sisi atas |
| A57 → M11 | — | keluar dari sisi bawah; tegak ke baris 31; masuk dari sisi kanan |
| D12 → M12 | [tidak ada] | keluar dari sisi kiri; mendatar ke tepi kiri lajur GPM (±2.5 mm); tegak ke baris 38; masuk dari sisi kiri |
| A64 → M12 | — | keluar dari sisi bawah; tegak ke baris 38; masuk dari sisi kanan |
| D13 → CBo | [ya] | keluar dari sisi kiri; masuk dari sisi kanan |

### 8.6 Larangan

1. Jangan menambah lajur, termasuk Admin Akademik, Database, atau Aplikasi.
2. Jangan menambah aksi "Menampilkan …", "Login", atau "Mengisi form".
3. Jangan mengganti label aksi, pertanyaan keputusan, atau guard.
4. Jangan memindahkan aksi ke lajur lain atau ke kolom halaman lain.
5. Jangan menggabungkan keputusan dan merge dalam satu belah ketupat.
6. Jangan memakai warna, object node, atau judul besar.
7. Jangan menulis nama kelas, tabel, atau method (misalnya `verify_rps`, `CourseCplMap`).
8. Jangan memecah ke lebih dari satu halaman.

### 8.7 Cek sebelum menyerahkan

| Elemen | Jumlah |
|---|---|
| Aksi | 64 (Kaprodi 14, GPM 11, Sistem 19, Dosen Pengampu 15, Mahasiswa 3, Dosen Wali 2) |
| Keputusan | 13 |
| Merge | 12 |
| Fork / join | 3 / 2 |
| Awal / akhir / akhir alur | 1 / 1 / 2 |
| Konektor | 4 (A keluar, A masuk, B keluar, B masuk) |
| Alur logis | 112 |
| Catatan | 8 |

- [ ] PDF tepat satu halaman A1 lanskap.
- [ ] Urutan lajur sama di kedua kolom.
- [ ] Konektor A ada di bawah A32 (kolom kiri) dan di atas F2 (kolom kanan).
- [ ] Konektor B ada di kiri D13 (kolom kanan) dan di kiri M02 (kolom kiri).
- [ ] Setiap keputusan punya guard di semua alur keluarnya.
- [ ] Delapan catatan dari bagian 5 sudah digambar.
- [ ] Bandingkan berdampingan dengan `acuan-activity-e2e.pdf`.

---

## Bagian 9 — Gambar acuan dan cara membuat ulang

| Berkas | Isi |
|---|---|
| `acuan-activity-e2e.pdf` | Gambar acuan satu halaman A1 lanskap, vektor |
| `acuan-activity-e2e.png` | Pratinjau raster 3178 × 2245 px |
| `acuan-activity-e2e.svg` | Sumber vektor; bisa dibuka dan disunting di Inkscape, Illustrator, Figma, atau draw.io |
| `sumber/e2e_data.py` | Data node, letak, alur, dan catatan: satu-satunya sumber gambar dan tabel |

Setelah mengubah `sumber/e2e_data.py`, jalankan dari folder `research-system/`:

```sh
SK=.claude/skills/activity-diagram-proses-bisnis/scripts
BR=obe-django/docs/iconix/brief-activity-proses-bisnis
python3 $SK/gambar_activity.py $BR/sumber/e2e_data.py $BR/acuan-activity-e2e
python3 $SK/tabel_dari_data.py $BR/sumber/e2e_data.py node   # juga: alur, letak, balik, hitung
python3 $SK/cek_brief.py $BR/README.md
```

Skrip penggambar memakai Google Chrome tanpa jendela untuk mencetak PDF; tidak perlu memasang pustaka lain.

---

## Bagian 10 — Hasil pemeriksaan

| Butir | Hasil | Catatan |
|---|---|---|
| A. Setiap aksi punya sumber dan label | lolos | `cek_brief.py` |
| B. Setiap aksi di lajur peran yang melakukannya | lolos dengan catatan | A15–A17, A27–A31, A62–A63, dan pemicu perhitungan masih asumsi |
| C. Struktur UML (masuk/keluar tiap node, guard, keterjangkauan) | lolos | `cek_brief.py`: AD-E2E LOLOS |
| D. Tanpa langkah layar, validasi isian, atau nama teknis | lolos | — |
| E. Istilah dan status sama dengan use case, robustness, dan sequence | lolos | belum aktif/aktif, usulan/Approved, Draft/Submitted/Verified, Draft/Released, Open/Completed/Closed |
| F. Aturan [I] tercatat sebagai asumsi; selisih tidak digambar | lolos | Bagian 7.1 dan 7.2 |
| G. Muat di satu halaman dan terbaca | lolos | Gambar acuan: 1 halaman A1, teks aksi 8 pt |

**Vonis: PASS WITH DOCUMENTED ASSUMPTIONS.** Tiga belas asumsi di bagian 7.1 perlu dikonfirmasi ke Kaprodi atau pembimbing, terutama A-01 (siapa membuka kelas) dan A-08 (siapa memicu perhitungan).
