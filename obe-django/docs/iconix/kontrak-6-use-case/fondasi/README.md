# Fondasi: Kebutuhan Fungsional (F2) dan Alokasi Kebutuhan ke Use Case (F5)

| | |
|---|---|
| Tanggal | 11 Des 2026 |
| Status | **Draf, menunggu ACC pembimbing.** K-17 sampai K-20 masih usulan |
| Milestone ICONIX | Requirements Review (sebelum robustness) |
| Ditelusuri ke | Analisis kebutuhan K-01..K-15, baseline AR-01..AR-58, kontrak K1–K17, BPMN (rencana F1), kode `obe/`, dan tes `obe/tests.py` (102 tes lolos) |
| Untuk | (1) Bab 3 laporan; (2) agen penggambar, yang hanya menggambar G1 (bagian 9) |

**Tujuannya:** membuktikan bahwa **enam use case mencakup seluruh kebutuhan penelitian**, sebelum masuk ke robustness.

Buktinya ada di bagian 4. Setiap kebutuhan aktif dialokasikan ke **tepat satu** use case utama, setiap use case memenuhi **minimal satu** kebutuhan, dan tidak ada kebutuhan yang yatim.

---

## 0. Aturan penomoran (jangan tertukar)

| Kode | Arti | Contoh | Sumber |
|---|---|---|---|
| **K-01..K-20** (dengan tanda hubung) | Kebutuhan fungsional (FR) | K-05 Menetapkan bobot kontribusi CPL | berkas analisis kebutuhan + dokumen ini |
| **K1..K17** (tanpa tanda hubung) | Keputusan bimbingan | K11 Excel Kaprodi satu berkas | [kontrak §2](../README.md) |
| **AR-01..AR-58** | Arahan dosen rinci, dengan kutipan | AR-21 kontribusi ≤ 1 | [baseline](../../baseline-bimbingan-20261210/README.md) |
| **A-1..A-6** | Asumsi batas sistem | A-4 data akademik dari SIAP | [kontrak §3](../README.md) |
| **B1..B19** | Tugas di BPMN versi baru | B3 Simpan kurikulum | bagian 7 |

- **K-16 sudah dipakai** sebagai usulan "Menyiapkan data akademik" ([trace-kebutuhan-vs-kode §7](../../trace-kebutuhan-vs-kode.md)), dan audit melarang mendaur ulang nomor ([REANALISIS §8.3](../../../audit/2026-12-10/REANALISIS.md)). Karena itu K-16 tetap K-16, dengan status **ditunda → asumsi A-4**.
- Kebutuhan baru dimulai dari **K-17**.
- Di laporan, kebutuhan ditulis "FR K-01" supaya tidak tertukar dengan keputusan K1.

---

## 1. Ringkasan

| Kelompok | Kebutuhan | Use case | Status |
|---|---|---|---|
| Kurikulum | K-01..K-06 | UC1 Mengelola Kurikulum | aktif |
| RPS | K-07..K-11 | UC2 Mengelola RPS | aktif |
| Nilai | K-12, K-13, K-20* | UC3 Mengelola Nilai | aktif (K-20 usulan) |
| Pemantauan mahasiswa | K-14, K-15, K-17* | UC4 Melihat Radar CPL Mahasiswa | aktif (K-17 usulan) |
| Matriks | K-18* | UC5 Melihat Matriks CPL | usulan |
| Jejak | K-19* | UC6 Melihat Jejak Capaian | usulan |
| Data akademik | K-16 | — (asumsi A-4) | ditunda, menunggu Q2 |

\* usulan: belum ada di berkas analisis kebutuhan, tetapi fiturnya sudah ada di aplikasi dan diminta dosen (AR-07, AR-47, AR-56).

**Kenapa ada usulan K-17..K-20?** Analisis kebutuhan lama hanya menurunkan kebutuhan *input* (Kaprodi, Dosen) dan kebutuhan *membaca* untuk Dosen Wali. Fitur *melihat* untuk Kaprodi, Dosen Pengampu, dan Mahasiswa, serta Matriks, Jejak, dan Hitung, belum bernomor, padahal sudah menjadi UC4–UC6 dan langkah UC3. Tanpa K-17..K-20, UC5 dan UC6 tidak punya kebutuhan, dan matriks di bagian 4 akan bolong.

---

