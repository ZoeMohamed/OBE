# Template Excel OBELIKS — format dan contoh data

Folder ini berisi **satu berkas untuk setiap jenis input** di OBELIKS, masing-masing dengan sedikit data contoh. Semua berkas dibuat dari pembuat template milik aplikasi, jadi judul kolom, sheet Petunjuk, dan sheet rujukannya sama persis dengan yang diunduh dari aplikasi.

**Format terbaru (bimbingan 10 Desember 2026):**
- **Excel Kaprodi cukup satu berkas.** Berkas A memuat kerangka kurikulum dan target CPL sekaligus, jadi berkas B tidak dipakai lagi.
- **RPS satu sheet.** Kolom kode dipilih dari daftar (dropdown), dan sel selain isian dikunci.
- **Nilai satu tab**, dengan kolom mengikuti tabel `obe_score`.
- Nama sheet dan kolom mengikuti database. Contohnya, `Bobot` sekarang bernama `Pemetaan_CPL` (tabel `obe_course_cpl_map`).
- Berkas format lama masih diterima aplikasi.

Seluruh set sudah diuji pada 10 Desember 2026: berkas A sampai F diimpor berurutan pada basis data contoh yang terpisah, dan **semuanya diterima**. Hasil akhirnya: CPL-01 100% Achieved, CPL-02 66,67% Not Achieved.

Untuk membuat ulang dan menguji ulang, pakai basis data **baru**, bukan salinan `db.sqlite3`:

```sh
cd /Users/zoemohamed/project/research-system/obe-django
export DJANGO_SQLITE_PATH=/tmp/contoh.sqlite3
.venv/bin/python manage.py migrate && .venv/bin/python manage.py seed_demo
.venv/bin/python uat/buat_template_contoh.py
```

---

## Daftar berkas

| Berkas | Untuk | Diunggah oleh | Di mana | Kapan |
|---|---|---|---|---|
| `A-kerangka-kurikulum.xlsx` | Kurikulum, mata kuliah, CPL, pemetaan CPL, **dan target CPL** (K-01 sampai K-06) dalam satu berkas | Kaprodi | Kurikulum → Kerangka → Periksa / Impor | Sekali per versi kurikulum. Target periode berikutnya diubah di web (Edit target) |
| `C-data-akademik-kelas.xlsx` (dulu `C-data-dasar-kelas.xlsx`) | Mahasiswa, kelas, pengampu, peserta, perwalian | Kaprodi | Detail kurikulum → Data Akademik (angkatan sudah tertaut dari berkas A) | Awal semester |
| `D-rps-kelas.xlsx` | RPS **satu sheet**: 16 pertemuan, CPMK, pemetaan, asesmen (K-07 sampai K-10) | Dosen pengampu | Halaman kelas → RPS → Unggah RPS | Awal semester, per kelas |
| `E1-nilai-template.xlsx` | Nilai per asesmen (K-12), template OBELIKS **satu tab** | Dosen pengampu | Halaman kelas → Nilai → Unggah nilai | Setelah RPS diverifikasi |
| `E2-nilai-ekspor-siap.xlsx` | Nilai per asesmen, bentuk ekspor SIAP | Dosen pengampu | Tombol yang sama dengan E1 | Pengganti E1 |
| `F-workbook-asesmen-mini.xlsx` | Workbook asesmen prodi (bentuk asli prodi, bukan template OBELIKS) | Kaprodi | Kurikulum → Dari workbook → Konversi dan unduh | Bila prodi sudah punya workbook |
| `F2-hasil-konversi-workbook.xlsx` | Contoh **hasil** konverter dari F (kerangka + data akademik sudah terisi) | — | Diunggah ke Kerangka lalu Data Akademik | — |

GPM, Dosen Wali, dan Mahasiswa **tidak mengunggah berkas**. Aksi mereka berupa tombol atau halaman baca.

## Urutan pakai (cerita yang sama dengan data contoh)

```text
A kerangka + target + angkatan 2028 (KUR-UAT, 2026/2027 GANJIL) → C data akademik (kelas 2028-UAT201-A)
→ D RPS → Ajukan → GPM Verifikasi → E1 atau E2 nilai → Rilis → Hitung → Wali membaca
```

