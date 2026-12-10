# Walkthrough per Aktor — OBELIKS

Keadaan per 10 Desember 2026, `obe-django`. Dokumen ini menuntun setiap aktor dari login sampai aksinya selesai, dan dapat ditelusuri dari aksi (activity v2, A-xx) ke kebutuhan (K-xx), lalu ke halaman, tombol, dan berkas Excel.

Semua format Excel di sini diambil dari kode importer dan dicocokkan dengan berkas contoh di folder `obe-django/uat/`.

---

## 0. Persiapan

### 0.1 Menjalankan aplikasi untuk uji

```sh
cd /Users/zoemohamed/project/research-system/obe-django
sh uat/jalankan_uat.sh --reset
```

Perintah ini membuat **salinan** basis data (`uat/db-uat.sqlite3`) dan membuka server di http://127.0.0.1:8001. Basis data acuan `db.sqlite3` tidak pernah diubah. Ulangi dengan `--reset` untuk mulai dari awal.

### 0.2 Akun

| Akun | Aktor | Cakupan data |
|---|---|---|
| `kaprodi` | Kaprodi | Seluruh program studi Informatika |
| `gpm` | GPM | Seluruh program studi Informatika |
| `dosen` | Dosen Pengampu | 70 kelas yang ditugaskan |
| `wali` | Dosen Wali | Mahasiswa bimbingan dengan perwalian berlaku (10 mahasiswa angkatan 2026) |
| `mahasiswa` | Mahasiswa | Dirinya sendiri (2020IF001) |
| `admin2` | Superuser (pengelola akademik) | Semua data dan Django Admin |

Login memakai username. Password tidak ditulis di dokumen ini.

### 0.3 Urutan antar aktor

```mermaid
flowchart LR
  A[Kaprodi · data dasar T06<br>Excel mahasiswa, kelas, pengampu, peserta, perwalian] --> D
  K[Kaprodi<br>Excel kerangka + Excel target] --> D[Dosen Pengampu<br>Excel RPS]
  D --> G{GPM<br>verifikasi / kembalikan}
  G -->|kembalikan| D
  G -->|verifikasi| N[Dosen Pengampu<br>Excel nilai → rilis → hitung]
  N --> W[Dosen Wali<br>baca bimbingan]
  N --> M[Mahasiswa<br>baca capaian pribadi]
  N --> Q[GPM<br>baca CQI]
```

### 0.4 Peta lengkap: aksi → halaman → berkas

| Aktor | K | Aksi (activity) | Halaman / route | Tombol | Berkas Excel | Contoh berkas |
|---|---|---|---|---|---|---|
| Kaprodi | K-01–K-05 | A01–A13 Kerangka kurikulum | `/kurikulum/` | Unduh template kerangka → Periksa → Impor | **Kerangka kurikulum** | `uat/template-contoh/A-kerangka-kurikulum.xlsx`; salah: `uat/arsip-excel-lama/kerangka-salah.xlsx` |
| Kaprodi | K-01–K-05, T06 | Konversi workbook asesmen prodi | `/kurikulum/` | Konversi dan unduh | **Workbook asesmen** → satu berkas Kerangka + Data dasar | `uat/template-contoh/F-workbook-asesmen-mini.xlsx` → hasil `F2-hasil-konversi-workbook.xlsx` |
| Kaprodi | K-01–K-05 | Revisi kerangka | `/kurikulum/<id>/edit/` | Simpan sebagai versi baru | — (form browser) | — |
| Kaprodi | — | Tautkan angkatan ke kurikulum | `/kurikulum/<id>/` | Tautkan angkatan | — | — |
| Kaprodi | K-06 | A14 Ambang dan target | `/kurikulum/<id>/` | Unduh template target → Periksa → Impor | **Target CPL** | `uat/template-contoh/B-target-cpl.xlsx` |
| Kaprodi | — | A48–A50 Baca dan telusuri | `/`, `/matriks/`, `/achievement/<id>/` | — | — | — |
| Kaprodi (sementara untuk Bagian Akademik, A-01) | data dasar (T06) | A15–A17 Kelas, pengampu, peserta; mahasiswa; perwalian | `/kurikulum/<id>/` | Unduh template data dasar → Periksa → Impor | **Data dasar kelas** | `uat/template-contoh/C-data-dasar-kelas.xlsx`; salah: `uat/arsip-excel-lama/data-dasar-salah.xlsx` |
| Dosen Pengampu | K-07–K-10 | A18–A23 RPS, CPMK, pemetaan, asesmen | `/classes/<id>/` atau `/classes/<id>/rps/edit/` | Unduh template RPS → Unggah RPS, atau Susun di browser | **RPS kelas** | `uat/template-contoh/D-rps-kelas.xlsx`; salah: `uat/arsip-excel-lama/rps-2028-UAT201-A-salah.xlsx` |
| Dosen Pengampu | K-11 | A24 Ajukan RPS | `/classes/<id>/` | Ajukan versi n | — | — |
| GPM | — | A27–A31 Periksa, kembalikan, verifikasi | `/classes/<id>/` | Verifikasi RPS / Kembalikan untuk diperbaiki | — | — |
| Dosen Pengampu | K-12 | A37–A39 Isi dan periksa nilai | `/classes/<id>/` atau `/classes/<id>/nilai/edit/` | Unduh template nilai → Unggah nilai, atau Isi per mahasiswa | **Nilai kelas** | `uat/template-contoh/E1-nilai-template.xlsx`, `E2-nilai-ekspor-siap.xlsx`; salah: `uat/arsip-excel-lama/nilai-2028-UAT201-A-salah.xlsx` |
| Dosen Pengampu | K-13 | A40–A42 Rilis nilai | `/classes/<id>/` | Rilis semua nilai | — | — |
| Dosen/GPM/Kaprodi | — | A43–A47 Hitung capaian | `/classes/<id>/` | Hitung capaian | — | — |
| GPM | — | A54 Menilai capaian; CQI | `/`, `/cqi/` | — (baca) | — | — |
| Dosen Wali | K-14 | A51 Daftar bimbingan | `/students/` | Filter "Hanya mahasiswa dengan CPL di bawah ambang" | — | — |
| Dosen Wali | K-15 | A51, D09 Capaian dan keputusan | `/students/<nim>/cpl/` | — (baca) | — | — |
| Dosen Wali | — | A52 Saran akademik | — | Di luar sistem | — | — |
| Mahasiswa | — | A53 Capaian pribadi | `/students/<nim>/cpl/` | — (baca) | — | — |