## 2. Tabel kebutuhan fungsional (F2)

Kalimat memakai pola **"Sistem dapat …"**. Kolom "Cara di aplikasi" sudah diselaraskan dengan kontrak 10 Des (bagian 3).

| ID | Kebutuhan fungsional | Aktor | Cara di aplikasi | Data (tabel) | Sumber | Status |
|---|---|---|---|---|---|---|
| K-01 | Sistem dapat mengelola kurikulum program studi (kode, versi, anggaran poin) beserta angkatan yang memakainya. | Kaprodi | Sheet `Kurikulum` di Excel kurikulum (kolom `angkatan` opsional); tautkan angkatan berikutnya di detail kurikulum | `obe_curriculum`, `obe_cohort` | analisis Kaprodi §3; AR-24, AR-27, AR-28 | aktif |
| K-02 | Sistem dapat mendaftarkan mata kuliah beserta SKS. | Kaprodi | Sheet `MataKuliah` (kode, nama, sks) | `obe_course` | analisis Kaprodi §3; AR-19 | aktif |
| K-03 | Sistem dapat memetakan mata kuliah ke kurikulum pada semester tertentu. | Kaprodi | Kolom `semester` di sheet `MataKuliah` | `obe_curriculum_course` | analisis Kaprodi §3 | aktif |
| K-04 | Sistem dapat mengelola CPL kurikulum. | Kaprodi | Sheet `CPL` (kode, pernyataan) | `obe_cpl` | analisis Kaprodi §3 | aktif |
| K-05 | Sistem dapat menetapkan bobot kontribusi mata kuliah terhadap CPL. | Kaprodi | Sheet `Pemetaan_CPL` (kontribusi > 0 dan ≤ 1, alasan wajib) | `obe_course_cpl_map` | analisis Kaprodi §3; AR-20, AR-21, AR-22 | aktif |
| K-06 | Sistem dapat menetapkan ambang dan target CPL per periode. | Kaprodi | Sheet `Target` di berkas yang sama; ubah target lewat **Edit target** | `obe_outcome_target` | analisis Kaprodi §3; AR-23, AR-24 | aktif |
| K-07 | Sistem dapat menyimpan RPS kelas beserta 16 pertemuan. | Dosen Pengampu | Excel RPS satu sheet `RPS_Kelas`, bagian [RPS] dan [Pertemuan] | `obe_rps`, `obe_rps_meeting` | analisis Dosen §3; AR-30, AR-32 | aktif |
| K-08 | Sistem dapat merumuskan CPMK untuk RPS kelas. | Dosen Pengampu | Bagian [CPMK] (level_bloom 1–6) | `obe_cpmk`, `obe_rps_cpmk` | analisis Dosen §3 | aktif |
| K-09 | Sistem dapat memetakan CPMK ke CPL yang sudah dipetakan Kaprodi. | Dosen Pengampu | Bagian [CPMK_CPL]; kode_cpl hanya dari [Daftar_CPL] | `obe_cpmk_cpl_map` | analisis Dosen §3; AR-30 | aktif |
| K-10 | Sistem dapat menyusun asesmen beserta bobotnya dan memetakannya ke CPMK. | Dosen Pengampu | Bagian [Asesmen] (jumlah bobot = 1) dan [Asesmen_CPMK] | `obe_assessment`, `obe_assessment_cpmk_map` | analisis Dosen §3; AR-32 | aktif |
| K-11 | Sistem dapat mengajukan RPS, yang langsung tercatat terverifikasi. | Dosen Pengampu | Tombol **Ajukan** → status `Verified` atas nama "Aplikasi Verifikator" | `obe_rps` (status), `obe_approval` | analisis Dosen §3; AR-33, AR-34; asumsi A-3 | aktif (diselaraskan) |
| K-12 | Sistem dapat menerima nilai asesmen per mahasiswa sebagai Draft. | Dosen Pengampu | Excel nilai satu tab (satu baris = satu nilai), atau ekspor SIAP apa adanya | `obe_score` | analisis Dosen §3; AR-35, AR-36, AR-37 | aktif |
| K-13 | Sistem dapat merilis nilai sehingga terkunci dan sah dihitung. | Dosen Pengampu | Tombol **Rilis** | `obe_score` (status, released_at) | analisis Dosen §3; AR-38 | aktif |
| K-14 | Sistem dapat menampilkan daftar mahasiswa bimbingan yang perwaliannya masih berlaku. | Dosen Wali | Menu **Radar Mahasiswa** (daftar otomatis disaring perwalian) | `obe_student_advisor`, `obe_student` | analisis Wali §3; AR-50 | aktif |
| K-15 | Sistem dapat menampilkan capaian CPL mahasiswa bimbingan dan menandai CPL di bawah ambang. | Dosen Wali | Radar satu mahasiswa | `obe_achievement`, `obe_imported_cpl_measurement` | analisis Wali §3; AR-23, AR-52 | aktif |
| K-16 | Sistem dapat menerima data akademik (mahasiswa, kelas, pengampu, peserta, perwalian). | (Kaprodi, sementara) | Detail kurikulum → **Data Akademik** | `obe_student`, `obe_class_section`, `obe_teaching_assignment`, `obe_enrollment`, `obe_student_advisor` | trace-kebutuhan §7 (usulan lama); AR-58; Q2 | **ditunda → asumsi A-4** |
| K-17* | Sistem dapat menampilkan radar CPL per mahasiswa sesuai hak akses aktor, dengan pilihan "capaian sampai semester N". | Kaprodi, Dosen Pengampu, Mahasiswa | Menu **Radar Mahasiswa** | `obe_achievement`, `obe_outcome_target`, `obe_imported_cpl_measurement` | AR-07, AR-18, AR-46, AR-52, AR-54, AR-55 | usulan |
| K-18* | Sistem dapat menampilkan matriks poin capaian mahasiswa per CPL dan mata kuliah untuk satu angkatan, dengan pencarian dan saringan. | Kaprodi, Dosen Pengampu, Dosen Wali | Menu **Matriks CPL** | `obe_course_cpl_map`, `obe_achievement`, `obe_imported_course_result`, `obe_imported_course_cpl_map` | AR-45, AR-47 | usulan |
| K-19* | Sistem dapat menelusuri asal satu capaian CPL sampai skor asesmen, dan menandai merah yang di bawah ambang. | mengikuti K-17 | Dari radar mahasiswa, pilih satu capaian → **Jejak Capaian** | `obe_achievement_source`, `obe_score`, `obe_assessment`, `obe_cpmk_cpl_map` | AR-49, AR-53, AR-56 | usulan |
| K-20* | Sistem dapat menghitung capaian CPL mahasiswa dan kelas dari nilai yang sudah dirilis. | Dosen Pengampu (memicu), sistem | Tombol **Hitung capaian** (tidak ada untuk Kaprodi) | `obe_calculation_run`, `obe_achievement`, `obe_achievement_source` | AR-43; analisis Dosen §2 (rumus) | usulan |