## Aturan umum semua berkas

| Aturan | Keterangan |
|---|---|
| Format | `.xlsx`, maksimal 5 MB (workbook F maksimal 20 MB) |
| Judul kolom | **Huruf kecil, jangan diubah**. Di A dan C ada di baris 1. Di D ada di bawah setiap penanda `[Bagian]`. Di E1 ada di bawah baris petunjuk. |
| Sel kuning, dropdown, dan sel terkunci | Di D dan E1, isi hanya sel kuning. Kolom kode dipilih dari daftar. Kunci sheet tidak memakai password, jadi bisa dibuka lewat Review → Unprotect Sheet bila perlu. |
| Sheet `Petunjuk`, `Daftar_*`, `Asesmen` (di E1) | Rujukan saja, tidak dibaca saat impor |
| Baris kosong | Dilewati |
| Angka desimal | Titik atau koma (`0.15` atau `0,15`); `NaN` dan teks ditolak |
| Tanggal | Sel tanggal Excel atau teks `YYYY-MM-DD` |
| Satu salah, semua batal | Tidak ada data setengah tersimpan; pesan galat menyebut sheet dan barisnya (maksimal 30 pesan) |
| Periksa | Kaprodi: menjalankan pemeriksaan tanpa menyimpan |
| Draft | Dosen: hasil unggah selalu Draft, diperiksa dulu sebelum diajukan atau dirilis |

---

## A. Kerangka kurikulum — `A-kerangka-kurikulum.xlsx`

**Sheet `Kurikulum`** — tepat 1 baris

| Kolom | Tipe | Wajib | Aturan | Contoh |
|---|---|---|---|---|
| kode | teks | ya | Kode kurikulum | KUR-UAT |
| versi | bilangan bulat | ya | ≥ 1; pasangan kode + versi belum pernah dipakai | 1 |
| anggaran_poin | angka | tidak | > 0; kosong = 144 | 144 |
| angkatan | teks | tidak | Tahun masuk angkatan yang memakai kurikulum ini, dipisah titik koma. Langsung ditautkan saat impor (AR-27) | 2028 |

**Sheet `MataKuliah`**

| Kolom | Tipe | Wajib | Aturan | Contoh |
|---|---|---|---|---|
| kode | teks | ya | Unik di berkas. Kode yang sudah terdaftar dipakai ulang bila nama dan SKS-nya sama. | UAT201 |
| nama | teks | ya | — | Uji Analisis Sistem |
| sks | bilangan bulat | ya | > 0 | 3 |
| semester | bilangan bulat | ya | 1–8 | 3 |

Data contoh: `IF001 · Pemrograman · 3 · 1`, `UAT201 · Uji Analisis Sistem · 3 · 3`, `UAT202 · Uji Proyek Perangkat Lunak · 4 · 5`

**Sheet `CPL`**

| Kolom | Tipe | Wajib | Aturan | Contoh |
|---|---|---|---|---|
| kode | teks | ya | Unik | CPL-01 |
| pernyataan | teks | ya | Kalimat capaian lulusan | Menganalisis kebutuhan dan data |

**Sheet `Pemetaan_CPL`**: sumbangan mata kuliah ke CPL (tabel `obe_course_cpl_map`). Nama lamanya sheet `Bobot`, kolom `bobot`; format lama itu masih diterima.

| Kolom | Tipe | Wajib | Aturan | Contoh |
|---|---|---|---|---|
| kode_mk | teks | ya | Dipilih dari sheet MataKuliah (dropdown) | UAT201 |
| kode_cpl | teks | ya | Dipilih dari sheet CPL (dropdown) | CPL-01 |
| kontribusi | angka | ya | > 0 dan **≤ 1**, maksimal 8 desimal (`contribution`) | 0.15 |
| alasan | teks | ya | — | Analisis kebutuhan adalah inti mata kuliah |

Data contoh: `IF001→CPL-02 0.1`, `UAT201→CPL-01 0.15`, `UAT201→CPL-02 0.05`, `UAT202→CPL-02 0.2`. CPL tanpa bobot boleh, tetapi memunculkan peringatan.