---

## 1. Aturan umum semua berkas Excel

Berlaku untuk template Kerangka, Target, RPS, dan Nilai.

| Aturan | Penjelasan |
|---|---|
| Format | `.xlsx`, maksimal 5 MB |
| Selalu mulai dari template | Unduh template dari halaman yang bersangkutan. Template sudah berisi judul kolom yang benar dan data yang sudah ada. |
| Baris 1 = judul kolom | **Jangan diubah.** Huruf kecil, persis seperti tabel di dokumen ini. Urutan kolom boleh berbeda; namanya tidak boleh. |
| Sheet Petunjuk | Dibaca manusia saja; diabaikan saat impor |
| Sheet rujukan | `Daftar_CPL` (RPS) dan `Asesmen` (Nilai) hanya rujukan; diabaikan saat impor |
| Baris kosong | Dilewati |
| Angka desimal | Titik atau koma (`0.2` atau `0,2`). Teks seperti `NaN` atau `Infinity` ditolak. |
| Semua atau tidak sama sekali | Satu kesalahan membuat seluruh berkas ditolak. Tidak ada data setengah tersimpan. |
| Pesan galat | Menyebut sheet, baris, dan masalahnya; maksimal 30 pesan ditampilkan |
| Periksa (Kaprodi) | Menjalankan pemeriksaan yang sama dengan Impor, tetapi tidak menyimpan apa pun |
| Draft sebagai pratinjau (Dosen) | Hasil unggah selalu Draft; periksa di halaman kelas sebelum mengajukan atau merilis |

---

### 1.1 Set template contoh (semua berkas, data sedikit, sudah diuji)

Folder **`uat/template-contoh/`** berisi satu berkas untuk setiap jenis input. Semuanya dibuat dari pembuat template aplikasi, diisi data contoh yang saling tersambung, dan sudah terbukti diterima bila diimpor berurutan. Spesifikasi setiap kolom (tipe, wajib, aturan, contoh) ada di **[uat/template-contoh/README.md](../../uat/template-contoh/README.md)**.

| No | Berkas | Aktor | Tempat unggah | Isi contoh | Hasil yang diharapkan |
|---|---|---|---|---|---|
| 1 | `A-kerangka-kurikulum.xlsx` | Kaprodi | Kurikulum → Kerangka | KUR-UAT v1: 3 MK, CPL-01/02, 4 bobot | "3 mata kuliah (2 baru, 1 dipakai ulang), 2 CPL, 4 bobot. Status: Approved" |
| 2 | `B-target-cpl.xlsx` | Kaprodi | Detail kurikulum → Target CPL | CPL-01 70/75%, CPL-02 65/80%, periode 2026/2027 GANJIL | "2 target CPL untuk periode 2026/2027 GANJIL" |
| — | (tanpa berkas) | Kaprodi | Detail kurikulum → Angkatan | Tahun 2028 | "Angkatan 2028 berhasil ditautkan" |
| 3 | `C-data-dasar-kelas.xlsx` | Kaprodi | Detail kurikulum → Data dasar | 3 mahasiswa, kelas 2028-UAT201-A, pengampu u2, peserta, wali u4 | "mahasiswa 3 baru; kelas 1 baru; penugasan pengampu 1 baru; peserta kelas 3 baru; perwalian 3 baru" |
| 4 | `D-rps-kelas.xlsx` | Dosen | Kelas → RPS → Unggah RPS | 16 pertemuan, CPMK-1/2, A1 UTS 0,4, A2 Proyek/UAS 0,6 | "RPS versi 1 tersimpan sebagai Draft…", lalu Ajukan dan GPM Verifikasi |
| 5 | `E1-nilai-template.xlsx` **atau** `E2-nilai-ekspor-siap.xlsx` | Dosen | Kelas → Nilai → Unggah nilai | 90/88, 80/70, 75/50 | "6 baru" (E2 juga: "Nilai UTS" → A1, "Nilai UAS" → A2; 1 NIM dilewati) |
| — | (tanpa berkas) | Dosen | Kelas → Rilis, lalu Hitung capaian | — | CPL-01 100% Achieved; CPL-02 66,67% Not Achieved; 1 CQI |
| 6 | `F-workbook-asesmen-mini.xlsx` | Kaprodi | Kurikulum → Dari workbook | Workbook prodi mini: 3 mahasiswa angkatan 2029, 2 MK | Mengunduh berkas seperti `F2-hasil-konversi-workbook.xlsx` (A + C terisi; pernyataan CPL wajib dilengkapi) |