---

## 3. Penyelarasan dengan cara kerja baru

Nomor dan inti kebutuhan **tidak diganti**. Yang berubah hanya cara memenuhinya.

| FR | Di analisis lama | Sekarang | Dasar |
|---|---|---|---|
| K-01..K-05 | Form per entity, satu use case per tabel | Satu unggahan Excel kurikulum (UC1) | K1, K11, AR-24, A-1 |
| K-01 | Penautan angkatan lewat tombol terpisah | Kolom `angkatan` di Excel langsung menautkan; tombol tetap ada untuk angkatan berikutnya | AR-27 |
| K-05 | Istilah "bobot" | Istilah database `kontribusi` (`contribution`), dibatasi 0–1 | AR-20, AR-21 |
| K-06 | Berkas target terpisah | Sheet `Target` di berkas kurikulum yang sama | K11, AR-24 |
| K-07..K-10 | Excel RPS beberapa sheet | Satu sheet `RPS_Kelas`, dengan dropdown dan sel terkunci | K12, AR-30 |
| K-11 | "Nilai hanya dapat dirilis dari RPS yang sudah diverifikasi **GPM**" | RPS yang diajukan **langsung terverifikasi** oleh akun sistem "Aplikasi Verifikator"; GPM menjadi pengembangan berikutnya | K4, AR-33, AR-34, A-3 |
| K-12 | Kolom per asesmen (A1, A2, …) | Satu baris = satu nilai, mengikuti `obe_score` | K13, AR-36, AR-37 |
| K-15 | "… untuk memutuskan perlu tidaknya saran akademik" | Saran akademik ada **di luar sistem**; sistem hanya menampilkan dan menandai | AR-50 |
| K-16 | Usulan: Kaprodi menyiapkan data akademik | Ditunda; diasumsikan dari SIAP. Untuk sementara diunggah lewat berkas Data Akademik | A-4, AR-58, Q2 |

