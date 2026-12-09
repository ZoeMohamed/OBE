# 40 — Room DOSEN WALI

Keadaan per 10 Desember 2026. **Baca dulu** `00-INDUK.md` §1 (pengguna), §2 (batasan), §15 (koordinasi). Rujukan "INDUK §n" menunjuk ke berkas itu.

Belum ada room khusus Dosen Wali sebelumnya.

**Keadaan singkat:**
- Aktor ini hanya **membaca**. Halamannya sudah ada (ADA).
- Analisis kebutuhan, use case, dan diagram ICONIX **belum ada**.
- Masalah terbesarnya: **H01**, kebocoran data impor (INDUK §10.6).

---

## 1. Peran dan batas

- **Tanggung jawab** (SRS 3): memantau capaian CPL mahasiswa bimbingan. **Keputusan:** saran akademik dan perhatian pada CPL rendah.
- **Pemisahan peran:**
  - Wali tidak menerima temuan CQI internal (`/cqi/` ditolak).
  - Wali tidak melihat nilai teman sekelas di halaman kelas.
- **Cakupan data** (`obe/permissions.py`): mahasiswa dengan perwalian aktif (`StudentAdvisor.advisor = wali`, `starts_on ≤ hari ini`, `ends_on` kosong atau ≥ hari ini).
- **Data perwalian:**
  - Disiapkan Admin Akademik (LUAR).
  - Di basis data: 70 baris, semuanya milik U04 (akun `wali`). Akun ini melihat 10 mahasiswa di halaman pertama daftar.
- **Dasar SRS:** 3, 5.5 (agregasi), 8.3 (detail mahasiswa), dan `00-penurunan-kebutuhan.md` kebutuhan 12 ("Kaprodi, Dosen Wali, Mahasiswa: lihat nilai CPL mahasiswa"; ini tujuan, bukan prasyarat).

## 2. Aksi di activity v2

| ID | Aksi | Realisasi di kode |
|---|---|---|
| A51 | Membaca capaian CPL mahasiswa bimbingan | **ADA**: `/students/` (daftar mahasiswa bimbingan), `/students/<nim>/cpl/` (radar, nilai, cakupan, mata kuliah pembentuk) |
| (keputusan) | Ada CPL di bawah ambang? | Dibaca dari detail mahasiswa |
| A52 | Memberi saran akademik | **LUAR** (catatan di activity: "Dilakukan di luar sistem") |

Wali juga bisa membuka dashboard dan matriks (semua pengguna yang login), serta halaman kelas tanpa nilai dan tanpa tombol (UAT P4).

## 3. Kebutuhan

**Belum dianalisis.** Usulan:
- Nomor dilanjutkan setelah GPM, sesuai INDUK §7.
- Metode penelusuran berangkat dari halaman yang dibaca wali. Detail mahasiswa membaca `Achievement` (jalur resmi) atau `ImportedCplMeasurement` (jalur impor), lalu dibatasi `StudentAdvisor`.

Pertanyaan kunci untuk analisis:
- Apakah kebutuhan wali cukup "melihat capaian mahasiswa bimbingan"?
- Atau juga "melihat daftar mahasiswa yang CPL-nya di bawah ambang" (belum ada sebagai daftar khusus)?

## 4. Use case

**Belum ada.** `02-spesifikasi-use-case.md` menyebut wali sebagai "pembaca tambahan atas hasil yang sama" (di luar lingkup inti).

Kandidat use case:
- **Lihat capaian CPL mahasiswa bimbingan** (ADA).
- Opsional: **Daftar mahasiswa bimbingan dengan CPL di bawah ambang** (belum ada; kecil).

## 5. Artefak ICONIX

| Artefak | Keadaan |
|---|---|
| Analisis kebutuhan, use case, robustness, sequence, class | Belum |
| Activity | Tercakup di activity v2 (INDUK §6): A51 → keputusan → A52 → selesai sendiri |

Robustness dan sequence untuk use case baca mengikuti halaman yang sudah ada:
- Boundary: Daftar Mahasiswa Bimbingan, Detail Capaian Mahasiswa.
- Entity: Student, StudentAdvisor, Achievement (atau ImportedCplMeasurement), Cpl.

## 6. Implementasi

| Hal | Keadaan |
|---|---|
| Daftar mahasiswa | `views.students`, dibatasi `students_for()`; pencarian NIM atau nama; 20 per halaman |
| Detail mahasiswa | `views.student_cpl_detail`: **profil impor dulu** (`build_imported_student_profile`), baru profil resmi (`build_student_cpl_profile`) |
| Dashboard dan matriks | Terbuka untuk semua pengguna yang login; ada tanda `is_privileged_dashboard` |
| CQI | Ditolak untuk wali |
| Bukti CQI bertanda InternalQA | Ditolak untuk wali |