Berkas versi salah untuk latihan penolakan ada di `uat/arsip-excel-lama/` (`kerangka-salah`, `data-dasar-salah`, `rps-2028-UAT201-A-salah`, `nilai-2028-UAT201-A-salah`). Untuk membuat ulang set ini:

```sh
sqlite3 -readonly db.sqlite3 ".backup '/tmp/salinan.sqlite3'"
DJANGO_SQLITE_PATH=/tmp/salinan.sqlite3 .venv/bin/python uat/buat_template_contoh.py
```

---

## 2. Kaprodi

Kebutuhan: K-01 sampai K-06 (`docs/iconix/analisis-kebutuhan-kaprodi.md`). Naskah UAT lengkap: `uat/UAT-kaprodi.md`.

### 2.1 Langkah

| No | Aksi | Yang dilakukan | Hasil |
|---|---|---|---|
| 1 | Login | `kaprodi` → menu **Kurikulum** | Daftar kurikulum program studi |
| 2 | K-01–K-05 | **Unduh template kerangka**, isi 4 sheet | Berkas `Petunjuk, Kurikulum, MataKuliah, CPL, Bobot` |
| 3 | Periksa | Pilih berkas, tekan **Periksa** | Ringkasan apa yang akan disimpan; belum ada yang tersimpan |
| 4 | Impor | Tekan **Impor** | Pindah ke detail kurikulum; status **Approved**; bagian K-01 sampai K-06 tampil |
| 5 | Tautkan angkatan | Di detail, **Tautkan angkatan** | Angkatan memakai kurikulum ini |
| 6 | K-06 | **Unduh template target**, isi kolom periode, **Periksa**, lalu **Impor** | Tabel K-06 berisi ambang dan target per CPL per periode |
| 7 | Revisi | **Edit kerangka** → **Simpan sebagai versi baru** | Versi baru; versi lama tidak berubah |

Data yang sudah diimpor tidak diubah. Perubahan selalu menjadi versi baru (kode sama, versi naik). Target yang sudah ada tidak bisa ditimpa.

### 2.2 Format Excel "Kerangka kurikulum" (K-01 sampai K-05)

Unduh dari `/kurikulum/` → **Unduh template kerangka**. Contoh benar: `uat/template-contoh/A-kerangka-kurikulum.xlsx`.

**Sheet `Kurikulum`** (K-01): tepat satu baris.

| kode | versi | anggaran_poin |
|---|---|---|
| KUR-UAT | 1 | 144 |

- `kode` wajib.
- `versi` bilangan bulat ≥ 1; pasangan kode + versi belum pernah dipakai.
- `anggaran_poin` > 0; kosong berarti 144.

**Sheet `MataKuliah`** (K-02, K-03)

| kode | nama | sks | semester |
|---|---|---|---|
| IF001 | Pemrograman | 3 | 1 |
| UAT201 | Uji Analisis Sistem | 3 | 3 |
| UAT202 | Uji Proyek Perangkat Lunak | 4 | 5 |

- `kode` unik di berkas.
- `nama` wajib.
- `sks` bilangan bulat > 0.
- `semester` 1–8.
- Kode yang sudah terdaftar di program studi dipakai ulang, **asalkan nama dan SKS sama**.

**Sheet `CPL`** (K-04)

| kode | pernyataan |
|---|---|
| CPL-01 | Menganalisis kebutuhan dan data |
| CPL-02 | Merancang dan membangun solusi … |

- `kode` unik, `pernyataan` wajib.

**Sheet `Bobot`** (K-05)

| kode_mk | kode_cpl | bobot | alasan |
|---|---|---|---|
| IF001 | CPL-02 | 0.1 | Latihan membangun program |
| UAT201 | CPL-01 | 0.15 | Analisis kebutuhan adalah inti … |
| UAT201 | CPL-02 | 0.05 | Sebagian tugas berupa rancangan … |

- `kode_mk` harus ada di sheet MataKuliah, dan `kode_cpl` harus ada di sheet CPL.
- `bobot` > 0, maksimal 8 angka di belakang koma.
- `alasan` wajib.
- Satu pasangan MK–CPL hanya sekali.
- CPL tanpa baris Bobot boleh, tetapi muncul peringatan.

**Contoh salah** (`uat/arsip-excel-lama/kerangka-salah.xlsx`): versi 0, IF001 dengan 4 SKS (padahal terdaftar 3 SKS), semester 9, pernyataan CPL kosong, bobot 0, dan CPL-99. Keenam kesalahan itu dilaporkan sekaligus, dan tidak ada yang tersimpan.