**Tindakan untuk berkas analisis** (belum dikerjakan; kerjakan setelah ACC): tambahkan catatan "diselaraskan 11 Des, lihat fondasi/README.md §3" di `analisis-kebutuhan-dosen-pengampu.md` §3 (K-11) dan `analisis-kebutuhan-dosen-wali.md` §3 (K-15). Jangan ubah nomor.

---

## 4. Requirements Allocation Matrix (F5)

● = alokasi utama (use case yang memenuhi kebutuhan itu) · ○ = ikut terpenuhi lewat «include» · — = tidak

| FR | UC1 Kurikulum | UC2 RPS | UC3 Nilai | UC4 Radar | UC5 Matriks | UC6 Jejak | Asumsi |
|---|---|---|---|---|---|---|---|
| K-01 | ● | — | — | — | — | — | — |
| K-02 | ● | — | — | — | — | — | — |
| K-03 | ● | — | — | — | — | — | — |
| K-04 | ● | — | — | — | — | — | — |
| K-05 | ● | — | — | — | — | — | — |
| K-06 | ● | — | — | — | — | — | — |
| K-07 | — | ● | — | — | — | — | — |
| K-08 | — | ● | — | — | — | — | — |
| K-09 | — | ● | — | — | — | — | — |
| K-10 | — | ● | — | — | — | — | — |
| K-11 | — | ● | — | — | — | — | A-3 |
| K-12 | — | — | ● | — | — | — | — |
| K-13 | — | — | ● | — | — | — | — |
| K-14 | — | — | — | ● | — | — | — |
| K-15 | — | — | — | ● | — | ○ | — |
| K-16 | — | — | — | — | — | — | **A-4** |
| K-17* | — | — | — | ● | — | ○ | — |
| K-18* | — | — | — | — | ● | — | — |
| K-19* | — | — | — | — | — | ● | — |
| K-20* | — | — | ● | — | — | — | — |
| **Jumlah ●** | **6** | **5** | **3** | **3** | **1** | **1** | |

### Uji kecukupan (bukti "6 UC cukup")

| Uji | Hasil |
|---|---|
| Setiap FR aktif punya tepat satu ● | ✅ 19 FR aktif/usulan, masing-masing satu ● |
| Setiap UC punya minimal satu ● | ✅ UC1=6, UC2=5, UC3=3, UC4=3, UC5=1, UC6=1 |
| FR tanpa UC | Hanya K-16, dan itu disengaja: asumsi A-4 (data dari SIAP), menunggu Q2 |
| UC tanpa FR | Tidak ada, **asal K-18 dan K-19 disetujui**. Kalau ditolak, UC5 dan UC6 kehilangan dasar kebutuhan |
| Aktor tanpa UC | Tidak ada: Kaprodi (UC1, UC4, UC5, UC6), Dosen Pengampu (UC2–UC6), Dosen Wali (UC4, UC5, UC6), Mahasiswa (UC4, UC6) |

**Kalimat untuk laporan:**

> Setiap kebutuhan fungsional dialokasikan ke tepat satu use case, dan setiap use case memenuhi paling sedikit satu kebutuhan. Satu-satunya kebutuhan tanpa use case adalah K-16 (data akademik), yang sengaja dijadikan asumsi batas sistem karena datanya berasal dari SIAP. Dengan demikian, enam use case mencukupi untuk seluruh kebutuhan penelitian.

---

## 5. Jejak rinci per kebutuhan

Kolom-kolomnya: BPMN (bagian 7) → langkah UC (nomor kalimat UC1 di [teks-use-case.md](../uc1-mengelola-kurikulum/teks-use-case.md); UC2–UC6 di [kontrak §6](../README.md)) → layar → kode → tes.

