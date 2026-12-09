# Tutorial Ikut-Langkah OBELIKS

**Untuk siapa:** siapa saja, termasuk yang belum pernah memakai OBELIKS.
**Hasil akhir:** kamu melihat sendiri bagaimana nilai ujian mahasiswa berubah menjadi angka CPL, mulai dari Kaprodi menyusun kurikulum sampai Dosen Wali membaca hasilnya.
**Waktu:** ±30 menit.

**Cara memakai:** buka tutorial ini di satu sisi layar dan aplikasi di sisi lain. Kerjakan langkah demi langkah dari atas ke bawah. Setiap langkah punya empat penanda:

- 👉 **Lakukan:** apa yang diklik atau diisi
- 📄 **Berkas:** berkas Excel yang dipakai (semuanya ada di folder `obe-django/uat/`)
- ✅ **Yang harus terlihat:** cocokkan dengan layar
- ❌ **Kalau berbeda:** apa artinya

Peta besarnya ada di diagram BPMN ([panduan membaca diagram](../iconix/bpmn-alur-end-to-end/PANDUAN-MEMBACA.md)). Kode seperti **T01** di tutorial ini merujuk ke kotak di diagram tersebut.

---

## Sebelum mulai

**Nyalakan aplikasi.** Minta pengelola, atau jalankan sendiri di Terminal:

```sh
cd /Users/zoemohamed/project/research-system/obe-django
sh uat/jalankan_uat.sh --reset
```

Buka **http://127.0.0.1:8001** di browser. Perintah ini memakai **salinan** basis data khusus latihan, jadi apa pun yang kamu lakukan tidak merusak data asli. Untuk mengulang dari nol, jalankan lagi perintah yang sama.

**Akun yang dipakai** (password diminta ke pengelola):

| Babak | Masuk sebagai | Perannya |
|---|---|---|
| 1 | `kaprodi` | Ketua program studi: menyusun kurikulum dan membuka kelas |
| 2 dan 4 | `dosen` | Dosen pengampu: menyusun RPS dan memberi nilai |
| 3 | `gpm` | Penjamin mutu: memeriksa RPS |
| 5 | `wali` | Dosen wali: memantau mahasiswa bimbingan |

Pindah akun dengan tombol **Keluar** di kiri bawah, lalu masuk lagi dengan akun berikutnya.

**Cerita yang akan kita jalankan:**
1. Program studi membuat kurikulum uji **KUR-UAT** dengan mata kuliah **UAT201 Uji Analisis Sistem**.
2. Kelas **2028-UAT201-A** berisi tiga mahasiswa: 2028IF001, 2028IF002, dan 2028IF003.
3. Dosen memberi dua ujian (UTS dan Proyek/UAS). Kita lihat siapa yang mencapai ambang CPL.

---

## Babak 1 — Kaprodi menyiapkan kurikulum dan kelas

Masuk sebagai **`kaprodi`**.

### Langkah 1. Lihat daftar kurikulum

👉 Klik menu **Kurikulum** di kiri.

✅ Halaman **Daftar kurikulum** tampil (KUR-2020, KUR-2024, KUR-POIN), dengan bagian **Impor kerangka kurikulum (K-01 sampai K-05)** di bawahnya.

### Langkah 2. Coba berkas yang salah dulu (T01 → G01 "tidak")

Tujuannya melihat bahwa sistem menolak data yang keliru dan menjelaskan letak kesalahannya.

📄 `kerangka-salah.xlsx`

👉 Di bagian impor, pilih **Program studi** IF · Informatika, pilih berkas, lalu tekan **Periksa**.

✅ Muncul kotak merah **"Impor ditolak. Tidak ada data yang disimpan."** disusul beberapa pesan yang menyebut sheet dan barisnya, misalnya "versi harus bilangan bulat 1 atau lebih", "semester harus bilangan bulat 1 sampai 8", dan "kode_cpl "CPL-99" tidak ada di sheet CPL". Daftar kurikulum **tidak bertambah**.

