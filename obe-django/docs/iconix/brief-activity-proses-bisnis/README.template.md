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

{{NODE}}

**Alur.** Alur yang menyeberang kolom ditulis sebagai satu alur: A32 → F2 lewat konektor A, dan D13 → M02 [ya] lewat konektor B.

{{ALUR}}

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

{{LETAK}}

### 8.5 Jalur garis khusus

Alur yang tidak tercantum di sini mengikuti aturan bawaan:
- Bila dua node berada di baris yang sama, garis lurus mendatar dari sisi ke sisi.
- Bila node tujuan ada di bawah, garis keluar dari bawah, turun ke tengah jarak antarbaris, mendatar, lalu turun ke atas node tujuan.

{{BALIK}}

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
{{HITUNG}}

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