### 2.3 Format Excel "Target CPL" (K-06)

Unduh dari detail kurikulum → **Unduh template target**. Template sudah berisi semua CPL kurikulum itu. Contoh: `uat/arsip-excel-lama/target-uat.xlsx`.

**Sheet `Target`**

| kode_cpl | periode | ambang | target |
|---|---|---|---|
| CPL-01 | 2026/2027 GANJIL | 70 | 75 |
| CPL-02 | 2026/2027 GANJIL | 65 | 80 |

- `kode_cpl` adalah CPL dari kurikulum tersebut.
- `periode` ditulis **persis** seperti daftar di sheet Petunjuk (contoh: `2026/2027 GANJIL`). Baris dengan periode kosong dilewati.
- `ambang` (nilai minimal per mahasiswa) dan `target` (persen mahasiswa yang harus mencapai ambang) berupa angka 0–100.
- Satu CPL hanya punya satu target per periode, dan target yang sudah ada tidak diubah.
- Program studi harus punya kebijakan formula yang berlaku pada periode itu.

### 2.4 Jalan pintas: konversi workbook asesmen prodi

Bila prodi sudah punya workbook asesmen (contoh: `Asesmen_CPL_Anonim.xlsx`, berisi sheet `Mhs-Smt1..4` dan satu sheet per mata kuliah), Kaprodi tidak perlu mengetik kerangka dan data dasar dari nol.

| No | Yang dilakukan | Hasil |
|---|---|---|
| 1 | `/kurikulum/` → bagian **Konversi workbook asesmen prodi** → pilih program studi dan workbook → **Konversi dan unduh** | Satu berkas `kerangka-dan-data-dasar-angkatan-<tahun>.xlsx`. **Belum ada yang disimpan.** |
| 2 | Buka berkas, lengkapi **sel kuning**: kode kurikulum, **pernyataan CPL** (dikosongkan), dan SKS bila ditebak | Sheet Petunjuk berisi langkah dan catatan, misalnya MK yang muncul di dua sheet |
| 3 | Unggah berkas itu ke **Impor kerangka kurikulum** → Periksa → Impor | Kurikulum, MK, CPL, dan bobot tersimpan. Bila pernyataan CPL belum diisi, Periksa menolak. |
| 4 | Di halaman kurikulum baru: **Tautkan angkatan** sesuai tahun workbook | — |
| 5 | Isi sheet `Pengampu` dan `Perwalian` (boleh menyusul), lalu unggah **berkas yang sama** ke **Impor data dasar kelas** | Mahasiswa, kelas (kode = nama sheet + huruf kelas, misalnya `PBO23-A`), dan peserta tersimpan |
| 6 | Impor target CPL seperti biasa | — |
| 7 | Dosen: RPS kelas dengan satu asesmen `NA` "Nilai Akhir" → setelah Verified, **Unggah nilai** memakai workbook asli | Sistem mengambil sheet mata kuliah kelas itu sendiri (bagian 4.4) |

Isi yang diambil dari workbook dan isi yang tidak:

| Dari workbook | Tidak ada di workbook (harus dilengkapi) |
|---|---|
| Kode dan nama MK, semester, CPL, bobot MK→CPL | Kode dan versi kurikulum, **pernyataan CPL**, SKS (ditebak dari bobot bila MK belum terdaftar) |
| Mahasiswa (NIM, nama, angkatan), kelas A–D per MK per periode, peserta | Email mahasiswa (dibuat dari NIM), **dosen pengampu**, **dosen wali**, ambang dan target |
| Nilai akhir MK | Tidak dikonversi; dosen mengunggahnya per kelas |

Batas: angkatan yang sudah punya mahasiswa atau kelas di kurikulum lain tidak dapat ditautkan ke kurikulum baru (langkah 4 ditolak). Contohnya angkatan 2022 di basis data acuan, yang sudah diimpor lewat jalur lama. Hal ini tertulis sebagai PERHATIAN di sheet Petunjuk.

Hasil uji pada workbook asli: 30 MK, 11 CPL, 35 bobot, 185 mahasiswa, 126 kelas, 4.985 peserta. Kerangka berhasil diimpor setelah pernyataan CPL diisi.

---

## 3. Data dasar kelas (BPMN T06)

Dijalankan **Kaprodi**, yang sementara menggantikan Bagian Akademik (asumsi A-01), dari halaman detail kurikulum. Tidak ada lagi input data dasar lewat Django Admin.

### 3.1 Langkah

| No | Yang dilakukan | Hasil |
|---|---|---|
| 1 | Di `/kurikulum/<id>/`, **Tautkan angkatan** yang akan memakai kurikulum ini (contoh: 2028) | Angkatan tertaut |
| 2 | **Unduh template data dasar**, isi sheet yang diperlukan | Berkas dengan 5 sheet isian dan 4 sheet rujukan |
| 3 | Pilih berkas, tekan **Periksa** | Ringkasan "mahasiswa n baru; kelas n baru; …"; belum ada yang tersimpan |
| 4 | Tekan **Impor** | Tabel **Data dasar kelas (T06)** di halaman yang sama menampilkan kelas, jumlah pengampu, dan peserta; kode kelas menaut ke halaman kelas |