### Langkah 3. Impor kerangka yang benar (T01 → T02 → T03)

📄 `kerangka-uat.xlsx`. Buka dulu di Excel untuk melihat isinya:

| Sheet | Isinya (bahasa sederhana) | Contoh baris |
|---|---|---|
| **Kurikulum** | Nama dan versi kurikulum, serta anggaran poin (biasanya 144) | `KUR-UAT · 1 · 144` |
| **MataKuliah** | Mata kuliah di kurikulum ini: kode, nama, SKS, semester ke berapa | `UAT201 · Uji Analisis Sistem · 3 · 3` |
| **CPL** | Kemampuan lulusan yang ingin diukur | `CPL-01 · Menganalisis kebutuhan dan data` |
| **Bobot** | Seberapa besar satu mata kuliah menyumbang ke satu CPL, dan alasannya | `UAT201 · CPL-01 · 0.15 · Analisis kebutuhan adalah inti …` |

👉 Pilih berkas itu, tekan **Periksa**.

✅ "Periksa lolos. **Belum ada yang disimpan.** Berkas ini akan menyimpan kurikulum KUR-UAT versi 1: 3 mata kuliah (2 baru, 1 dipakai ulang), 2 CPL, 4 bobot."

👉 Pilih berkas yang sama lagi, tekan **Impor**.

✅ Pindah ke halaman **KUR-UAT versi 1** dengan pesan "Impor berhasil … Status: Approved". Di halaman ini ada bagian K-01 sampai K-06.

❌ Kalau muncul "kode KUR-UAT versi 1 sudah dipakai", berarti langkah ini sudah pernah dijalankan. Lanjutkan saja ke langkah 4, atau mulai ulang dengan `--reset`.

### Langkah 4. Tetapkan ambang dan target (T04 → T05)

**Ambang** adalah nilai minimal agar seorang mahasiswa dianggap menguasai CPL. **Target** adalah persen mahasiswa yang harus mencapai ambang agar kelas dianggap berhasil.

📄 `target-uat.xlsx`, sheet **Target**:

| kode_cpl | periode | ambang | target |
|---|---|---|---|
| CPL-01 | 2026/2027 GANJIL | 70 | 75 |
| CPL-02 | 2026/2027 GANJIL | 65 | 80 |

Kolom periode harus ditulis **persis** seperti daftar di sheet Petunjuk.

👉 Di halaman KUR-UAT, gulir ke **Impor target CPL (K-06)**, pilih berkas, lalu tekan **Impor**.

✅ "Impor berhasil. Tersimpan 2 target CPL untuk periode 2026/2027 GANJIL." Tabel **K-06** berisi dua baris itu.

### Langkah 5. Tautkan angkatan

Angkatan 2028 akan memakai kurikulum ini.

👉 Di bagian **Angkatan pengguna kurikulum**, isi **Tahun masuk angkatan** dengan `2028`, lalu tekan **Tautkan angkatan**.

✅ "Angkatan 2028 berhasil ditautkan ke KUR-UAT versi 1." Daftar angkatan menampilkan "Angkatan 2028".

### Langkah 6. Coba data dasar yang salah (T06)

📄 `data-dasar-salah.xlsx`

👉 Gulir ke **Impor data dasar kelas (T06)**, pilih berkas, lalu tekan **Impor**.

✅ Kotak merah dengan 5 pesan: mata kuliah "XX999" tidak dikenal, periode "2099 GANJIL" tidak dikenal, angkatan 2030 belum tertaut, email pengampu bukan akun dosen pengampu, dan NIM "9999X" belum terdaftar. **Tidak ada data yang tersimpan.**

### Langkah 7. Buka kelas dan daftarkan orangnya (T06)

📄 `data-dasar-uat.xlsx`. Satu berkas ini mengisi lima hal sekaligus:

