# Room 3 — RUANG PANTAU (UC4 Radar + UC5 Matriks + UC6 Jejak)

**Peran:** membuat paket ICONIX untuk tiga use case **membaca** hasil capaian. Diagramnya pendek karena tidak ada data yang ditulis.
**Mulai setelah:** room Pondasi menulis "POLA UC1 SIAP". Kalau belum, kerjakan dulu bagian 2 butir 1–2 (storyboard dan teks).
**Baca dulu:** [README.md](README.md) di folder ini, lalu [../uc1-mengelola-kurikulum/README.md](../uc1-mengelola-kurikulum/README.md) sebagai contoh jadi.
**Boleh menulis di:** `../uc4-radar-mahasiswa/`, `../uc5-matriks-cpl/`, `../uc6-jejak-capaian/` saja.

## 0. Sumber kebenaran

| Hal | UC4 Melihat Radar CPL Mahasiswa | UC5 Melihat Matriks CPL | UC6 Melihat Jejak Capaian |
|---|---|---|---|
| Spesifikasi | kontrak [§6 UC4](../README.md) | kontrak §6 UC5 (lihat temuan T-3 soal kalimatnya) | kontrak §6 UC6 |
| Aktor | Kaprodi, Dosen Pengampu, Dosen Wali, Mahasiswa | Kaprodi, Dosen Pengampu, Dosen Wali | mengikuti UC4 («include») |
| Kebutuhan | K-14, K-15, K-17* | K-18* | K-19* |
| Arahan dosen | AR-07, AR-18, AR-23, AR-46, AR-50, AR-52, AR-54, AR-55 | AR-45, AR-47 | AR-08, AR-49, AR-53, AR-56 |
| Tugas BPMN | Melihat Radar Mahasiswa / Radar CPL pribadi (lane setiap aktor) | Melihat Matriks CPL | Telusuri capaian? → Melihat Jejak Capaian |
| Layar | `/students/` (daftar, **Cari mahasiswa**, **Lihat radar**), `/students/<nim>/cpl/` (radar + filter "Capaian sampai semester") | `/matriks/` (pilih angkatan dulu) | `/achievement/<id>/` (dibuka dari tautan **Jejak snapshot CPL** di radar) |
| Template | `students.html`, `student_cpl_detail.html` | `matrix.html` | `trace.html` (kelas CSS `is-below` untuk merah) |
| Kode | `views.students`, `student_cpl_detail`; `services.build_student_cpl_profile`, `build_imported_student_profile`, `annotate_cpl_thresholds`, `student_attention`, `student_semesters`; `permissions.students_for` | `views.matrix`, `_cpl_context` | `views.trace` (`score_below`, `result_below`, `threshold`) |
| Entity | Student, StudentAdvisor, Enrollment, TeachingAssignment, Achievement, OutcomeTarget, ImportedCplMeasurement [I] | Course, CurriculumCourse, Cpl, CourseCplMap, Achievement, ImportedCourseResult [I], ImportedCourseCplMap [I]. **Cek di kode** jalur mana yang dipakai bila tidak ada dataset impor aktif | Achievement, AchievementSource, Score, Assessment, AssessmentCpmkMap, RpsCpmk, Cpmk, CpmkCplMap, OutcomeTarget |
| Tes | `DosenWaliTests` (5), `KeputusanArTests.test_ar52_…`, `OBETests.test_student_scope_and_evidence`, `KontrakEnamUseCaseTests.test_menu_per_aktor` | `ImportedDashboardTests.test_matrix_*` (5), `OBETests.test_cpl_pages_require_cohort_before_showing_data` | `OBETests.test_student_scope_and_evidence` (hak akses saja; **penanda merah belum dites**, T-2) |

## 1. Keputusan pemodelan (sudah ditetapkan, ikuti)

1. **Cakupan data per aktor** ditulis di teks UC4 sebagai satu kalimat sistem ("Sistem menyaring mahasiswa sesuai hak akses aktor"), dengan satu control *Saring sesuai hak akses* (`permissions.students_for`). Jangan membuat empat cabang robustness.
   - Kaprodi: semua mahasiswa prodi.
   - Dosen Pengampu: mahasiswa di kelasnya.
   - Dosen Wali: mahasiswa bimbingan yang perwaliannya masih berlaku.
   - Mahasiswa: menu langsung membuka radarnya sendiri.
