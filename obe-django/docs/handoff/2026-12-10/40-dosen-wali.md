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

## 10. Log sesi

| Tanggal | Room | Perubahan | Berkas | Tes |
|---|---|---|---|---|
| | | *(isi baris baru setiap sesi)* | | |