Temuan yang langsung menyangkut wali (INDUK §10.6):

| ID | Temuan | Dampak bagi wali |
|---|---|---|
| **H01** | Matriks dan dashboard dataset impor tidak dibatasi hak pengguna. Mahasiswa yang berhak 1 baris mendapat 185. **Masih terjadi 10 Des.** | Wali bisa melihat mahasiswa di luar bimbingannya lewat `/matriks/` sumber impor. Perbaikan: batasi query sumber di `imported_dashboard_snapshot()` dan `matrix` sesuai `students_for()`, lalu tambahkan tes multi-aktor. |
| T-01 | Detail mahasiswa memakai poin bulat: 2026IF001 CPL-01 = 92,25, sedangkan snapshot kelas = 92,70 | Angka yang dibaca wali berbeda dari angka kelas |
| T-02 | Detail mendahulukan profil impor; pilihan sumber di dashboard tidak ikut | Wali bisa melihat sumber yang berbeda dari yang dipilih di dashboard |

Skrip pemeriksa H01 (hanya baca): `obe-django/.venv/bin/python obeliks-v2/docs/handoff/2026-11-15/reproduce_import_scope.py`. Exit 1 berarti masih bocor.

## 7. Pertanyaan terbuka

1. Apakah perbaikan H01 masuk lingkup skripsi? Ini cacat hak akses, bukan fitur. Perbaikannya menyentuh berkas bersama `views.py` dan `services.py` (INDUK §15).
2. Angka mana yang dianggap benar untuk dibaca wali: model poin bulat (detail) atau snapshot (kelas)? (T-01; menyangkut semua pembaca.)
3. Perlukah daftar "mahasiswa bimbingan dengan CPL di bawah ambang"?
4. Apakah wali boleh melihat RPS kelas mahasiswanya? (Sekarang boleh, tanpa nilai.)

## 8. Urutan kerja yang disarankan

1. Analisis kebutuhan wali singkat (1–2 kebutuhan) dengan metode penelusuran.
2. Teks use case "Lihat capaian CPL mahasiswa bimbingan", lalu robustness dan sequence.
3. Bila pengguna setuju, perbaiki H01. Langkahnya:
   1. Cadangkan `obe/views.py` dan `obe/services.py` (INDUK §15).
   2. Batasi data impor sesuai `students_for()`.
   3. Tambah tes untuk wali dan mahasiswa.
   4. Jalankan skrip H01 sampai exit 0 dan seluruh suite lolos.
   5. Beri tahu room Mahasiswa, karena perbaikannya sama.

## 9. Jejak balik

| Butuh | Lihat |
|---|---|
| Rumus dan model poin | INDUK §4.3, §10.4 |
| Cakupan per peran | INDUK §5, `obe/permissions.py` (`students_for`, `student_ids`) |
| Temuan H01 asli dan penyebabnya | `obeliks-v2/docs/handoff/2026-11-15/HANDOFF.md` bagian 8 |
| Pemeriksaan peran di UAT | `obe-django/uat/UAT-dosen-pengampu.md` (P4, P5) |
| Aktor dengan masalah serupa | `50-mahasiswa.md` |

## 11. Temuan tambahan dari room Dosen Pengampu (10 Des, terverifikasi)

Diperiksa dengan login `wali` lewat test client pada **salinan** basis data. Basis data acuan tidak berubah (sidik `b5ae1208…`).

### 11.1 Penelusuran route sebagai `wali`

| Route | Hasil | Keterangan |
|---|---|---|
| `/` Dashboard | 200 | Terbuka; data kosong ("belum") karena bimbingan aktif belum punya capaian |
| `/matriks/` | 200 | Terbuka. Dengan sumber impor, **H01 masih bocor** (lihat 11.3) |
| `/students/` | 200 | Tepat 10 mahasiswa: 2026IF001 sampai 2026IF010 (perwalian aktif) |
| `/students/2026IF001/cpl/` | 200 | Terbuka, tetapi **kosong** sebelum ada perhitungan |
| `/students/2020IF001/cpl/` | 404 | Bukan bimbingan aktif. Pembatasan detail sudah benar. |
| `/classes/` | 200 | 10 kelas tempat bimbingannya terdaftar |
| `/classes/K66/` | 200 | RPS terlihat; **tanpa tombol dan tanpa tabel nilai** |
| `/classes/K1/` | 404 | Bukan kelas bimbingannya |
| `/classes/K66/template/rps/`, `/template/nilai/` | 403 | Benar: hanya dosen pengampu |
| `/cqi/`, `/evidence/…` | 403 | Benar: temuan CQI internal |
| `/ai/`, `/tables/…` | 403 | Khusus superuser |
| `/admin/` | dialihkan ke login | Khusus superuser |