**Sheet `Target`**: ambang dan target CPL (tabel `obe_outcome_target`), dalam berkas yang sama

| Kolom | Tipe | Wajib | Aturan | Contoh |
|---|---|---|---|---|
| kode_cpl | teks | ya | Dipilih dari sheet CPL (dropdown) | CPL-01 |
| periode | teks | ya* | Dipilih dari sheet `Daftar_Periode` (dropdown). *Baris berperiode kosong dilewati. | 2026/2027 GANJIL |
| ambang | angka | ya | 0–100; nilai minimal per mahasiswa | 70 |
| target | angka | ya | 0–100; persen mahasiswa yang harus mencapai ambang | 75 |

Data contoh: `CPL-01 · 2026/2027 GANJIL · 70 · 75`, `CPL-02 · 2026/2027 GANJIL · 65 · 80`. Satu CPL hanya punya satu target per periode.

**Hasil impor:** "Tersimpan kurikulum KUR-UAT versi 1: 3 mata kuliah (2 baru, 1 dipakai ulang), 2 CPL, 4 bobot pemetaan CPL, 2 target CPL. Status: Approved."

---

## B. Target CPL (berkas terpisah). Tidak dipakai lagi

Target sekarang diisi di sheet `Target` pada berkas A. Untuk periode berikutnya, ubah target lewat **Edit target** di detail kurikulum. Tombol unggah target terpisah masih ada di aplikasi untuk berkas lama, tetapi tidak lagi masuk set contoh.

---

## C. Data akademik kelas — `C-data-akademik-kelas.xlsx` (dulu "data dasar")

Unduh dari detail kurikulum, **setelah angkatan tertaut** (contoh: 2028, ditautkan lewat kolom `angkatan` di berkas A). Semua sheet boleh dibiarkan tanpa baris; isi yang diperlukan saja. Sifatnya hanya menambah: data yang sudah ada dilewati, tidak ada yang diubah atau dihapus.

**Sheet `Mahasiswa`**

| Kolom | Tipe | Wajib | Aturan | Contoh |
|---|---|---|---|---|
| nim | teks | ya | Unik. NIM yang sudah terdaftar dipakai ulang. | 2028IF001 |
| nama | teks | ya (baru) | — | Mahasiswa Contoh 1 |
| email | teks | ya (baru) | Unik | mhs20281@example.invalid |
| angkatan | bilangan bulat | ya | Tertaut ke kurikulum ini (`Daftar_Angkatan`) | 2028 |

**Sheet `Kelas`**

| Kolom | Tipe | Wajib | Aturan | Contoh |
|---|---|---|---|---|
| kode_kelas | teks | ya | Unik | 2028-UAT201-A |
| kode_mk | teks | ya | Dari `Daftar_MK` | UAT201 |
| periode | teks | ya | Dari `Daftar_Periode` | 2026/2027 GANJIL |
| angkatan | bilangan bulat | ya | Dari `Daftar_Angkatan` | 2028 |

**Sheet `Pengampu`**

| Kolom | Tipe | Wajib | Aturan | Contoh |
|---|---|---|---|---|
| kode_kelas | teks | ya | Dari sheet Kelas atau kelas kurikulum ini | 2028-UAT201-A |
| email_dosen | teks | ya | Akun berperan **Dosen Pengampu** (`Daftar_Dosen`) | u2@example.invalid |

**Sheet `Peserta`**

| Kolom | Tipe | Wajib | Aturan | Contoh |
|---|---|---|---|---|
| kode_kelas | teks | ya | Seperti di atas | 2028-UAT201-A |
| nim | teks | ya | Dari sheet Mahasiswa atau mahasiswa terdaftar | 2028IF001 |

**Sheet `Perwalian`**

| Kolom | Tipe | Wajib | Aturan | Contoh |
|---|---|---|---|---|
| nim | teks | ya | Seperti di atas | 2028IF001 |
| email_wali | teks | ya | Akun berperan **Dosen Wali** | u4@example.invalid |
| mulai | tanggal | ya | — | 2026-08-01 |
| selesai | tanggal | tidak | ≥ mulai; kosong = masih berlaku. Tidak boleh bertumpuk dengan perwalian lain. | (kosong) |