2. **«include» UC6**: robustness UC4 berakhir di boundary tautan **Jejak snapshot CPL**, dengan catatan "«include» UC6". Robustness UC6 dimulai dari boundary itu. Di sequence UC4, cukup satu pesan "buka Jejak Capaian (UC6)".
3. **Dua jalur data** (kontrak §6, alternatif):
   - **resmi**: Achievement dari UC3;
   - **historis**: workbook, label [I].

   Di UC4 dan UC5, jalur historis adalah alternatif. Di UC6, jalur historis berarti "jejak tidak tersedia" (alt 2a). Gambar jalur [I] **hanya kalau mengubah alur**, dan tandai [I].
4. **Radar CPL gabungan (`/radar/`) dan Beranda bukan use case** (AR-07, K2). Jangan digambar.
5. **Mahasiswa tidak masuk UC5** (kontrak, menu disembunyikan). Temuan T-1 (Mahasiswa masih bisa membuka `/matriks/` lewat URL, hanya baris sendiri) **hanya dicatat**, jangan diputuskan dan jangan digambar.
6. **Satu robustness dan satu sequence per UC.**

## 2. Tugas per UC (UC4 → UC6 → UC5)

| No | Hasil | Catatan |
|---|---|---|
| 1 | `storyboard.md` + `storyboard-*.png` | Basis data cerita (README §4) **sesudah Hitung**. Layar UC4 utama dengan akun `kaprodi`: daftar → 2028IF003 → radar dengan CPL-02 di bawah ambang → filter semester. Ditambah **satu layar per aktor lain** untuk menunjukkan beda cakupan: `wali` (2028IF001–003 sebagai bimbingan), `dosen` (mahasiswa kelasnya), `mahasiswa` (radar sendiri; akun ini mahasiswa 2020 dari `seed_demo`). UC6: jejak 2028IF003 CPL-02 dengan baris merah. UC5: Matriks, pilih angkatan 2028 |
| 2 | `teks-use-case.md` | Format Rosenberg seperti UC1 |
| 3 | `robustness-ucN.png` + `.puml` + `sumber/spec_robustness_ucN.py` | Pendek; lolos KV-7 |
| 4 | `sequence-ucN.png` + `.puml` + `sumber/spec_sequence_ucN.py` | |
| 5 | `jejak-ucN.md` | Nomor baris diambil otomatis dengan `codeloc.py` |
| 6 | `coba-di-aplikasi.md` | Format README §5. Untuk setiap aktor, tulis apa yang terlihat |
| 7 | `README.md` | |

**Catatan data cerita:** basis data cerita (seed_demo + contoh) **tidak berisi dataset impor historis**. Dicek 11 Des: `obe_imported_dataset` = 0. Jadi layar jalur [I] tidak bisa difoto dari sana. Jangan membuat salinan `db.sqlite3`. Cukup tulis jalur [I] di teks, dengan rujukan kode dan tesnya (`ImportedDashboardTests`, `DosenWaliTests.test_imported_profile_…`).

Skrip lama `sumber/capture.py`, `overview.py`, dan `ucN_text.py` di ketiga folder adalah sisa room sebelumnya; docstring-nya masih menyebut UC1 dan `/tmp/room3`. **Periksa dan sesuaikan** dulu sebelum dipakai.

**Tidak dikerjakan di room ini:** domain model per UC dan class diagram (dikerjakan Ruang Rakit).

## 3. Checklist

```
UC4 Radar
[ ] storyboard (kaprodi utama + wali, dosen, mahasiswa; filter semester)
[ ] teks, robustness (R-4), sequence (SD-4), jejak, coba-di-aplikasi, README
UC6 Jejak
[ ] storyboard (baris merah di bawah ambang)
[ ] teks, robustness (R-6), sequence (SD-6), jejak, coba-di-aplikasi, README
UC5 Matriks
[ ] storyboard (pilih angkatan 2028, pencarian/saringan)
[ ] teks, robustness (R-5), sequence (SD-5), jejak, coba-di-aplikasi, README
[ ] temuan: T-1, T-2, T-3 dicatat ulang beserta bukti terbaru
```

## 4. Prompt pembuka (salin ke chat baru)

```
Kamu room RUANG PANTAU untuk skripsi OBELIKS (ICONIX). Baca dan kerjakan:
/Users/zoemohamed/project/research-system/obe-django/docs/iconix/kontrak-6-use-case/rooms/ROOM-3-RUANG-PANTAU.md
(baca juga README.md di folder yang sama, dan contoh jadi di uc1-mengelola-kurikulum/).
Urutan: UC4, UC6, lalu UC5. Jangan pakai subagent. Lapor di bagian Laporan berkas itu.
```

## 5. Laporan

*(diisi room Ruang Pantau)*