Kesimpulan:
- Akun `wali` sudah punya tampilan sendiri dan hanya bisa membaca.
- **Tidak ada aksi wali yang perlu dibuat programnya**: A51 = ADA, A52 = LUAR.

### 11.2 Data wali: kenapa halaman wali kosong

| Fakta | Angka |
|---|---|
| Baris perwalian milik U04 | 70 (60 sudah berakhir) |
| Bimbingan aktif | 10, angkatan 2026 (2026IF001–2026IF010), semuanya peserta kelas K66 |
| Bimbingan aktif yang punya capaian (`obe_achievement`) | **0** di basis data acuan |
| Mahasiswa workbook (data nyata, 185 orang) yang punya wali | **0** |

Akibatnya, wali tidak bisa didemokan dengan basis data acuan apa adanya.

**Cara mendemokan tanpa kode baru:** jalankan UAT Dosen Pengampu (`sh uat/jalankan_uat.sh --reset`, langkah 1–10 di `uat/UAT-dosen-pengampu.md`), lalu login `wali` dan buka Mahasiswa & CPL, kemudian 2026IF001. Setelah perhitungan K66, radar wali terisi (UAT P5). Angkanya 92,25 / 91,50 / 90,75 (model poin, T-01), bukan 92,70 / 91,65 / 90,30 seperti di snapshot kelas.

### 11.3 H01 pada 10 Des

`reproduce_import_scope.py` yang dijalankan pada salinan basis data masih melaporkan `"out_of_scope_detected": true`. Saat ini wali belum mencapai jalur impor, karena bimbingannya tidak ada di workbook. **Kebocoran akan langsung mengenai wali begitu perwalian untuk mahasiswa workbook diimpor**, sebab importer membuat baris peserta kelas (`importers.py:360`) dan matriks impor tidak disaring per mahasiswa.

**Urutan wajib:** perbaiki H01 **sebelum** data perwalian mahasiswa workbook dimasukkan.

### 11.4 Perbedaan dengan Dosen Pengampu (untuk bab analisis)

| | Dosen Pengampu | Dosen Wali |
|---|---|---|
| Pegangan | Kelas mata kuliah (`obe_teaching_assignment`) | Mahasiswa bimbingan (`obe_student_advisor`) |
| Hubungan dengan nilai | Mengisi (K-07 sampai K-13) | Membaca |
| Halaman utama | Kelas & RPS (tombol unggah, ajukan, rilis, hitung) | Mahasiswa & CPL (radar, nilai, mata kuliah pembentuk) |
| Menu CQI | Ada | Tidak ada (403) |

### 11.5 Usulan analisis kebutuhan wali (format sama dengan `analisis-kebutuhan-dosen-pengampu.md`)

- **Titik awal penelusuran:** baris `obe_achievement` (scope Student) milik bimbingan, misalnya 2026IF001 CPL-01 setelah UAT.
- **Jalur penelusuran:** `obe_achievement.student_id` → `obe_student` → (dibatasi) `obe_student_advisor.advisor_id` → `obe_app_user`. Cabang `run_id` dan `target_id` berhenti di Sistem dan Kaprodi.
- **Tabel yang diisi wali:** **tidak ada.** `obe_student_advisor` diisi Admin Akademik (data dasar).
- **Akibatnya:** kebutuhan wali murni kebutuhan **membaca**. Kandidatnya K-xx "Melihat capaian CPL mahasiswa bimbingan" dan, opsional, "Melihat daftar bimbingan dengan CPL di bawah ambang". Nomor K mengikuti INDUK §7.
- Bagian simulasi perubahan data (bagian 6 pada format Kaprodi) akan berisi "tidak ada perubahan data", karena aksi wali hanya membaca. Tulis itu secara eksplisit sebagai temuan, jangan dihilangkan.

## 10. Log sesi

| Tanggal | Room | Perubahan | Berkas | Tes |
|---|---|---|---|---|
| 10 Des | Dosen Pengampu (`90c0c68d`) | Tambah §11: penelusuran route `wali`, data bimbingan kosong, H01 masih bocor, usulan analisis | `40-dosen-wali.md` | test client pada salinan; suite 39 OK |
| | | *(isi baris baru setiap sesi)* | | |