| FR | BPMN | Langkah UC | Layar (rute) | Kode | Tes yang membuktikan |
|---|---|---|---|---|---|
| K-01 | B1, B3 | UC1 4.2, 4.5, 4.6; alt 4b, 6b | `/kurikulum/`, `/kurikulum/impor/`, `/kurikulum/<id>/`, `/kurikulum/<id>/angkatan/` | `kaprodi_import.import_curriculum_workbook`, `_parse_frame`, `_cohort_years`; `kaprodi_edit.link_cohort` | `KaprodiFlowTests.test_04_impor_saves_approved_rows_and_audit`, `test_05_same_code_and_version_is_rejected`; `KeputusanArTests.test_ar27_angkatan_dari_excel_langsung_tertaut`; `KaprodiEditorTests.test_cohort_link_is_idempotent_and_audited` |
| K-02 | B1, B3 | UC1 4.3, 4.5 | sama dengan K-01 | `kaprodi_import._parse_frame` (sheet MataKuliah) | `KaprodiFlowTests.test_06_existing_course_reused_only_when_same` |
| K-03 | B1, B3 | UC1 4.5 | sama | `_parse_frame` (kolom semester → CurriculumCourse) | `KaprodiFlowTests.test_04_…`; `TemplateExcelBaruTests.test_kerangka_dan_target_dalam_satu_berkas` |
| K-04 | B1, B3 | UC1 4.5; alt 4c | sama | `_parse_frame` (sheet CPL) | `KaprodiFlowTests.test_04_…`, `test_08_cpl_without_weight_is_only_a_warning` |
| K-05 | B1, B2, B3 | UC1 4.2, 4.5; alt 4a, 4c | sama | `_parse_frame` (sheet Pemetaan_CPL) | `KaprodiFlowTests.test_07_bad_weights_report_sheet_and_row`; `KeputusanArTests.test_ar21_kontribusi_paling_besar_1` |
| K-06 | B1, B3 | UC1 4.4, 4.5; alt 6a | `/kurikulum/impor/`, `/kurikulum/<id>/target/edit/` (+ `/impor-target/` untuk periode baru) | `kaprodi_import._target_items`, `import_target_workbook`; `kaprodi_edit.update_targets` | `TemplateExcelBaruTests.test_kerangka_dan_target_dalam_satu_berkas`; `KaprodiFlowTests.test_09_…`, `test_10_bad_or_duplicate_targets_are_rejected`; `EditTargetTests` (2 tes) |
| K-07 | B5 | UC2 1–4; alt 4a, 4b | `/classes/`, `/classes/<id>/`, `/classes/<id>/template/rps/`, `/classes/<id>/rps/edit/` | `dosen_import.build_rps_template`, `import_rps_workbook`; `views.classes`, `class_detail`, `class_action` | `DosenFlowTests.test_full_flow_from_rps_upload_to_cpl_value`; `TemplateExcelBaruTests.test_rps_satu_sheet_dengan_pilihan_dan_sel_terkunci`; `KontrakEnamUseCaseTests.test_perkuliahan_disaring_tahun_dan_semester` |
| K-08 | B5 | UC2 4 | sama | `import_rps_workbook` (bagian [CPMK]) | `DosenFlowTests.test_full_flow_…`; `DosenEditorTests.test_t01_editor_saves_new_draft_version_and_keeps_old` |
| K-09 | B5 | UC2 4; alt 4a | sama | `import_rps_workbook` (bagian [CPMK_CPL]) | `DosenFlowTests.test_rps_import_rejects_bad_weights_and_unapproved_cpl` |
| K-10 | B5 | UC2 4; alt 4a | sama | `import_rps_workbook` (bagian [Asesmen], [Asesmen_CPMK]) | `DosenFlowTests.test_rps_import_rejects_bad_weights_and_unapproved_cpl` |
| K-11 | B6, B7, B8 | UC2 5 | `/classes/<id>/aksi/` (aksi `ajukan_rps`) | `services.submit_and_verify_rps` (memanggil `submit_rps`) | `KeputusanArTests.test_ar33_rps_langsung_terverifikasi_oleh_aplikasi_verifikator`; `DosenFlowTests.test_incomplete_draft_cannot_be_submitted` |
| K-12 | B9, B10 | UC3 1–2; alt 2a, 2b | `/classes/<id>/template/nilai/`, aksi `impor_nilai`, `/classes/<id>/nilai/edit/` | `dosen_import.build_score_template`, `import_score_workbook` | `TemplateExcelBaruTests.test_nilai_satu_tab_mengikuti_tabel_score`; `DosenFlowTests.test_scores_wait_for_verification_and_stay_in_range`; `ImporNilaiLuarTests` (4 tes) |
| K-13 | B11 | UC3 3 | aksi `rilis_nilai` | `services.release_class_scores` | `DosenFlowTests.test_release_is_all_or_nothing`; `OBETests.test_release_creates_audit_and_cannot_repeat`; `DosenEditorTests.test_t07_released_scores_stay_locked` |
| K-14 | B16 | UC4 1; alt 1a | `/students/` | `views.students`; `permissions.students_for`; `services.student_attention` | `DosenWaliTests.test_k14_list_shows_only_active_advisees_and_empty_status_before_calculation`, `test_k14_status_column_and_attention_filter` |
| K-15 | B16 | UC4 2; alt 2a, 2b | `/students/<nim>/cpl/` | `views.student_cpl_detail`; `services.build_student_cpl_profile`, `build_imported_student_profile`, `annotate_cpl_thresholds` | `DosenWaliTests.test_k15_detail_marks_cpl_below_threshold`, `test_wali_boundaries`, `test_imported_profile_uses_dataset_threshold_and_unknown_is_not_flagged` |
| K-16 | B4 (pool SIAP) | — (asumsi) | `/kurikulum/<id>/template/data-dasar/`, `/kurikulum/<id>/impor-data-dasar/` | `akademik_import.py`; `kaprodi_views.basic_template`, `basic_import` | `DataDasarTests` (4 tes); `KeputusanArTests.test_ar58_nama_data_akademik` |
| K-17* | B14, B18 | UC4 1–2; alt 2a, 2b | `/students/`, `/students/<nim>/cpl/` (filter "Capaian sampai semester") | `permissions.students_for`; `services.student_semesters`, `build_student_cpl_profile(until_semester)` | `OBETests.test_student_scope_and_evidence`; `KeputusanArTests.test_ar52_filter_semester_kumulatif_di_radar_mahasiswa`; `KontrakEnamUseCaseTests.test_menu_per_aktor` |
| K-18* | B15 | UC5 1–3; alt 2a | `/matriks/` | `views.matrix`, `_cpl_context` | `ImportedDashboardTests.test_matrix_uses_raw_excel_points`, `test_matrix_search_and_pass_filter_narrow_the_rows`, `test_matrix_sorting_orders_rows_and_keeps_untaken_courses_last`, `test_matrix_marks_score_below_threshold_with_red_text`; `OBETests.test_cpl_pages_require_cohort_before_showing_data` |
| K-19* | B17, B19 | UC6 1–2; alt 2a | `/achievement/<id>/` | `views.trace` (penanda `score_below`, `result_below`) | `OBETests.test_student_scope_and_evidence` (hak akses). **Penanda merah belum dites**, lihat temuan T-2 |
| K-20* | B12, B13 | UC3 4; alt 4a, 4b | aksi `hitung` | `services.calculate_class` | `DosenFlowTests.test_full_flow_from_rps_upload_to_cpl_value`; `KontrakEnamUseCaseTests.test_hitung_capaian_hanya_dosen_pengampu`; `OBETests.test_student_cannot_recalculate`, `test_recompute_preserves_history_excludes_draft` |