Setelah impor:
- kelas langsung muncul di **Kelas & RPS** akun dosen pengampu beserta tombolnya;
- NIM peserta muncul di template nilai;
- mahasiswa bimbingan muncul di **Mahasiswa & CPL** akun wali.

Aturannya: hanya menambah. Data yang sudah ada dan sama dilewati (impor ulang aman). Tidak ada data yang diubah atau dihapus. Perwalian yang bertumpuk dengan perwalian yang masih berlaku ditolak.

### 3.2 Format Excel "Data dasar kelas"

Contoh benar: `uat/arsip-excel-lama/data-dasar-uat.xlsx` (untuk KUR-UAT versi 1, angkatan 2028). Contoh salah: `uat/arsip-excel-lama/data-dasar-salah.xlsx`.

**Sheet `Mahasiswa`**

| nim | nama | email | angkatan |
|---|---|---|---|
| 2028IF001 | Mahasiswa UAT 1 | mhs20281@example.invalid | 2028 |

- `nim` unik di berkas. NIM yang sudah terdaftar dipakai ulang tanpa diubah (harus program dan angkatan yang sama).
- Mahasiswa baru: `nama` wajib, `email` unik, `angkatan` harus tertaut ke kurikulum ini.
- Mahasiswa dibuat sebagai identitas akademik, **tanpa akun login**.

**Sheet `Kelas`**

| kode_kelas | kode_mk | periode | angkatan |
|---|---|---|---|
| 2028-UAT201-A | UAT201 | 2026/2027 GANJIL | 2028 |

- `kode_kelas` unik.
- `kode_mk` dari sheet `Daftar_MK`.
- `periode` persis seperti sheet `Daftar_Periode`.
- `angkatan` dari sheet `Daftar_Angkatan`.

**Sheet `Pengampu`**

| kode_kelas | email_dosen |
|---|---|
| 2028-UAT201-A | u2@example.invalid |

- `kode_kelas` dari sheet Kelas atau kelas kurikulum ini yang sudah ada.
- `email_dosen` adalah akun berperan **Dosen Pengampu** di program studi (sheet `Daftar_Dosen`).

**Sheet `Peserta`**

| kode_kelas | nim |
|---|---|
| 2028-UAT201-A | 2028IF001 |

- `nim` dari sheet Mahasiswa atau mahasiswa program studi yang sudah terdaftar.

**Sheet `Perwalian`**

| nim | email_wali | mulai | selesai |
|---|---|---|---|
| 2028IF001 | u4@example.invalid | 2026-08-01 | |

- `email_wali` adalah akun berperan **Dosen Wali**.
- `mulai` wajib berupa tanggal; `selesai` boleh kosong (perwalian masih berlaku).

**Sheet rujukan** (tidak dibaca saat impor): `Daftar_MK`, `Daftar_Periode`, `Daftar_Angkatan`, `Daftar_Dosen`.

**Masih di luar aplikasi:**
- pembuatan **akun login** dan peran dosen atau mahasiswa (dosen dan wali harus sudah punya akun);
- impor workbook asesmen historis (bagian 3.3).

### 3.3 Impor workbook asesmen historis (terminal)

| Data | Cara |
|---|---|
| Nilai historis dari workbook asesmen | `manage.py import_cpl_workbook <berkas>` (dry-run), lalu `--apply` |

#### Format workbook asesmen historis (data nyata)

Berkas: `~/Downloads/Asesmen_CPL_Anonim.xlsx` (di luar repo). Penjelasan lengkap ada di `WORKBOOK_IMPORT.md`. Formatnya bawaan prodi, bukan template OBELIKS.

| Sheet | Isi yang dibaca importer |
|---|---|
| `Mhs-Smt1` sampai `Mhs-Smt4` | Daftar mahasiswa (kolom B NIM, C nama) dan tabel bobot CPL per semester |
| Satu sheet per mata kuliah | Baris berlabel "BOBOT CPL" berisi bobot MK→CPL; baris data: B kelas, C NIM, D nama, E semester, G nilai akhir |

Importer menyimpan hasilnya di tabel `Imported*`, terpisah dari RPS, CPMK, dan nilai asesmen. Impor ini dijalankan sekali oleh pengelola, bukan oleh aktor lewat browser.

---

## 4. Dosen Pengampu

Kebutuhan: K-07 sampai K-13 (`docs/iconix/analisis-kebutuhan-dosen-pengampu.md`). Naskah UAT: `uat/UAT-dosen-pengampu.md`. Trace implementasi: `docs/implementation/2026-12-10-dosen-pengampu.md`.

### 4.1 Langkah