| Sheet | Isinya | Contoh baris |
|---|---|---|
| **Mahasiswa** | Mahasiswa baru: NIM, nama, email, angkatan | `2028IF001 · Mahasiswa UAT 1 · mhs20281@example.invalid · 2028` |
| **Kelas** | Kelas yang dibuka: kode kelas, mata kuliah, periode, angkatan | `2028-UAT201-A · UAT201 · 2026/2027 GANJIL · 2028` |
| **Pengampu** | Dosen pengajar kelas, dikenali dari email akunnya | `2028-UAT201-A · u2@example.invalid` |
| **Peserta** | Mahasiswa yang mengikuti kelas | `2028-UAT201-A · 2028IF001` |
| **Perwalian** | Dosen wali setiap mahasiswa dan tanggal mulainya | `2028IF001 · u4@example.invalid · 2026-08-01` |

Tidak perlu menghafal kode yang sah. Template yang diunduh dari tombol **Unduh template data dasar** sudah berisi sheet rujukan `Daftar_MK`, `Daftar_Periode`, `Daftar_Angkatan`, dan `Daftar_Dosen`.

👉 Pilih berkas, tekan **Periksa**, lalu **Impor**.

✅ "Impor berhasil. Tersimpan: mahasiswa 3 baru; kelas 1 baru; penugasan pengampu 1 baru; peserta kelas 3 baru; perwalian 3 baru." Tabel **Data dasar kelas (T06)** menampilkan **2028-UAT201-A**, dengan pengampu 1 dan peserta 3.

❌ Kalau diimpor dua kali, pesannya "… 0 baru (3 sudah ada)". Ini aman, karena data lama tidak digandakan.

**Babak 1 selesai.** Kurikulum, target, kelas, dosen, mahasiswa, dan wali sudah siap. Tekan **Keluar**.

---

## Babak 2 — Dosen menyusun RPS

Masuk sebagai **`dosen`**.

### Langkah 8. Buka kelas

👉 Klik **Kelas & RPS**, lalu cari dan klik **2028-UAT201-A** (bisa pakai Ctrl+F).

✅ Judul "RPS belum tersedia", dengan enam penanda langkah yang semuanya belum dicentang. Ada tombol **Unduh template RPS**, **Susun di browser**, dan **Unggah RPS**.

### Langkah 9. Coba RPS yang salah (T07 → G03 "tidak")

📄 `rps-2028-UAT201-A-salah.xlsx`

👉 Pilih berkas, tekan **Unggah RPS**.

✅ Merah: **"Jumlah bobot asesmen harus 1; sekarang 0.9."** Bobot UTS tertulis 0,3, padahal UTS 0,3 + UAS 0,6 harus berjumlah 1.

### Langkah 10. Unggah RPS yang benar (T07)

📄 `rps-2028-UAT201-A.xlsx`:

| Sheet | Isinya (bahasa sederhana) | Isi di berkas |
|---|---|---|
| **RPS** | Judul RPS | RPS Uji Analisis Sistem 2026/2027 |
| **Pertemuan** | Rencana **tepat 16 pertemuan**: minggu, materi, metode, menit | Minggu 8 = UTS, minggu 16 = UAS |
| **CPMK** | Kemampuan yang diajarkan di mata kuliah ini, dengan level Bloom 1–6 | CPMK-1 Menganalisis kebutuhan pengguna (4); CPMK-2 Merancang spesifikasi solusi (5) |
| **CPMK_CPL** | CPMK mana menyumbang ke CPL mana. CPL **harus** ada di sheet `Daftar_CPL` | CPMK-1 → CPL-01 (1); CPMK-2 → CPL-02 (1) |
| **Asesmen** | Ujian atau tugas, bobotnya (jumlah **harus 1**), dan skor maksimum | A1 UTS 0,4 · 100; A2 Proyek/UAS 0,6 · 100 |
| **Asesmen_CPMK** | Ujian mana mengukur CPMK mana (per ujian berjumlah 1) | A1 → CPMK-1; A2 → CPMK-2 |