Semua tes di atas lolos per 11 Des 2026 (`manage.py test obe`: 102 tes, OK).

---

## 6. Yang sengaja **bukan** kebutuhan fungsional

| Hal | Status | Alasan | Dasar |
|---|---|---|---|
| Login | fitur pendukung | prasyarat, bukan tujuan pengguna | AR-09, K2 |
| Daftar Perkuliahan | fitur pendukung (pintu masuk UC2/UC3) | "cuma melihat" | AR-09 |
| Radar CPL gabungan (`/radar/`) dan Beranda Kaprodi | fitur pendukung | radar agregat tidak dijadikan use case | AR-07, AR-17 |
| Verifikasi RPS oleh GPM | pengembangan berikutnya | asumsi A-3; kodenya ada, dimatikan dengan `OBE_AUTO_VERIFY_RPS` | AR-33, AR-34 |
| CQI | pengembangan berikutnya | disembunyikan, kodenya tetap ada (`OBE_SHOW_CQI`) | AR-44, A-5 |
| Rekomendasi AI, ekspor tabel, Django Admin | di luar lingkup | hanya untuk superuser | A-5 |
| Edit kerangka lewat form | disembunyikan | perubahan kerangka dilakukan lewat versi baru | A-6, AR-27 |
| Konversi workbook asesmen prodi | cara lain memenuhi K-01..K-05 | menghasilkan berkas Excel kurikulum yang sudah terisi | AR-26 |
| Memberi saran akademik | di luar sistem | wali hanya melihat | AR-50 |

