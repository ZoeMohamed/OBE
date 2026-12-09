# ANALISIS KEBUTUHAN SISTEM AKTOR KAPRODI

> Disalin dari dokumen pengguna pada 10 Desember 2026. **Acuan utama aktor Kaprodi** untuk implementasi MVP (lihat `KEPUTUSAN-MVP.md` dan `RENCANA-EXECUTOR-KAPRODI.md`).

## 1. Pertanyaan Utama

**Bagaimana CPL mahasiswa dapat diukur?**

Analisis dilakukan menggunakan pendekatan *backward reasoning*, yaitu menurunkan kebutuhan dari hasil yang ingin dicapai dengan pertanyaan:

> "Agar hasil ini dapat dihasilkan, data apa yang harus tersedia terlebih dahulu?"

Penurunan dihentikan ketika mencapai data dasar yang sudah tersedia atau berada di luar kewenangan aktor Kaprodi.

Tujuannya adalah memastikan setiap kebutuhan memiliki alasan yang jelas, bukan sekadar berasal dari daftar fitur aplikasi.

## 2. Logika Penurunan Kebutuhan

Untuk mengukur capaian CPL, sistem membutuhkan dua komponen utama.

### A. Bobot kontribusi mata kuliah terhadap CPL

Bobot diperlukan untuk mengetahui seberapa besar kontribusi suatu mata kuliah terhadap CPL tertentu. Agar bobot dapat ditetapkan, dibutuhkan:

- Mata kuliah yang terdaftar dalam kurikulum.
- CPL yang didefinisikan dalam kurikulum.
- Kurikulum sebagai konteks keduanya.
- Program studi sebagai pemilik data kurikulum dan mata kuliah.

### B. Ambang dan target pencapaian CPL

Ambang dan target dibutuhkan untuk menilai keberhasilan capaian.

- Ambang (*threshold*): menentukan batas minimal penguasaan CPL oleh mahasiswa.
- Target (*target_percent*): menentukan persentase mahasiswa yang diharapkan mencapai ambang tersebut.

Penetapan keduanya membutuhkan CPL dan periode akademik.

**Hasil penurunan:** ditemukan enam kebutuhan yang menjadi tanggung jawab Kaprodi.

## 3. Hasil Penurunan Kebutuhan

| Kode | Kebutuhan Kaprodi | Alasan Kebutuhan |
|---|---|---|
| K-01 | Mengelola kurikulum | CPL dan hubungan mata kuliah membutuhkan konteks kurikulum. |
| K-02 | Mendaftarkan mata kuliah | Mata kuliah diperlukan sebagai sumber kontribusi CPL. SKS digunakan untuk pembagian anggaran poin. |
| K-03 | Memetakan mata kuliah ke kurikulum | Kontribusi CPL harus mengacu pada mata kuliah dalam kurikulum tertentu. |
| K-04 | Membuat CPL | CPL merupakan sasaran yang akan diukur. Tanpa CPL, tidak ada objek pengukuran. |
| K-05 | Menetapkan bobot kontribusi CPL | Menentukan besarnya kontribusi mata kuliah terhadap masing-masing CPL. |
| K-06 | Menetapkan ambang dan target CPL | Menentukan standar keberhasilan pada tingkat mahasiswa dan program studi. |

### 3.1 Bukti Kebutuhan pada Basis Data

| Kode | Tabel | Data Utama |
|---|---|---|
| K-01 | `obe_curriculum` | program_id, code, version, total_points, status |
| K-02 | `obe_course` | program_id, code, name, credits |
| K-03 | `obe_curriculum_course` | curriculum_id, course_id, semester |
| K-04 | `obe_cpl` | curriculum_id, code, statement, status |
| K-05 | `obe_course_cpl_map` | curriculum_course_id, cpl_id, contribution, status |
| K-06 | `obe_outcome_target` | period_id, cpl_id, formula_id, threshold, target_percent |

## 4. Ketergantungan Antar-Kebutuhan

| Kebutuhan | Prasyarat | Alasan Ketergantungan |
|---|---|---|
| K-01 | Program studi | Kurikulum harus dimiliki program studi. |
| K-02 | Program studi | Mata kuliah harus terdaftar pada program studi. |
| K-03 | K-01, K-02 | Hubungan baru dapat dibuat jika kurikulum dan mata kuliah tersedia. |
| K-04 | K-01 | CPL harus menjadi bagian dari kurikulum tertentu. |
| K-05 | K-03, K-04 | Bobot membutuhkan pasangan mata kuliah–kurikulum dan CPL. |
| K-06 | K-04, periode akademik | Target harus mengacu pada CPL dan periode penilaian. |

Urutan logis:

1. Program studi tersedia sebagai data awal.
2. Kaprodi membuat kurikulum (K-01) dan mendaftarkan mata kuliah (K-02).
3. Kaprodi menghubungkan mata kuliah dengan kurikulum (K-03).
4. Kaprodi mendefinisikan CPL dalam kurikulum (K-04).
5. Kaprodi menetapkan bobot kontribusi CPL (K-05) dan ambang serta target CPL (K-06).

## 5. Contoh Konkret Hasil Penurunan

| Kebutuhan | Contoh Hasil |
|---|---|
| Data awal | Program Studi Informatika (PRG01) |
| K-01 | Kurikulum KUR-2020, anggaran 144 poin, status Approved |
| K-02 | Mata kuliah IF001 — Pemrograman, 3 SKS |
| K-03 | IF001 terdaftar pada KUR-2020, semester 1 |
| K-04 | CPL-01 — Menganalisis kebutuhan dan data |
| K-05 | IF001 berkontribusi 0,10 terhadap CPL-01, status Approved |
| K-06 | CPL-01 memiliki ambang 70 dan target 75% pada periode 2020/2021 Ganjil |

## 6. Simulasi Perubahan Data Setelah Setiap Aksi

### 6.1 Keadaan Awal — Data Program Studi

Tabel `obe_program`

| id | code | name |
|---|---|---|
| PRG01 | IF | Informatika |

Data program studi merupakan data awal dan menjadi referensi bagi pembuatan kurikulum serta pendaftaran mata kuliah. Data ini tidak dihitung sebagai aksi Kaprodi.

### 6.2 Aksi 1 (K-01) — Membuat Kurikulum

Tabel `obe_curriculum`

| id | program_id | code | version | total_points | status | owner_id |
|---|---|---|---|---|---|---|
| CUR1 | PRG01 | KUR-2020 | 1 | 144.00 | Approved | U01 |

### 6.3 Aksi 2 (K-02) — Mendaftarkan Mata Kuliah

Tabel `obe_course`

| id | program_id | code | name | credits |
|---|---|---|---|---|
| MK1 | PRG01 | IF001 | Pemrograman | 3 |

### 6.4 Aksi 3 (K-03) — Memasang Mata Kuliah ke Kurikulum

Tabel `obe_curriculum_course`

| id | curriculum_id | course_id | semester |
|---|---|---|---|
| CC1-1 | CUR1 | MK1 | 1 |

### 6.5 Aksi 4 (K-04) — Membuat CPL

Tabel `obe_cpl`

| id | curriculum_id | code | statement | version | status | owner_id |
|---|---|---|---|---|---|---|
| CPL1 | CUR1 | CPL-01 | Menganalisis kebutuhan dan data | 1 | Active | U01 |

### 6.6 Aksi 5 (K-05) — Memberikan Bobot Kontribusi CPL

Tabel `obe_course_cpl_map`

| id | curriculum_course_id | cpl_id | contribution | version | status |
|---|---|---|---|---|---|
| MKCPL1-1-1 | CC1-1 | CPL1 | 0.10 | 1 | Approved |

### 6.7 Aksi 6 (K-06) — Menetapkan Ambang dan Target CPL

Tabel `obe_outcome_target`

| id | period_id | cpl_id | formula_id | target_percent | threshold | set_by |
|---|---|---|---|---|---|---|
| TP1CPL1 | P1 | CPL1 | F1 | 75.00 | 70.00 | U01 |

### 6.8 Keadaan Akhir Basis Data

| Tabel | Jumlah Baris | Sumber |
|---|---|---|
| `obe_program` | 1 | Data awal |
| `obe_curriculum` | 1 | Aksi 1 |
| `obe_course` | 1 | Aksi 2 |
| `obe_curriculum_course` | 1 | Aksi 3 |
| `obe_cpl` | 1 | Aksi 4 |
| `obe_course_cpl_map` | 1 | Aksi 5 |
| `obe_outcome_target` | 1 | Aksi 6 |

### 6.9 Hubungan Data dan Alasan Urutan Aksi

| Aksi | Foreign Key | Mengacu ke Data |
|---|---|---|
| 1 | program_id | Program studi (data awal) |
| 2 | program_id | Program studi (data awal) |
| 3 | curriculum_id | Kurikulum (Aksi 1) |
| 3 | course_id | Mata kuliah (Aksi 2) |
| 4 | curriculum_id | Kurikulum (Aksi 1) |
| 5 | curriculum_course_id | Mata kuliah dalam kurikulum (Aksi 3) |
| 5 | cpl_id | CPL (Aksi 4) |
| 6 | cpl_id | CPL (Aksi 4) |