👉 Pilih berkas, tekan **Unggah RPS**.

✅ "RPS versi 1 tersimpan sebagai **Draft**: 2 CPMK, 2 pemetaan CPMK–CPL, 2 asesmen, 16 pertemuan." Tabel di halaman kelas terisi dan bisa diperiksa.

### Langkah 11. Ajukan RPS (T08 → T09)

👉 Tekan **Ajukan versi 1**.

✅ "RPS versi 1 diajukan dan menunggu verifikasi GPM." Penanda **2. RPS diajukan** tercentang, dan tombol unggah RPS hilang.

Tekan **Keluar**.

---

## Babak 3 — GPM memeriksa RPS

Masuk sebagai **`gpm`**, lalu buka **Kelas & RPS** → **2028-UAT201-A**.

### Langkah 12 (opsional). Kembalikan untuk diperbaiki (T10 → G04 "tidak")

👉 Isi **kotak catatan perbaikan**, misalnya "Perjelas CPMK-2", lalu tekan **Kembalikan**.

✅ RPS kembali Draft, dan catatan muncul di **Riwayat review RPS**. Untuk melanjutkan, masuk lagi sebagai `dosen`, unggah ulang `rps-2028-UAT201-A.xlsx` (menjadi versi 2), tekan **Ajukan**, lalu kembali ke `gpm`.

### Langkah 13. Verifikasi (T10 → G04 "ya")

👉 Tekan **Verifikasi versi n**.

✅ "RPS versi n diverifikasi. Dosen sekarang dapat mengunggah nilai." Penanda **3. RPS diverifikasi GPM** tercentang.

Tekan **Keluar**.

---

## Babak 4 — Dosen memberi nilai dan sistem menghitung

Masuk sebagai **`dosen`**, lalu buka **2028-UAT201-A**.

### Langkah 14. Coba nilai yang salah (T11 → G05 "tidak")

📄 `nilai-2028-UAT201-A-salah.xlsx`

👉 Pilih berkas, tekan **Unggah nilai**.

✅ Merah: **"2028IF001 A1: skor harus 0–100; tertulis "150"."** Tidak ada nilai tersimpan.

### Langkah 15. Unggah nilai yang benar (T11)

📄 `nilai-2028-UAT201-A.xlsx`, sheet **Nilai**:

| nim | nama | A1 (UTS) | A2 (Proyek/UAS) |
|---|---|---|---|
| 2028IF001 | Mahasiswa UAT 1 | 90 | 88 |
| 2028IF002 | Mahasiswa UAT 2 | 80 | 70 |
| 2028IF003 | Mahasiswa UAT 3 | 75 | 50 |

Kolom judul A1 dan A2 adalah **kode asesmen** dari RPS. Template dari tombol **Unduh template nilai** sudah berisi NIM, nama, dan kode ini; dosen cukup mengisi angkanya.

👉 Pilih berkas, tekan **Unggah nilai**.

✅ "Nilai tersimpan sebagai Draft: 6 baru." Tabel **Nilai mahasiswa** menampilkan angka berwarna **oranye** (Draft: masih bisa dikoreksi). Muncul tombol **Rilis 6 nilai Draft**.

Untuk mengoreksi satu nilai, tekan **Isi per mahasiswa**, pilih mahasiswanya, ubah angkanya, lalu simpan.

**Cara lain: unggah file ekspor SIAP apa adanya.** Tombol **Unggah nilai** yang sama juga menerima:
- 📄 `nilai-siap-2028-UAT201-A.xlsx`: bentuk ekspor SIAP. Baris atas berisi `Mata Kuliah : UAT201 - Uji Analisis Sistem`, dengan kolom Nilai Aktivitas, Proyek, Tugas, Quiz, UTS, UAS, dan Nilai Akhir Angka.
- Sheet mata kuliah dari workbook asesmen prodi (kolom `NIM` dan `Nilai Akhir Angka`). Bentuk ini dipakai bila RPS punya satu asesmen "Nilai Akhir" (kode `NA`).