---

## 7. Tugas BPMN yang dirujuk (versi baru, tanpa GPM dan CQI)

Gambar BPMN versi baru **belum ada di repo**. Yang ada baru brief lama di [../../bpmn-alur-end-to-end/README.md](../../bpmn-alur-end-to-end/README.md), dan rencana perubahannya ada di [HANDOFF F1](../HANDOFF-GAMBAR-FONDASI-UC1.md).

Kalau BPMN sudah digambar di tempat lain, simpan di folder `bpmn-alur-end-to-end/` dan pakai ID di bawah ini sebagai label tugas, supaya tabel di bagian 5 tetap cocok.

| ID | Lane | Tugas | ID brief lama | UC | FR |
|---|---|---|---|---|---|
| B1 | Kaprodi | Mengunggah Excel kurikulum (kerangka, target, angkatan) | T01 + T04 | UC1 | K-01..K-06 |
| B2 | Sistem | Memeriksa berkas (gateway: valid?) | T02, G01 | UC1 | K-05 (aturan) |
| B3 | Sistem | Menyimpan kurikulum, MK, CPL, pemetaan, target; menautkan angkatan | T03 + T05 | UC1 | K-01..K-06 |
| B4 | Pool SIAP | Menyediakan data akademik | T06 | asumsi A-4 | K-16 |
| B5 | Dosen Pengampu | Mengunggah Excel RPS (satu sheet) | T07 | UC2 | K-07..K-10 |
| B6 | Dosen Pengampu | Mengajukan RPS | T08 | UC2 | K-11 |
| B7 | Sistem | Memeriksa kelengkapan RPS (gateway: lengkap?) | T09, G03 | UC2 | K-11 |
| B8 | Sistem | Menandai RPS terverifikasi (Aplikasi Verifikator) | baru, menggantikan T10/G04 (GPM) | UC2 | K-11 |
| B9 | Dosen Pengampu | Mengunggah Excel nilai (satu tab) | T11 | UC3 | K-12 |
| B10 | Sistem | Memeriksa nilai (gateway: valid?) | G05 | UC3 | K-12 |
| B11 | Dosen Pengampu | Merilis nilai | T12 | UC3 | K-13 |
| B12 | Dosen Pengampu | Menekan Hitung capaian | baru | UC3 | K-20 |
| B13 | Sistem | Menghitung capaian dan menyimpan jejaknya | T13 | UC3 | K-20 |
| B14 | Kaprodi, Dosen Pengampu | Melihat Radar Mahasiswa | baru | UC4 | K-17 |
| B15 | Kaprodi, Dosen Pengampu, Dosen Wali | Melihat Matriks CPL | baru | UC5 | K-18 |
| B16 | Dosen Wali | Melihat Radar Mahasiswa bimbingan | T15 + T16 | UC4 | K-14, K-15 |
| B17 | Dosen Wali | Melihat Jejak Capaian | baru | UC6 | K-19 |
| B18 | Mahasiswa | Melihat radar CPL sendiri | baru | UC4 | K-17 |
| B19 | Mahasiswa | Melihat Jejak Capaian | baru | UC6 | K-19 |

Dihapus dari brief lama: T10, G04, A03 (GPM); G06, T14, PG1 (CQI); G07, T17 (saran akademik). Alasannya ada di HANDOFF F1.

---

## 8. Temuan (beda dokumen dan kode; **belum diputuskan**)