| No | K | Yang dilakukan | Hasil |
|---|---|---|---|
| 1 | — | Login `dosen` → **Kelas & RPS** → pilih kelas (contoh: 2026-IF006-A, K66) | Halaman kelas dengan 6 penanda langkah |
| 2 | K-07–K-10 | **Cara A:** Unduh template RPS → isi → **Unggah RPS**. **Cara B:** **Susun di browser** (opsional: muat RPS kelas lain yang Anda ampu pada MK dan kurikulum sama) | RPS versi baru berstatus **Draft**, berisi tabel CPMK, pemetaan, asesmen, dan pertemuan |
| 3 | K-11 | **Ajukan versi n** | Status Submitted; unggah dan editor RPS ditutup sampai GPM memutuskan |
| 4 | — | (GPM, bagian 5) Verifikasi atau Kembalikan | Bila dikembalikan: catatan tampil di **Riwayat review RPS**; ulangi langkah 2 |
| 5 | K-12 | **Cara A:** Unduh template nilai → isi → **Unggah nilai**. **Cara B:** **Isi per mahasiswa** (per mahasiswa) | Nilai Draft (oranye) di tabel Nilai mahasiswa |
| 6 | K-13 | **Rilis semua nilai** | Semua nilai Released dan terkunci. Satu gagal berarti semua batal. |
| 7 | — | **Hitung capaian** | Tabel Hasil perhitungan; tautan **Jejak** ke asal nilai |

### 4.2 Format Excel "RPS kelas" (K-07 sampai K-10)

Unduh dari halaman kelas → **Unduh template RPS**. Template sudah terisi dari RPS terbaru kelas itu. Setiap unggahan yang lolos menjadi versi baru berstatus Draft. Unggahan ditolak bila RPS sedang Submitted.

**Sheet `RPS`** (K-07)

| judul |
|---|
| RPS Jaringan Komputer 2026/2027 |

**Sheet `Pertemuan`** (K-07): **tepat 16 baris**, minggu 1–16, tanpa ganda.

| minggu | materi | metode | menit |
|---|---|---|---|
| 1 | Jaringan Komputer: tahap 1 | Praktik dan diskusi | 100 |
| … | … | … | … |
| 16 | Jaringan Komputer: tahap 16 | Praktik dan diskusi | 100 |

- `materi` dan `metode` wajib; `menit` bilangan bulat > 0.

**Sheet `CPMK`** (K-08)

| kode | pernyataan | ranah_bloom | level_bloom |
|---|---|---|---|
| CPMK-1 | Menganalisis prinsip Jaringan Komputer | Cognitive | 4 |
| CPMK-2 | Menghasilkan dan mengevaluasi solusi Jaringan Komputer | Cognitive | 6 |

- `kode` unik; `pernyataan` dan `ranah_bloom` wajib; `level_bloom` 1–6.
- CPMK milik mata kuliah. Bila pernyataan atau Bloom berubah, sistem membuat versi CPMK baru; versi lama tidak diubah.

**Sheet `CPMK_CPL`** (K-09)

| kode_cpmk | kode_cpl | kontribusi | alasan |
|---|---|---|---|
| CPMK-1 | CPL-01 | 0.9 | Pemetaan kompetensi per RPS |
| CPMK-2 | CPL-01 | 0.1 | Pemetaan kompetensi per RPS |
| CPMK-1 | CPL-02 | 0.55 | … |

- `kode_cpmk` harus ada di sheet CPMK.
- `kode_cpl` **hanya** CPL yang tercantum di sheet `Daftar_CPL`, yaitu CPL dengan bobot Approved dari Kaprodi untuk mata kuliah ini.
- `kontribusi` > 0.
- Setiap CPMK minimal dipetakan ke satu CPL, dan satu pasangan hanya sekali.
- `alasan` boleh kosong.

**Sheet `Asesmen`** (K-10)

| kode | nama | jenis | bobot | skor_maks | batas_waktu |
|---|---|---|---|---|---|
| A1 | Tugas Jaringan Komputer | Test | 0.2 | 100 | 2027-02-22 16:00 |
| A2 | UTS Jaringan Komputer | Test | 0.2 | 100 | 2027-03-22 16:00 |
| A3 | Proyek/UAS Jaringan Komputer | Project | 0.6 | 100 | 2027-05-17 16:00 |

- `kode` unik; `nama` dan `jenis` wajib.
- `bobot` > 0 dan ≤ 1, dengan **jumlah semua bobot = 1**.
- `skor_maks` > 0.
- `batas_waktu` berupa tanggal Excel atau dikosongkan (kosong berarti akhir periode kelas).

**Sheet `Asesmen_CPMK`** (K-10)

| kode_asesmen | kode_cpmk | bobot |
|---|---|---|
| A1 | CPMK-1 | 1 |
| A2 | CPMK-1 | 1 |
| A3 | CPMK-2 | 1 |

- Setiap asesmen dipetakan ke CPMK dengan **jumlah bobot per asesmen = 1**.
- Setiap CPMK harus diukur minimal oleh satu asesmen.

**Sheet `Daftar_CPL`**: rujukan saja (`kode_cpl`, `pernyataan`, `bobot_mk_dari_kaprodi`), tidak dibaca saat impor.

Otomatis dibuat sistem: satu **rubrik bawaan** per asesmen (kriteria "Skor total", skor maks = skor maks asesmen). Status CPMK, pemetaan, dan asesmen langsung aktif; persetujuan berada di tingkat RPS melalui verifikasi GPM.