✅ Hasilnya sama ("6 baru"), ditambah pesan biru, misalnya: *"Format dikenali: ekspor SIAP. Kolom dipakai: "Nilai UTS" → A1, "Nilai UAS" → A2. 1 NIM bukan peserta kelas ini dilewati."*

Sistem mencocokkan judul kolom ke **kode, nama, atau jenis asesmen** di RPS. Kolom yang tidak cocok (misalnya Quiz) diabaikan, dan NIM dari kelas lain dilewati. Bila satu kolom cocok ke dua asesmen, berkas ditolak supaya tidak ada nilai yang salah masuk.

### Langkah 16. Rilis nilai (T12)

👉 Tekan **Rilis semua nilai**.

✅ "6 nilai dirilis dan sekarang terkunci." Angka tidak lagi oranye, dan penanda **5. Nilai dirilis** tercentang.

### Langkah 17. Hitung capaian (T13 → G06 → T14)

👉 Tekan **Hitung capaian**.

✅ Bagian **Hasil perhitungan** muncul:

| Sasaran | Capaian kelas | Target | Mencapai ambang | Status |
|---|---|---|---|---|
| CPL-01 | 100,00% | 75% | 3 dari 3 | Achieved |
| CPL-02 | 66,67% | 80% | 2 dari 3 | **Not Achieved** |

**Cara membacanya:**
- CPL-01 diukur UTS dengan ambang 70. Ketiga mahasiswa (90, 80, 75) mencapai 70, jadi 3/3 = 100%, di atas target 75%.
- CPL-02 diukur Proyek/UAS dengan ambang 65. Hanya dua mahasiswa (88, 70) yang mencapai; 2028IF003 mendapat 50. Hasilnya 2/3 = 66,67%, di bawah target 80%. Karena itu sistem **otomatis membuka 1 CQI** (lihat menu **Tindak Lanjut CQI**).

👉 Klik **Jejak** pada baris CPL-02.

✅ Tampil asal angkanya: setiap mahasiswa, CPMK, asesmen, skor, dan hasil individunya.

Tekan **Keluar**.

---

## Babak 5 — Dosen Wali membaca hasil

Masuk sebagai **`wali`**.

### Langkah 18. Daftar bimbingan (T15)

👉 Klik **Mahasiswa & CPL**.

✅ Daftar bimbingan, termasuk **2028IF001, 2028IF002, 2028IF003**, dengan kolom **Status CPL**:
- 2028IF001 dan 2028IF002: **Semua CPL ≥ ambang**
- 2028IF003: **Perlu perhatian: CPL-02**
- Bimbingan angkatan 2026: "Belum ada capaian" (kelasnya belum dihitung)

### Langkah 19. Saring yang perlu perhatian (G07)

👉 Centang **Hanya mahasiswa dengan CPL di bawah ambang**, lalu tekan **Cari mahasiswa**.

✅ Hanya **2028IF003** yang tampil.

### Langkah 20. Lihat detail mahasiswa (T16 → G07 → T17)

👉 Klik **Lihat radar** pada 2028IF003.

✅ Radar CPL, dengan ringkasan **"Perlu perhatian: CPL-02 50.00 < ambang 65"**. CPL-01 (75) berlencana "Ambang 70"; CPL-02 berlencana merah "Di bawah ambang 65".

Saran akademik (T17) disampaikan wali **di luar sistem**, misalnya saat perwalian. **Selesai (EE1).**

---

## Rangkuman: apa yang baru kamu lihat