**Sheet rujukan:** `Daftar_MK`, `Daftar_Periode`, `Daftar_Angkatan`, `Daftar_Dosen`.

**Hasil impor:** "Tersimpan: mahasiswa 3 baru; kelas 1 baru; penugasan pengampu 1 baru; peserta kelas 3 baru; perwalian 3 baru."

---

## D. RPS kelas — `D-rps-kelas.xlsx` (satu sheet `RPS_Kelas`)

Unduh dari halaman kelas (akun dosen pengampu). Template sudah terisi dari RPS terakhir kelas itu. Setiap unggahan yang lolos menjadi **versi Draft baru**. Bisa juga disusun lewat **Susun di browser**.

Semua isian ada di **satu sheet**. Setiap bagian diawali penanda `[Nama]`, lalu baris judul kolom, lalu baris isian berwarna kuning. Sel lain dikunci.

| Bagian | Kolom | Aturan | Pilihan (dropdown) | Contoh |
|---|---|---|---|---|
| `[Daftar_CPL]` | kode_cpl, pernyataan, bobot_mk_dari_kaprodi | Rujukan dari Kaprodi, tidak dibaca saat impor | — | CPL-01 · … · 0.15 |
| `[RPS]` | judul | Wajib, 1 baris | — | RPS Uji Analisis Sistem 2026/2027 |
| `[Pertemuan]` | minggu, materi, metode, menit | **Tepat 16 baris**. Minggu 1–16 sudah terisi dan dikunci. Menit bilangan bulat > 0 | menit: bilangan bulat | 8 · UTS · Ujian · 150 |
| `[CPMK]` | kode, pernyataan, ranah_bloom, level_bloom | Kode unik; level 1–6 | ranah: Cognitive/Affective/Psychomotor (saran); level 1–6 | CPMK-1 · Mampu menganalisis kebutuhan pengguna · Cognitive · 4 |
| `[CPMK_CPL]` | kode_cpmk, kode_cpl, kontribusi, alasan | CPL **hanya** dari `[Daftar_CPL]`; kontribusi > 0; setiap CPMK minimal ke 1 CPL | kode_cpmk dari `[CPMK]`; kode_cpl dari `[Daftar_CPL]` | CPMK-1 · CPL-01 · 1 · Analisis kebutuhan |
| `[Asesmen]` | kode, nama, jenis, bobot, skor_maks, batas_waktu | Kode unik; **jumlah bobot semua asesmen = 1**; skor_maks > 0; batas_waktu boleh kosong | jenis: Test/Exam/Project/Assignment/Quiz (saran); bobot 0–1 | A1 · UTS Analisis Sistem · Exam · 0.4 · 100 |
| `[Asesmen_CPMK]` | kode_asesmen, kode_cpmk, bobot | **Per asesmen jumlah bobot = 1**; setiap CPMK diukur minimal 1 asesmen | kode_asesmen dari `[Asesmen]`; kode_cpmk dari `[CPMK]` | A1 · CPMK-1 · 1 |

Dropdown kode bersifat **wajib**: Excel menolak kode di luar daftar. Dropdown ranah dan jenis hanya **saran**: Excel memperingatkan, tetapi tetap boleh diisi lain. Berkas RPS format lama (satu sheet per bagian) masih diterima.

Data contoh: 2 CPMK (CPMK-1 → CPL-01, CPMK-2 → CPL-02); asesmen A1 UTS 0,4 → CPMK-1 dan A2 Proyek/UAS 0,6 → CPMK-2. Sistem membuat otomatis satu **rubrik bawaan** per asesmen.

**Hasil impor:** "RPS versi 1 tersimpan sebagai Draft: 2 CPMK, 2 pemetaan CPMK–CPL, 2 asesmen, 16 pertemuan." Lalu Ajukan: RPS **langsung Verified** atas nama "Aplikasi Verifikator" (asumsi kontrak A-3, AR-33).

---