**Contoh salah** (`uat/arsip-excel-lama/rps-K66-salah.xlsx`): bobot A1 = 0,1 sehingga jumlahnya 0,9, dan ada CPL-99 di CPMK_CPL. Keduanya dilaporkan, dan versi RPS tidak bertambah.

### 4.3 Format Excel "Nilai kelas" (K-12)

Unduh dari halaman kelas → **Unduh template nilai**. Template baru tersedia setelah RPS **Verified**. Isinya NIM peserta dan kode asesmen RPS Verified terbaru, beserta nilai yang sudah ada.

**Sheet `Nilai`**

| nim | nama | A1 | A2 | A3 |
|---|---|---|---|---|
| 2026IF001 | Mahasiswa Demo 2026-01 | 94 | 92 | 90 |
| 2026IF002 | Mahasiswa Demo 2026-02 | 80 | 78 | 85 |
| … | … | … | … | … |

- Kolom pertama harus `nim`; kolom `nama` diabaikan.
- Kolom selanjutnya adalah **kode asesmen** RPS Verified. Kode lain ditolak.
- NIM harus peserta kelas, tanpa ganda.
- Skor antara 0 dan `skor_maks` asesmen; sel kosong dilewati.
- Nilai yang sudah **Released tidak diubah** (dilaporkan sebagai "sudah Released dan terkunci").
- Hasilnya Draft. Mengunggah ulang mengoreksi nilai Draft pada percobaan yang sama.

**Sheet `Asesmen`**: rujukan (`kode`, `nama`, `skor_maks`), tidak dibaca.

**Contoh:**
- `uat/arsip-excel-lama/nilai-K66-uat.xlsx` berisi nilai 10 mahasiswa. Angka harapannya ada di `uat/UAT-dosen-pengampu.md`, misalnya CPL-01 2026IF001 = 92,70.
- `uat/arsip-excel-lama/nilai-K66-salah.xlsx` berisi skor 150 untuk 2026IF001 A1, sehingga ditolak dan tidak ada nilai tersimpan.

### 4.4 Format luar yang juga diterima tombol "Unggah nilai"

Sistem mengenali bentuk berkas secara otomatis. Template OBELIKS dikenali dari sheet `Nilai`; selain itu sistem mencari baris judul yang memuat `NIM`.

| Bentuk | Ciri | Cara nilai dibaca |
|---|---|---|
| **Ekspor SIAP** | Baris atas `Mata Kuliah : KODE - Nama` (`Tahun Ajaran`, `Semester`); baris judul berisi `NIM` dan kolom komponen | Judul kolom dicocokkan ke **kode, nama, atau jenis** asesmen RPS. Contoh: "Nilai UTS" → asesmen bernama "UTS …"; "Nilai UAS" → "Proyek/UAS …". Kolom yang tidak cocok diabaikan. |
| **Sheet MK workbook asesmen** (contoh: `PBO23` di `Asesmen_CPL_Anonim.xlsx`) | Baris 1 berisi kode MK; baris judul berisi `Kelas`, `NIM`, `Nilai Akhir Angka (0,00-100,00)` | `Nilai Akhir Angka` masuk ke asesmen berkode `NA` atau bernama "Nilai Akhir", atau ke satu-satunya asesmen RPS. Workbook berisi banyak sheet: sistem memilih sheet yang kode MK-nya sama dengan kelas. Bila ada dua (misalnya JK22 dan JK23), dipilih yang kolom Semester-nya sesuai periode kelas. |

Aturan bersama:
- NIM yang bukan peserta kelas ini **dilewati**, bukan ditolak, karena satu berkas memuat beberapa kelas.
- Kode MK di berkas harus sama dengan kelas. Bila berbeda, berkas ditolak.
- Kolom yang cocok ke lebih dari satu asesmen membuat berkas ditolak.
- Pesan hasil menyebut format yang dikenali dan kolom → asesmen yang dipakai. Nilai tetap Draft untuk diperiksa sebelum dirilis.

Contoh: `uat/arsip-excel-lama/nilai-siap-2028-UAT201-A.xlsx`. Pembaca sheet MK sudah dicoba pada workbook asli 40 sheet (PBO23, JK22, JK23, MEP22) dengan sheet terpilih benar.

Batas saat ini:
- Rubrik dengan banyak kriteria belum didukung.
- Ekspor SIAP dibentuk dari kode pembaca di GIBS. Perlu dicocokkan ulang dengan berkas SIAP asli begitu tersedia.

---

## 5. GPM

Tidak ada berkas Excel. Semua aksi berupa tombol atau baca.

| No | Aksi | Yang dilakukan | Hasil |
|---|---|---|---|
| 1 | Login | `gpm` → **Kelas & RPS** → kelas yang RPS-nya Submitted | Tombol **Verifikasi versi n** dan formulir **Kembalikan** |
| 2 | A31 Verifikasi | Tekan **Verifikasi versi n** | Verified. Ditolak bila GPM adalah penyusun RPS, atau bila isi RPS tidak lengkap. |
| 3 | A28 Kembalikan | Isi **kotak catatan perbaikan** (wajib, ≤ 4000 karakter), tekan **Kembalikan** | Kembali Draft; catatan tercatat di **Riwayat review RPS** |
| 4 | Hitung | **Hitung capaian** (tersedia juga bagi GPM) | Snapshot capaian kelas |
| 5 | A54 Baca capaian | Dashboard, matriks, jejak | — |
| 6 | CQI | Menu **Tindak Lanjut CQI** | Baca saja. Penutupan CQI masih lewat Django Admin. |