| No | Temuan | Bukti | Pilihan | Rekomendasi |
|---|---|---|---|---|
| T-1 | Kontrak UC5 menyebut aktor "semua kecuali Mahasiswa", dan menunya memang disembunyikan untuk Mahasiswa. Tetapi Mahasiswa **masih bisa membuka `/matriks/` lewat URL**, dan hanya melihat baris miliknya sendiri | `context_processors.py` (`nav_staff`); tes `KaprodiFlowTests.test_12_student_sees_only_own_row_in_imported_matrix` justru menguji perilaku ini | (a) biarkan dan catat sebagai fitur di luar UC5 (data tetap aman); (b) tutup rutenya untuk Mahasiswa (404), dan ubah tes 12 | (a) untuk sekarang, karena tidak ada kebocoran data. Tanyakan ke pemilik |
| T-2 | K-19: penanda merah di Jejak Capaian (AR-49) **belum punya tes**. Penanda merah di Matriks sudah dites | grep `is-below` di `obe/tests.py`: tidak ada | tambah satu tes `trace` yang memeriksa `score_below`/`result_below` | tambah tes (kecil, tidak mengubah perilaku) |
| T-3 | Kalimat UC5 di kontrak ("tabel mata kuliah × CPL") tidak tepat. Tampilan sebenarnya: baris mahasiswa, kolom CPL lalu MK, sel berisi poin | docstring `views.matrix` | perbaiki kalimat kontrak §6 UC5 | sudah ditulis benar di K-18; kontrak menyusul setelah ACC |
| T-4 | Gambar BPMN versi baru belum ada di repo | `ls bpmn-alur-end-to-end/` | simpan gambarnya di folder itu, dengan label B1..B19 | — |
| T-5 | K-17..K-20 belum ada di berkas analisis kebutuhan | bagian 1 | setelah ACC, tambahkan ke `analisis-kebutuhan-*.md`, atau tunjuk dokumen ini | tanyakan ke Pak Edy (bersama Q1) |

Yang sudah diperbaiki saat penelusuran ini: kontrak §6 UC2 masih menulis kolom `bobot_mk_dari_kaprodi`. Sekarang `kontribusi_mk`, sesuai template terbaru (AR-20).

---

## 9. Brief untuk agen penggambar

**Hanya satu gambar: G1.** Jangan menggambar ulang domain model, use case diagram, atau BPMN dari dokumen ini.

### G1. Requirements Allocation Matrix — `fondasi/matriks-fr-uc.png`

| Butir | Isi |
|---|---|
| Isi | Persis tabel bagian 4, termasuk baris "Jumlah ●" dan kolom Asumsi |
| Baris | K-01..K-20 urut nomor. Beri garis pemisah tebal antarkelompok: K-01–06 \| K-07–11 \| K-12–13 \| K-14–15 \| K-16 \| K-17–20 |
| Label baris | ID + nama pendek, misalnya "K-05 Bobot kontribusi CPL". Usulan diberi tanda * |
| Kolom | UC1 Mengelola Kurikulum · UC2 Mengelola RPS · UC3 Mengelola Nilai · UC4 Melihat Radar CPL Mahasiswa · UC5 Melihat Matriks CPL · UC6 Melihat Jejak Capaian · Asumsi |
| Simbol | ● alokasi utama; ○ lewat «include»; sel kosong untuk "tidak" (jangan pakai tanda —, supaya gambar bersih) |
| Baris K-16 | Diarsir abu-abu muda, kolom Asumsi berisi "A-4 (ditunda)" |
| Catatan kaki | "* usulan, menunggu persetujuan pembimbing. ○ = terpenuhi lewat «include» UC6 dari UC4. K-16 dijadikan asumsi A-4 (data akademik dari SIAP)." |
| Gaya | Hitam putih (KV-9), A4 lanskap, judul "Requirements Allocation Matrix — OBELIKS (11 Des 2026)" |
| Cara membuat | Spesifikasi Python di `fondasi/sumber/spec_matriks_fr_uc.py` yang menghasilkan `.png` (SVG → Chrome headless, seperti `uc1-mengelola-kurikulum/sumber/iconix_draw.py`). Isi tabel dibaca dari bagian 4 berkas ini, jangan diketik ulang dengan tangan |
| Cek setelah jadi | Jumlah ● per kolom: 6, 5, 3, 3, 1, 1. Setiap baris kecuali K-16 punya tepat satu ● |

### Aturan

- Jangan mengubah kode aplikasi, `db.sqlite3`, atau isi tabel di dokumen ini. Kalau menemukan kesalahan, catat di bagian 10.
- Jangan commit. Jangan memakai subagent.
- Jangan memutuskan temuan T-1..T-5 sendiri.

## 10. Laporan agen penggambar

*(diisi oleh agen: berkas yang dibuat, hasil cek jumlah ●, dan temuan baru)*