## E. Nilai kelas — tiga bentuk, satu tombol "Unggah nilai"

Hanya bisa setelah RPS **Verified**. Hasilnya **Draft**; nilai yang sudah Released tidak diubah.

### E1. Template OBELIKS — `E1-nilai-template.xlsx` (satu tab `Nilai`)

Unduh dari halaman kelas. Satu baris = **satu mahasiswa pada satu asesmen**, mengikuti tabel `obe_score`. Hanya kolom `nilai` (kuning) yang bisa diisi; kolom lain dikunci.

| Kolom | Asal di database | Aturan |
|---|---|---|
| nim | peserta kelas (`obe_enrollment` → `obe_student.nim`) | Terisi, dikunci |
| nama | nama mahasiswa | Terisi, dikunci |
| kode_asesmen | `obe_assessment.code` | Terisi, dikunci |
| asesmen | `obe_assessment.name` | Terisi, dikunci |
| skor_maks | `obe_assessment.max_score` | Terisi, dikunci |
| nilai | `obe_score.raw_score` | Diisi dosen; 0 sampai skor_maks (divalidasi Excel); kosong dilewati |

| nim | nama | kode_asesmen | asesmen | skor_maks | nilai |
|---|---|---|---|---|---|
| 2028IF001 | Mahasiswa Contoh 1 | A1 | UTS Analisis Sistem | 100 | 90 |
| 2028IF001 | Mahasiswa Contoh 1 | A2 | Proyek/UAS Analisis Sistem | 100 | 88 |
| 2028IF002 | Mahasiswa Contoh 2 | A1 | UTS Analisis Sistem | 100 | 80 |
| … | … | … | … | … | … |

Template nilai format lama (satu kolom per kode asesmen) masih diterima.

### E2. Ekspor SIAP — `E2-nilai-ekspor-siap.xlsx`

Diunggah **apa adanya**. Bentuknya mengikuti pembaca SIAP pada aplikasi GIBS.

```text
Baris 1  Mata Kuliah  | : UAT201 - Uji Analisis Sistem     ← kode MK harus sama dengan kelas
Baris 2  Tahun Ajaran | : 2026
Baris 3  Semester     | : Gasal
Baris 5  No | NIM | Nama | Nilai Aktivitas Partisipatif | Nilai Hasil Proyek | Nilai Tugas | Nilai Quiz | Nilai UTS | Nilai UAS | Nilai Akhir Angka | Nilai Akhir Huruf
Baris 6+ satu mahasiswa per baris
```

- Judul kolom dicocokkan ke **kode, nama, atau jenis** asesmen RPS: "Nilai UTS" → A1 (UTS Analisis Sistem), "Nilai UAS" → A2 (Proyek/UAS Analisis Sistem). Kolom lain diabaikan.
- NIM dari kelas lain dilewati (contoh: baris 2028IF099).
- Kolom yang cocok ke lebih dari satu asesmen membuat berkas ditolak.
- Pesan hasil menyebut pemetaan kolom ke asesmen yang dipakai.

### E3. Sheet mata kuliah dari workbook asesmen prodi

Lihat sheet `CTH10129` di berkas F. Kolom yang dipakai: `NIM` dan `Nilai Akhir Angka (0,00-100,00)`; kode MK di baris 1. Nilai masuk ke asesmen berkode **NA** / bernama "Nilai Akhir", atau ke satu-satunya asesmen RPS. Workbook berisi banyak sheet: sistem memilih sheet yang kode MK-nya sama dengan kelas.

**Hasil (E1 atau E2) → Rilis → Hitung:**

| CPL | Diukur oleh | Ambang | Lulus ambang | Capaian kelas | Target | Status |
|---|---|---|---|---|---|---|
| CPL-01 | A1 UTS | 70 | 90, 80, 75 → 3 dari 3 | 100% | 75% | Achieved |
| CPL-02 | A2 Proyek/UAS | 65 | 88, 70 → 2 dari 3 (50 tidak) | 66,67% | 80% | Not Achieved → 1 CQI |

Dosen Wali kemudian melihat 2028IF003 bertanda "Perlu perhatian: CPL-02".