Keputusan diambil atas versi yang sedang dilihat. Bila dosen sudah menyimpan versi lain, keputusan ditolak dengan pesan "Versi RPS berubah".

---

## 6. Dosen Wali

Tidak ada berkas Excel. Kebutuhan: K-14 dan K-15 (`docs/iconix/analisis-kebutuhan-dosen-wali.md`). Trace implementasi: `docs/implementation/2026-12-10-dosen-wali.md`.

| No | K | Yang dilakukan | Hasil |
|---|---|---|---|
| 0 | — | Supaya ada angka, jalankan dulu alur Dosen Pengampu sampai **Hitung capaian** di K66 | Bimbingan aktif punya capaian |
| 1 | K-14 | Login `wali` → **Mahasiswa & CPL** | 10 bimbingan aktif dengan kolom **Status CPL** (Belum ada capaian / Perlu perhatian: CPL… / Semua CPL ≥ ambang) dan CPL terendah |
| 2 | K-14 | Centang **Hanya mahasiswa dengan CPL di bawah ambang** | Contoh: 2026IF007 dan 2026IF010 tampil, 2026IF001 tidak |
| 3 | K-15 | Klik mahasiswa | Radar CPL, ringkasan **Perlu perhatian**, lencana ambang per CPL, mata kuliah pembentuk |
| 4 | A52 | Memberi saran | Di luar sistem |

Batas: mahasiswa di luar bimbingan → 404; CQI → 403; halaman kelas tanpa tabel nilai dan tanpa tombol.

---

## 7. Mahasiswa

Tidak ada berkas Excel.

| No | Aksi | Yang dilakukan | Hasil |
|---|---|---|---|
| 1 | Login | `mahasiswa` (2020IF001) | Menu yang sama, dengan data terbatas pada dirinya |
| 2 | A53 | **Mahasiswa & CPL** → dirinya | Radar CPL pribadi, ringkasan ambang, mata kuliah pembentuk |
| 3 | Kelas | **Kelas & RPS** → kelas yang diikuti | RPS (CPMK, asesmen, bobot, pertemuan) dan bagian **Nilai saya**: skor asesmen miliknya yang sudah **Released**; yang belum dirilis tertulis "Belum dirilis". Nilai teman dan nilai Draft tidak tampil. |

Batas: mahasiswa lain → 404; CQI dan template → 403.

---

## 8. Referensi format di luar OBELIKS

| Referensi | Lokasi | Dipakai untuk |
|---|---|---|
| GIBS: ekspor nilai SIAP | `gibsteam/frontend/src/views/Kurikulum/NilMatkul.vue` (baris 499–660) | Pola **unggah file dari sistem akademik apa adanya**. Baris 1–3: `Mata Kuliah : KODE - Nama`, `Tahun Ajaran : 2020`, `Semester : Gasal`. Baris judul memuat `NIM` dan `Nilai Akhir Angka`, dengan komponen Aktivitas Partisipatif 10%, Hasil Proyek 40%, Tugas 10%, Quiz 10%, UTS 15%, UAS 15%. **Sudah didukung OBELIKS** lewat tombol Unggah nilai (bagian 4.4); masih perlu dicocokkan dengan berkas SIAP asli. |
| GIBS: template mahasiswa | `gibsteam/frontend/src/views/Kurikulum/Mahasiswa.vue` (baris 315–360) | Pola **unduh template → isi → unggah** dengan sheet Petunjuk. Pola inilah yang diikuti template OBELIKS. |
| Workbook asesmen historis | `WORKBOOK_IMPORT.md` | Bagian 3.1 |

---

## 9. Ringkasan berkas per aktor

| Aktor | Berkas yang diunggah | Diunduh dari | Kapan |
|---|---|---|---|
| Kaprodi | Kerangka kurikulum (`Kurikulum`, `MataKuliah`, `CPL`, `Bobot`) | `/kurikulum/` | Sekali per versi kurikulum |
| Kaprodi | Target CPL (`Target`) | `/kurikulum/<id>/` | Setiap periode |
| Dosen Pengampu | RPS kelas (`RPS`, `Pertemuan`, `CPMK`, `CPMK_CPL`, `Asesmen`, `Asesmen_CPMK`) | `/classes/<id>/` | Awal semester; ulangi untuk revisi |
| Dosen Pengampu | Nilai kelas (`Nilai`) | `/classes/<id>/` | Setelah RPS Verified, sepanjang semester |
| Kaprodi | Data dasar kelas (`Mahasiswa`, `Kelas`, `Pengampu`, `Peserta`, `Perwalian`) | `/kurikulum/<id>/` | Awal semester |
| Pengelola | Workbook historis lewat terminal | — | Sekali |
| GPM, Dosen Wali, Mahasiswa | Tidak ada | — | — |