```text
Kaprodi:  kurikulum + bobot ─► target ─► angkatan ─► kelas, dosen, mahasiswa, wali
Dosen:    RPS (Draft) ─► Ajukan
GPM:      Verifikasi (atau Kembalikan dengan catatan)
Dosen:    nilai (Draft, oranye) ─► Rilis (terkunci) ─► Hitung
Sistem:   CPL-01 100% ✓ · CPL-02 66,67% ✗ ─► CQI otomatis
Wali:     2028IF003 "Perlu perhatian: CPL-02" ─► saran di luar sistem
```

---

## Lampiran A — Aturan pengisian Excel (ringkas)

**Berlaku untuk semua berkas:**
- Selalu mulai dari template yang diunduh dari aplikasi.
- **Baris 1 (judul kolom) jangan diubah.**
- Baris kosong dilewati.
- Angka desimal boleh memakai titik atau koma.
- Satu kesalahan saja membuat **seluruh berkas ditolak**; tidak ada data setengah masuk.
- Sheet `Petunjuk` dan `Daftar_*` hanya rujukan.

| Berkas | Yang paling sering salah |
|---|---|
| Kerangka | Kode MK yang sudah terdaftar tetapi SKS atau namanya berbeda; semester di luar 1–8; bobot 0; CPL di sheet Bobot tidak ada di sheet CPL |
| Target | Periode tidak ditulis persis; ambang atau target di luar 0–100; target untuk periode itu sudah pernah dibuat |
| Data dasar | Angkatan belum ditautkan (langkah 5); kode MK bukan dari kurikulum ini; email bukan akun dosen pengampu atau wali; NIM peserta belum ada di sheet Mahasiswa |
| RPS | Pertemuan tidak tepat 16; jumlah bobot asesmen ≠ 1; jumlah bobot satu asesmen ke CPMK ≠ 1; CPL tidak ada di `Daftar_CPL`; ada CPMK yang tidak diukur asesmen mana pun |
| Nilai | Skor di luar 0–skor maksimum; NIM bukan peserta kelas; kode asesmen tidak sesuai RPS; mengunggah sebelum RPS diverifikasi |

Format lengkap setiap kolom ada di [WALKTHROUGH-PER-AKTOR.md](WALKTHROUGH-PER-AKTOR.md).

## Lampiran B — Arti status

| Status | Artinya | Bisa diubah? |
|---|---|---|
| **Draft** | Sudah tersimpan, tetapi belum diajukan atau dirilis | Ya, unggah ulang |
| **Submitted** | RPS diajukan, menunggu GPM | Tidak, sampai GPM memutuskan |
| **Verified** | RPS disetujui GPM | Revisi menjadi versi baru |
| **Released** | Nilai sah dan terkunci; dipakai untuk menghitung | Tidak |
| **Achieved / Not Achieved** | Kelas mencapai atau tidak mencapai target | — |

## Lampiran C — Daftar cek selesai

- [ ] Langkah 2, 6, 9, 14: berkas salah ditolak dengan pesan yang jelas, tanpa data tersimpan
- [ ] Langkah 3–7: KUR-UAT, target, angkatan 2028, dan kelas 2028-UAT201-A beserta 3 peserta tersimpan
- [ ] Langkah 10–13: RPS menjadi Draft, lalu Submitted, lalu Verified
- [ ] Langkah 15–16: 6 nilai Draft, lalu Released
- [ ] Langkah 17: CPL-01 100% Achieved; CPL-02 66,67% Not Achieved; 1 CQI
- [ ] Langkah 18–20: wali hanya menandai 2028IF003 pada CPL-02

**Berkas yang dipakai** (folder `obe-django/uat/`):
- `kerangka-salah.xlsx`, `kerangka-uat.xlsx`, `target-uat.xlsx`
- `data-dasar-salah.xlsx`, `data-dasar-uat.xlsx`
- `rps-2028-UAT201-A-salah.xlsx`, `rps-2028-UAT201-A.xlsx`
- `nilai-2028-UAT201-A-salah.xlsx`, `nilai-2028-UAT201-A.xlsx`, `nilai-siap-2028-UAT201-A.xlsx`