---

## F. Workbook asesmen prodi — `F-workbook-asesmen-mini.xlsx`

Ini **bentuk asli prodi** (seperti `Asesmen_CPL_Anonim.xlsx`), bukan template OBELIKS. Konverter mengubahnya menjadi berkas A + C yang sudah terisi (contoh hasilnya: `F2-hasil-konversi-workbook.xlsx`).

| Sheet | Isi | Aturan |
|---|---|---|
| `Mhs-Smt1` sampai `Mhs-Smt4` | Baris 1 `CPL:` + kode CPL per kolom (mulai kolom F); baris 2 `MK:` + kode MK; baris 3 `PAKET:` + bobot; baris 5 judul `NO, NIM, NAMA, SMT, POIN`; **daftar mahasiswa mulai baris 6 di `Mhs-Smt1`** | Keempat sheet wajib ada; bobot > 0 |
| Satu sheet per mata kuliah (contoh `CTH10129`) | Baris 1: jumlah, —, **kode MK**, nama MK, …, `Bobot CPL-01 :`; baris 2: bobot di bawah label itu; baris 3 judul `Ang, Kelas, NIM, Nama Mahasiswa, Semester, Status, Nilai Akhir Angka (…)`; data mulai baris 4 | NIM harus ada di daftar mahasiswa; satu semester per sheet; nilai 0–100; bobot sama dengan tabel di `Mhs-SmtN` |
| NIM | Digit ke-7–8 = tahun angkatan | `24060129001` → angkatan 2029 |

Data contoh: 3 mahasiswa angkatan 2029, CTH101 (semester 1, CPL-01 bobot 3, nilai 85/72/58), CTH102 (semester 2, CPL-01 bobot 1 dan CPL-02 bobot 2, nilai 78/66/90).

**Hasil konversi (F2):** kurikulum `KUR-WB2029`, 2 MK, 2 CPL dengan **pernyataan kosong** (wajib diisi, sel kuning), 3 bobot, 3 mahasiswa, 2 kelas (`CTH10129-A`, `CTH10229-A`), 6 peserta. Pengampu dan perwalian kosong.

**Batas:**
- Konverter tidak mengonversi target, karena workbook tidak memuat target persen.
- Kelas dari F2 memakai periode 2029/2030, yang belum ada di sistem (periode baru tersedia sampai 2026/2027). Periode adalah data di luar aplikasi, jadi bagian data dasar F2 baru bisa diimpor setelah periode itu ada.
- Angkatan yang sudah punya mahasiswa atau kelas di kurikulum lain tidak dapat ditautkan ulang.

---

## Pesan galat yang paling sering muncul

| Pesan | Artinya | Perbaikan |
|---|---|---|
| `kolom … tidak ditemukan di baris 1` | Judul kolom berubah | Salin judul dari template |
| `pernyataan wajib diisi` | Kalimat CPL kosong | Isi kolom pernyataan |
| `kode … sudah terdaftar sebagai "…", n SKS` | MK lama dengan nama atau SKS berbeda | Samakan, atau pakai kode baru |
| `periode "…" tidak dikenal` | Ejaan periode salah, atau periodenya belum ada | Salin dari `Daftar_Periode` |
| `angkatan "…" belum tertaut ke kurikulum ini` | Langkah tautkan angkatan terlewat | Detail kurikulum → Tautkan angkatan |
| `bukan akun Dosen Pengampu/Dosen Wali` | Email bukan akun berperan itu | Salin dari `Daftar_Dosen` |
| `Jumlah bobot asesmen harus 1` | Bobot asesmen tidak berjumlah 1 | Sesuaikan bobot |
| `CPL "…" tidak punya bobot Approved` | CPL tidak ada di `Daftar_CPL` | Pakai CPL dari Daftar_CPL atau minta Kaprodi menambah bobot |
| `skor harus 0–100` | Skor di luar rentang | Perbaiki skor |
| `Berkas untuk mata kuliah X, sedangkan kelas ini Y` | Ekspor SIAP atau sheet MK dari mata kuliah lain | Unggah berkas mata kuliah yang benar |
