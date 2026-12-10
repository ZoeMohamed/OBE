# Handoff agen penggambar: Fondasi + Paket UC1

| | |
|---|---|
| Tanggal | 11 Des 2026 (revisi 2, setelah ditelusuri ke baseline dosen dan kode) |
| Branch | `kontrak-6uc-20261211` |
| Path | Semua path relatif ke `obe-django/`, kecuali ditulis lengkap |
| Server lokal | `http://127.0.0.1:8000` **sudah berjalan**. Jangan menjalankan server kedua |

Berkas ini adalah **satu-satunya pintu masuk** untuk agen yang menggambar atau merapikan artefak ICONIX tahap **Fondasi** dan **Paket UC1**.

Cara membaca:
1. Baca bagian 1–4 dulu.
2. Kerjakan butir di bagian 5 (Fondasi) dan bagian 6 (UC1) mengikuti urutan di bagian 7.
3. Laporkan hasilnya di bagian 10.

---

## 1. Konteks dalam 10 baris

- Skripsi S1: **OBELIKS**, aplikasi Django untuk mengukur capaian CPL (Outcome-Based Education).
- Metode dokumentasi: **ICONIX** (Rosenberg & Stephens, *Use Case Driven Object Modeling with UML*).
- Bimbingan 10 Des 2026 memadatkan rancangan lama (14 use case) menjadi **6 use case**.
- Enam use case:
  - UC1 Mengelola Kurikulum (Kaprodi)
  - UC2 Mengelola RPS (Dosen Pengampu)
  - UC3 Mengelola Nilai (Dosen Pengampu)
  - UC4 Melihat Radar CPL Mahasiswa (Kaprodi, Dosen Pengampu, Dosen Wali, Mahasiswa)
  - UC5 Melihat Matriks CPL (semua kecuali Mahasiswa)
  - UC6 Melihat Jejak Capaian («include» dari UC4)
- Aktor hanya **4**: Kaprodi, Dosen Pengampu, Dosen Wali, Mahasiswa.
- **GPM dan CQI adalah pengembangan berikutnya.** Keduanya **tidak digambar di diagram mana pun**, dan hanya disebut di laporan bagian *batasan / saran pengembangan*. Lihat bagian 4.
- Login bukan use case. Data akademik dianggap berasal dari SIAP (A-4).

## 2. Sumber kebenaran (urutan prioritas)

| No | Dokumen | Isi |
|---|---|---|
| 1 | [../baseline-bimbingan-20261210/README.md](../baseline-bimbingan-20261210/README.md) | 58 arahan dosen (AR-01..AR-58), dengan kutipan dan menit rekaman |
| 2 | [README.md](README.md) (kontrak) | K1–K17 (ringkasan AR), asumsi A-1..A-6, spesifikasi 6 UC, tabel milestone §8, pertanyaan Q1–Q6 |
| 3 | Kode: `obe/models.py`, `obe/*_views.py`, `obe/*_import.py`, `templates/obe/` | Nama kelas, atribut, sheet Excel, rute |
| 4 | [../../audit/2026-12-10/REANALISIS.md](../../audit/2026-12-10/REANALISIS.md) | Peringatan audit, termasuk soal penomoran kebutuhan (lihat F2) |

**Kalau dua sumber berbeda, jangan memilih sendiri.** Catat sebagai temuan di bagian 10.

## 3. Arahan dosen yang mengikat gambar

| AR | Arahan | Akibat untuk agen |
|---|---|---|
| AR-06..AR-09 | 6 UC; include hanya satu (UC6 dari UC4); radar agregat, Perkuliahan, dan Login bukan UC | Jangan menambah UC atau aktor |
| AR-11 | "Sebelum use case ada **GUI storyboard**" | Di laporan, storyboard ditaruh **sebelum** teks use case |
| AR-12 | **Milestone** = pemetaan: "UC 1 ketemu robustness berapa, sequence berapa, domain model apa" | Setiap gambar wajib punya kode yang bisa dirujuk di tabel jejak (R-1, SD-1, CD-1, dst.) |
| AR-13 | Diagram dibuat **dari database dan kode yang sudah ada**, dengan acuan buku Rosenberg | Nama di gambar diambil dari kode, bukan dikarang |
| AR-14 | "**Sesedikit mungkin**, asal tahu, nggak salah" | Targetnya 1 robustness dan 1 sequence per UC. Fitur di luar alur kontrak tidak digambar |
| AR-20, AR-22 | "Bobot" = `course_cpl_map.contribution`; alasan = `rationale`. Nama ikut database | Gunakan nama atribut asli (lihat tabel 6.0) |
| AR-33, AR-34, AR-44 | Tidak ada langkah GPM (RPS langsung terverifikasi); CQI dilewati dulu | Tidak ada lane, aktor, atau langkah GPM/CQI |
| AR-57 | "Istilah jangan yang aneh-aneh" | Pakai nama menu di aplikasi: Kurikulum, Radar CPL, Radar Mahasiswa, Matriks CPL, Perkuliahan, Jejak Capaian |
| AR-04 | Ke Pak Edy: tunjukkan **program**, bukan kode | Gambar dan storyboard harus bisa dibaca tanpa membuka kode |

**Catatan:** BPMN dan daftar functional requirements **tidak diminta langsung** oleh dosen. Keduanya diperlukan untuk Bab 3 laporan. Karena itu buat **ringkas**, dan selalu tautkan ke UC.

## 4. Di luar lingkup gambar (pengembangan berikutnya)

| Hal | Status di kode | Di laporan |
|---|---|---|
| Verifikasi RPS oleh GPM | Masih ada, tetapi dimatikan. Setelan `OBE_AUTO_VERIFY_RPS=1` (bawaan) membuat RPS langsung `Verified` oleh akun sistem "Aplikasi Verifikator" (`services.submit_and_verify_rps`) | Batasan: "verifikasi direncanakan lewat aplikasi verifikator terpisah" (AR-34) |
| CQI | Kode dan data tetap ada. Menu dan halaman `/cqi/` disembunyikan (404). Setelan `OBE_SHOW_CQI=0` | Saran pengembangan |
| Rekomendasi AI (`/ai/`), ekspor tabel (`/tables/`), Django Admin | Hanya untuk superuser | Tidak disebut, atau cukup di batasan |
| Edit kerangka lewat form (`/kurikulum/<id>/edit/`) | Tombol disembunyikan, rute tetap ada | Tidak disebut. Perubahan kerangka = impor versi baru (A-6) |

## 5. Aturan wajib

1. **Jangan ubah `db.sqlite3`.** Kalau perlu membaca, pakai `sqlite3 -readonly`. Jangan menjalankan `seed_* --reset`, `rebuild_cpl_import`, `replace_domain_seed`, atau perintah apa pun dengan `--apply`.
2. Jangan menyalin atau membuka `~/Downloads/Asesmen_CPL_Anonim.xlsx` (data nyata).
3. Jangan menulis password atau email di dokumen atau gambar.
4. **Jangan mengubah kode aplikasi** (`obe/`, `templates/`, `config/`). Tugas ini hanya dokumen dan gambar.
5. Jangan commit atau push.
6. Jangan menjalankan subagent atau agen paralel. Kerjakan berurutan.

### Konvensi gambar (KV-1..KV-9)

| Kode | Aturan |
|---|---|
| KV-1 | Pesan simpan ke entity selalu `simpan()` |
| KV-2 | Nama entity dalam bahasa Inggris, persis seperti di `models.py`. Boundary memakai nama "Halaman …", "Form …", "Berkas …", atau "Pesan …" |
| KV-3 | Nama operasi dalam bahasa Indonesia, snake_case. Operasi tingkat kelas diberi tanda `{kelas}` |
| KV-4 | Pembuatan objek: `«create» buat(…)` |
| KV-5 | Validasi isian di boundary: `validasi_isian()` |
| KV-6 | Galat: "tampilkan ulang … dengan pesan galat" |
| KV-7 | Robustness: aktor → boundary saja; boundary ↔ control; control ↔ entity/control. **Tidak boleh** boundary → entity. Nama control berupa kata kerja |
| KV-8 | Sequence: lifeline diambil dari robustness, control menjadi operasi, teks use case ada di margin kiri |
| KV-9 | Hitam putih |

**Alat gambar.** PlantUML **tidak terpasang**, dan isi diagram jangan dikirim ke server PlantUML online. Polanya: satu spesifikasi Python menghasilkan `.puml` dan `.png` (SVG → Chrome headless). Pustaka dan contohnya ada di [uc1-mengelola-kurikulum/sumber/](uc1-mengelola-kurikulum/sumber/) (`iconix_draw.py`, `spec_robustness_uc1.py`, `spec_sequence_uc1.py`). Cara menjalankannya ada di bagian 2 [uc1-mengelola-kurikulum/README.md](uc1-mengelola-kurikulum/README.md).

---

## 6. Peta proyek per UC (hasil penelusuran kode 11 Des)

Dipakai untuk F2, F5, dan BPMN. Rute diambil dari `config/urls.py`.

| UC | Aktor | Menu → rute | View | Kode logika | Berkas Excel | Tes utama |
|---|---|---|---|---|---|---|
| UC1 | Kaprodi | Kurikulum → `/kurikulum/`, `/kurikulum/template/kerangka/`, `/kurikulum/impor/`, `/kurikulum/<id>/`, `/kurikulum/<id>/target/edit/`, `/kurikulum/<id>/angkatan/` | `kaprodi_views.curriculum_list`, `curriculum_template`, `curriculum_import`, `curriculum_detail`, `target_edit`, `curriculum_cohort` | `kaprodi_import.py`, `kaprodi_edit.link_cohort` | Satu berkas: Petunjuk, Kurikulum, MataKuliah, CPL, Pemetaan_CPL, Target, Daftar_Periode | `KaprodiFlowTests`, `EditTargetTests`, `TemplateExcelBaruTests`, `KeputusanArTests` |
| UC2 | Dosen Pengampu | Perkuliahan → `/classes/` → `/classes/<id>/` (template: `/classes/<id>/template/rps/`, aksi: `/classes/<id>/aksi/`) | `views.classes`, `class_detail`, `class_template`, `class_action`; `dosen_views.rps_edit` | `dosen_import.py`, `services.submit_and_verify_rps` | Satu sheet `RPS_Kelas`, bagian [RPS] [Pertemuan] [CPMK] [CPMK_CPL] [Asesmen] [Asesmen_CPMK] | `DosenFlowTests`, `DosenEditorTests` |
| UC3 | Dosen Pengampu | Perkuliahan → Halaman Kelas (Unggah nilai, Rilis, Hitung capaian) | `views.class_action`, `class_template`; `dosen_views.score_edit` | `dosen_import.import_score_workbook`, `services.py` (rilis, hitung) | Satu tab, kolom `nim, nama, kode_asesmen, asesmen, skor_maks, nilai` | `DosenFlowTests`, `ImporNilaiLuarTests` |
| UC4 | 4 aktor | Radar Mahasiswa → `/students/` → `/students/<nim>/cpl/` (Mahasiswa langsung ke miliknya sendiri) | `views.students`, `student_cpl_detail` | `services.build_student_cpl_profile`, `permissions.classes_for` | — | `DosenWaliTests`, `MahasiswaNilaiSayaTests`, `KeputusanArTests` |
| UC5 | semua kecuali Mahasiswa | Matriks CPL → `/matriks/` | `views.matrix` | `views._cpl_context` | — | `OBETests`, `ImportedDashboardTests` |
| UC6 | via UC4 | Radar Mahasiswa → klik capaian → `/achievement/<id>/` | `views.trace` | `Achievement` → `AchievementSource` → `Score` | — | `KontrakEnamUseCaseTests` |
| (bukan UC) | Kaprodi | Beranda `/` (tombol pintasan), Radar CPL `/radar/` (agregat) | `views.dashboard`, `radar` | — | — | `KontrakEnamUseCaseTests` |
| (asumsi A-4) | Kaprodi (sementara) | Detail Kurikulum → Data Akademik (`/kurikulum/<id>/template/data-dasar/`, `/impor-data-dasar/`) | `kaprodi_views.basic_template`, `basic_import` | `akademik_import.py` | Data Akademik | `DataDasarTests` |

**Catatan Matriks CPL:** isinya **bukan** pemetaan MK–CPL. Barisnya mahasiswa, kolomnya CPL lalu MK, dan selnya berisi poin capaian (lihat docstring `views.matrix`).

---

## 7. FONDASI

### F1. BPMN terbaru — perlu sinkronisasi

**Status saat ini:**
- **Belum ada gambar.** Di [../bpmn-alur-end-to-end/](../bpmn-alur-end-to-end/) hanya ada brief [README.md](../bpmn-alur-end-to-end/README.md) dan [PANDUAN-MEMBACA.md](../bpmn-alur-end-to-end/PANDUAN-MEMBACA.md).
- Brief itu masih versi sebelum 10 Des: 6 lane, termasuk L4 GPM dan T14 CQI.

**Lane baru:**
1. Kaprodi
2. Dosen Pengampu
3. Sistem OBELIKS
4. Dosen Wali
5. Mahasiswa

Ditambah satu **pool luar SIAP** (black-box) untuk data akademik.

**Perubahan per elemen brief lama** (ID sesuai bagian 4 brief):

| ID lama | Lama | Baru | Dasar |
|---|---|---|---|
| T01 + D01 | Mengimpor kerangka (K-01..K-05) | "Mengunggah Excel kurikulum (kerangka, target, angkatan)" [UC1], K-01..K-06 | K11, AR-24, AR-27 |
| T02, G01, T03 | Periksa, valid?, simpan kerangka | Tetap. T03 menjadi "Menyimpan kurikulum, MK, CPL, pemetaan, target, dan menautkan angkatan" [UC1] | kode `import_curriculum_workbook` |
| G02, A01 | CPL tanpa pemetaan → peringatan | Tetap | UC1 alt 4c |
| T04, D02, T05 | Impor target terpisah | **Hapus** (sudah masuk T01/T03) | K11 |
| T06, A02 (lane L2) | Bagian Akademik menyiapkan data dasar (usulan K-16) | Pindah ke **pool SIAP**: "Menyediakan data akademik (kelas, pengampu, peserta, perwalian)", dengan message flow ke Sistem. Anotasi: "Asumsi A-4; saat ini diunggah lewat berkas Data Akademik" | A-4, AR-58, Q2 |
| T07, D03 | Mengunggah RPS | "Mengunggah Excel RPS (satu sheet)" [UC2] | K12, AR-30 |
| T08, T09, G03 | Ajukan, cek kelengkapan, lengkap? | Tetap [UC2] | |
| T10, G04, A03, alur #19 (lane L4 GPM) | GPM memverifikasi | **Hapus semua.** Ganti dengan service task di Sistem: "Menandai RPS terverifikasi (Aplikasi Verifikator)" | A-3, AR-33 |
| T11, D04, G05 | Unggah nilai | "Mengunggah Excel nilai (satu tab)" [UC3] | K13, AR-36 |
| T12 | Rilis nilai | Tetap [UC3] | AR-38 |
| T13, A04 | Hitung capaian | Tambah user task Dosen Pengampu "Menekan Hitung capaian", lalu service task T13 [UC3]. Anotasi A04: "Hanya Dosen Pengampu; Kaprodi tidak bisa" | K8, AR-43 |
| G06, T14, PG1 | Target tercapai? → CQI | **Hapus** | A-5, AR-44 |
| T15, T16 | Wali melihat daftar & capaian | "Membuka Radar Mahasiswa (mahasiswa bimbingan)" [UC4] → "Melihat Jejak Capaian" [UC6] | K15, AR-50, AR-53 |
| G07, T17 | Saran akademik | **Hapus** (wali hanya melihat) | AR-50 |
| (baru) | — | Kaprodi: "Melihat Radar Mahasiswa / Matriks CPL" [UC4, UC5] | AR-18, AR-47 |
| (baru) | — | Dosen Pengampu: "Melihat Radar Mahasiswa / Matriks CPL" [UC4, UC5] | AR-18 |
| (baru) | — | Mahasiswa: "Melihat Radar CPL sendiri" [UC4] → "Melihat Jejak Capaian" [UC6] | AR-54, AR-56 |

**Alur akhir:** setelah T13, pakai parallel gateway ke 4 tugas "melihat" (Kaprodi, Dosen Pengampu, Dosen Wali, Mahasiswa), lalu satu end event "Capaian terbaca".

**Hasil:**
- `../bpmn-alur-end-to-end/bpmn-alur-end-to-end.png` dan sumbernya (`.bpmn` atau `.drawio`)
- Perbarui tabel elemen dan tabel alur di README brief. Elemen yang dihapus ditandai "dihapus 11 Des (alasan)". Jangan dihapus diam-diam.

### F2. Functional requirements — K-01..K-15 dilengkapi dan diselaraskan

> **Sudah dikerjakan 11 Des:** tabel FR final, penyelarasan, dan jejak rinci ada di [fondasi/README.md](fondasi/README.md) §2, §3, §5. Agen penggambar **tidak perlu menulis ulang**; isi di bawah ini hanya latar.

**Peringatan penomoran (penting):**
- **K-01..K-15** (pakai tanda hubung) adalah *kebutuhan fungsional*. **K1..K17** (tanpa tanda hubung) adalah *keputusan bimbingan*. Di laporan, tulis kebutuhan sebagai "FR K-01".
- **K-16 sudah dipakai** sebagai *usulan* "Menyiapkan data akademik periode" (oleh Kaprodi) di [../trace-kebutuhan-vs-kode.md](../trace-kebutuhan-vs-kode.md) §7, [../alur-end-to-end-3-aktor.md](../alur-end-to-end-3-aktor.md), dan brief BPMN.
- Audit ([REANALISIS §8.3](../../audit/2026-12-10/REANALISIS.md)) mengingatkan: **jangan mendaur ulang nomor diam-diam.**
- Jadi K-16 **tetap K-16**, dengan status "**ditunda → asumsi A-4**, menunggu Q2 Pak Edy". Kebutuhan baru dimulai dari **K-17**.

**Sumber kebutuhan yang ada:**
- [../analisis-kebutuhan-kaprodi.md](../analisis-kebutuhan-kaprodi.md): K-01 Mengelola kurikulum, K-02 Mendaftarkan mata kuliah, K-03 Memetakan MK ke kurikulum, K-04 Membuat CPL, K-05 Menetapkan bobot kontribusi CPL, K-06 Menetapkan ambang dan target CPL
- [../analisis-kebutuhan-dosen-pengampu.md](../analisis-kebutuhan-dosen-pengampu.md): K-07 Menyusun RPS kelas, K-08 Merumuskan CPMK, K-09 Memetakan CPMK ke CPL, K-10 Menyusun asesmen → CPMK, K-11 Mengajukan RPS, K-12 Memasukkan nilai asesmen, K-13 Merilis nilai
- [../analisis-kebutuhan-dosen-wali.md](../analisis-kebutuhan-dosen-wali.md): K-14 Melihat daftar mahasiswa bimbingan, K-15 Melihat capaian CPL mahasiswa bimbingan

**Usulan tambahan** (tandai "usulan, menunggu persetujuan"):

| Kode | Kebutuhan | Aktor | Dasar |
|---|---|---|---|
| K-17 | Melihat radar CPL per mahasiswa sesuai hak akses, dengan filter "capaian sampai semester N" | Kaprodi (semua mahasiswa prodi), Dosen Pengampu (mahasiswa kelasnya), Mahasiswa (dirinya sendiri) | AR-07, AR-18, AR-52, AR-54, AR-55 |
| K-18 | Melihat matriks poin capaian mahasiswa per CPL dan mata kuliah, dengan filter | Kaprodi, Dosen Pengampu, Dosen Wali | AR-47 |
| K-19 | Menelusuri asal capaian CPL sampai nilai asesmen; nilai di bawah ambang diberi tanda | semua aktor UC4 | AR-49, AR-53, AR-56 |
| K-20 | Menghitung capaian CPL dari nilai yang sudah dirilis | Dosen Pengampu (memicu), Sistem | AR-43 |

**Kalimat lama yang perlu diselaraskan.** Jangan ganti nomornya; ganti kolom "cara di aplikasi" saja.

| FR | Cara lama | Cara sekarang |
|---|---|---|
| K-01..K-06 | Form per entity, target di berkas terpisah | Satu unggahan Excel UC1. K-06 juga bisa diubah lewat Edit target (alt 6a) |
| K-07..K-10 | Beberapa sheet RPS | Satu sheet `RPS_Kelas` dengan dropdown dan sel terkunci |
| K-11 | Diajukan lalu diverifikasi GPM | Diajukan lalu langsung terverifikasi otomatis (A-3) |
| K-12 | Kolom A1/A2 per asesmen | Satu baris per nilai (AR-37) |

**Hasil:** `kontrak-6-use-case/fondasi/functional-requirements.md` (buat foldernya). Kolomnya:

| Kode | Kebutuhan | Aktor | Cara di aplikasi | UC | Sumber (berkas analisis + AR/K) | Status (aktif / ditunda / usulan) |
|---|---|---|---|---|---|---|

### F3. Use case diagram enam UC — sudah tersedia

[use-case-6.png](use-case-6.png) / [.svg](use-case-6.svg), dibuat oleh [sumber/gambar_use_case.py](sumber/gambar_use_case.py).

**Cukup periksa:**
- 4 aktor, tanpa GPM
- UC6 «include» dari UC4
- UC5 tidak terhubung ke Mahasiswa
- garis tidak memotong elips

Jangan menggambar ulang kecuali ada temuan.

### F4. Initial domain model — sudah tersedia (33 kelas)

[domain-model/domain-model.png](domain-model/domain-model.png), dibuat oleh `domain-model/sumber/spec_domain.py`. Sudah dicek otomatis cocok dengan `models.py`; lihat [domain-model/README.md](domain-model/README.md).

**Jangan diubah.** Ini versi "initial". Versi "updated" untuk UC1 ada di U4.

### F5. Pemetaan kebutuhan → UC — perlu finalisasi

> **Sudah dikerjakan 11 Des:** Requirements Allocation Matrix dan uji kecukupan ada di [fondasi/README.md](fondasi/README.md) §4. Tugas agen tinggal **menggambar G1** (`fondasi/matriks-fr-uc.png`) sesuai brief di §9 berkas itu.

| FR | UC | Bagian di UC1–UC6 | Catatan |
|---|---|---|---|
| K-01 Mengelola kurikulum | UC1 | sheet `Kurikulum` (kode, versi, anggaran_poin) | |
| K-02 Mendaftarkan mata kuliah | UC1 | sheet `MataKuliah` (kode, nama, sks) | |
| K-03 Memetakan MK ke kurikulum | UC1 | kolom `semester` di `MataKuliah` → `CurriculumCourse` | |
| K-04 Membuat CPL | UC1 | sheet `CPL` | |
| K-05 Menetapkan bobot kontribusi | UC1 | sheet `Pemetaan_CPL` (kontribusi > 0 dan ≤ 1) | AR-21 |
| K-06 Menetapkan ambang dan target | UC1 | sheet `Target` + alt 6a Edit target | Impor target periode baru = fitur di luar teks (lihat U2) |
| K-07 Menyusun RPS kelas | UC2 | bagian [RPS], [Pertemuan] | |
| K-08 Merumuskan CPMK | UC2 | bagian [CPMK] | |
| K-09 Memetakan CPMK ke CPL | UC2 | bagian [CPMK_CPL] | |
| K-10 Menyusun asesmen → CPMK | UC2 | bagian [Asesmen], [Asesmen_CPMK] | |
| K-11 Mengajukan RPS | UC2 | langkah akhir; langsung terverifikasi | A-3 |
| K-12 Memasukkan nilai asesmen | UC3 | unggah Excel nilai | |
| K-13 Merilis nilai | UC3 | tombol Rilis | AR-38 |
| K-14 Melihat daftar mahasiswa bimbingan | UC4 | daftar Radar Mahasiswa (difilter perwalian) | |
| K-15 Melihat capaian CPL mahasiswa bimbingan | UC4 (+UC6) | radar satu mahasiswa | |
| K-16 Menyiapkan data akademik *(ditunda)* | — | asumsi A-4 | menunggu Q2 |
| K-17 *(usulan)* Radar per mahasiswa | UC4 | | |
| K-18 *(usulan)* Matriks CPL | UC5 | | |
| K-19 *(usulan)* Jejak capaian | UC6 | | |
| K-20 *(usulan)* Hitung capaian | UC3 | langkah Hitung capaian | |

**Aturan finalisasi:**
- Setiap FR aktif masuk **tepat satu UC** (UC6 boleh ditandai "+" sebagai include).
- Setiap UC punya **minimal satu FR**.
- FR yang ditunda menunjuk ke asumsi.

**Hasil:**
- `kontrak-6-use-case/fondasi/pemetaan-kebutuhan-uc.md`
- gambar matriks FR × UC (centang, hitam putih): `fondasi/matriks-fr-uc.png`

---

## 8. PAKET UC1 — folder [uc1-mengelola-kurikulum/](uc1-mengelola-kurikulum/)

### 8.0 Nama asli yang wajib dipakai (dari `obe/models.py` dan `obe/kaprodi_import.py`)

| Excel (sheet.kolom) | Kelas.atribut | Catatan |
|---|---|---|
| Kurikulum.kode, versi, anggaran_poin | `Curriculum.code`, `version`, `total_points` | `status`, `owner`, `approved_at` diisi sistem |
| Kurikulum.angkatan | `Cohort.entry_year` + `Cohort.curriculum` (FK) | Ditautkan lewat `kaprodi_edit.link_cohort` |
| MataKuliah.kode, nama, sks | `Course.code`, `name`, `credits` | Course milik `Program` |
| MataKuliah.semester | `CurriculumCourse.semester` | Penghubung Curriculum–Course |
| CPL.kode, pernyataan | `Cpl.code`, `statement` | FK ke `Curriculum` |
| Pemetaan_CPL.kode_mk, kode_cpl, kontribusi, alasan | `CourseCplMap.curriculum_course`, `cpl`, `contribution`, `rationale` | AR-20, AR-22 |
| Target.kode_cpl, periode, ambang, target | `OutcomeTarget.cpl`, `period`, `threshold`, `target_percent` | `formula` → `FormulaPolicy`, `set_by` → `AppUser`. **OutcomeTarget tidak punya FK ke Curriculum**; hubungannya lewat `Cpl` |
| Daftar_Periode.periode | `Period.code` | Hanya rujukan dropdown |

### U0. README UC1 — perlu diperbaiki

Tabel bagian 1 [uc1-mengelola-kurikulum/README.md](uc1-mengelola-kurikulum/README.md) baris 4 masih merujuk `robustness-uc1.png`/`.puml`. **Kedua berkas itu sudah dihapus** dan diganti dua berkas (lihat U3). Perbarui setelah U3 diputuskan.

### U1. GUI storyboard — sudah tersedia (cek cepat saja)

[storyboard.md](uc1-mengelola-kurikulum/storyboard.md) berisi 19 PNG, semuanya tangkapan layar aplikasi asli. Gambar `03`, `03b`, `04a2`, dan `06*` **sudah dipotret ulang 11 Des pukul 01:23**, setelah perubahan kode terakhir pukul 00:58. Jadi tidak perlu dipotret ulang.

Cukup cek tiga hal:
- label "Data Akademik" (bukan "data dasar")
- kolom `angkatan` ada di sheet Kurikulum
- tombol "Edit kerangka" tidak ada

Kalau tetap perlu memotret ulang, pakai `sumber/capture.py`.

Sesuai AR-11, di laporan storyboard ditaruh **sebelum** teks use case.

### U2. Use case specification — sudah tersedia

[teks-use-case.md](uc1-mengelola-kurikulum/teks-use-case.md) berisi 38 kalimat bernomor dengan label sumber. Teks ini dibuat oleh `sumber/gen_docs.py`, jadi **jangan disunting tangan**.

**Isi:**
- alur utama: 1.1–6.1
- alternatif: 4a (isian salah, termasuk galat angkatan), 4b (versi ganda), 4c (CPL tanpa pemetaan), 6a (edit target), 6b (tambah angkatan)

**Fitur yang sengaja tidak masuk teks** (AR-14; lihat bagian "di luar teks UC1" di berkas itu):
- impor target periode baru (calon alternatif 6c, bila Pak Edy meminta)
- konversi workbook
- Data Akademik
- Edit kerangka

**Jangan digambar.**

**Cek:** setiap nama boundary, control dan entity di teks sama dengan di robustness.

### U3. Robustness diagram — sudah tersedia, **jumlah perlu keputusan**

Saat ini ada dua berkas (dibuat 11 Des 01:04):
- [robustness-uc1-utama.png](uc1-mengelola-kurikulum/robustness-uc1-utama.png): alur utama, 4a, 4b, 4c
- [robustness-uc1-alternatif-6a-6b.png](uc1-mengelola-kurikulum/robustness-uc1-alternatif-6a-6b.png): 6a, 6b

AR-14 meminta sesedikit mungkin, jadi rekomendasinya **1 robustness per UC**. Keputusannya dari pemilik repo, ditulis di prompt pembuka:
- **(a) gabung:** buat `robustness-uc1.png` (kode R-1), muat di satu halaman A4 lanskap. Setelah gambar gabungan jadi, hapus dua berkas lama dan sesuaikan `spec_robustness_uc1.py`.
- **(b) pisah:** biarkan, beri kode R-1a dan R-1b.

Kalau keputusan belum ada, **kerjakan butir lain dulu**, lalu tanya pemilik.

Apa pun pilihannya, cek KV-7: tidak ada garis boundary → entity, dan control berupa kata kerja.

### U4. Updated domain model — perlu diperiksa

**Maksudnya (Rosenberg):** setelah robustness, domain model diperbarui dengan entity atau atribut yang ternyata dipakai oleh use case.

**Tugas:**
1. Ambil entity UC1 dari robustness: `Program`, `Curriculum`, `Course`, `CurriculumCourse`, `Cpl`, `CourseCplMap`, `OutcomeTarget`, `Period`, `FormulaPolicy`, `Cohort`. Ini 10 kelas, semuanya ada di domain model awal.
2. Bandingkan atribut yang dipakai UC1 (tabel 8.0) dengan yang tergambar di domain model awal. Catat yang belum tergambar atau namanya berbeda.
3. Gambar **potongan domain model UC1** (10 kelas, beserta relasi dan multiplisitas dari domain model awal). Beri tanda pada atribut yang baru terlihat penting setelah robustness, misalnya dengan catatan `«dipakai UC1»`.

**Hasil:**
- `uc1-mengelola-kurikulum/domain-model-uc1.png` + `.puml` (kode DM-1)
- satu paragraf di README UC1: "Perubahan dari domain model awal: …". Kalau tidak ada perubahan, tulis "tidak ada perubahan" beserta buktinya.

### U5. Sequence diagram — sudah tersedia

| Kode | Berkas | Isi |
|---|---|---|
| SD-1 (1/2) | [sequence-uc1-utama.png](uc1-mengelola-kurikulum/sequence-uc1-utama.png) | 48 pesan, alur utama + 4a, 4b, 4c |
| SD-1 (2/2) | [sequence-uc1-alternatif-6a-6b.png](uc1-mengelola-kurikulum/sequence-uc1-alternatif-6a-6b.png) | 21 pesan, 6a, 6b |

Dua halaman wajar untuk sequence yang panjang, **meski robustness digabung**. Tambahkan saja judul "SD-1 (1/2)" dan "SD-1 (2/2)".

**Cek:** setiap control di robustness muncul minimal sekali sebagai operasi di sequence.

### U6. Contoh class diagram UC1 — **belum ada**, perlu dibuat

**Cara membuat (Rosenberg, Critical Design Review):**
1. Ambil 10 kelas dari U4, beserta atribut aslinya (tabel 8.0).
2. Tambahkan **operasi dari pesan sequence yang masuk ke kelas itu**. Salin dari kolom "Pesan sequence" di [jejak-uc1.md](uc1-mengelola-kurikulum/jejak-uc1.md); jangan mengarang. Contoh:

   | Kelas | Operasi (nomor pesan) |
   |---|---|
   | `Program` | `cari_milik_kaprodi(akun) {kelas}` (U3), `cari(id) {kelas}` (U14) |
   | `Curriculum` | `cek_versi_ganda(program, kode, versi) {kelas}` (U17), `«create» buat(program, kode, versi, anggaran_poin, pemilik)` (U23), `simpan()` (U24), `cari(id) {kelas}` (U42) |
   | `Course` | `cari_kode_lama(program, kode) {kelas}` (U18), `«create» buat(program, kode, nama, sks)` (U25), `simpan()` |
   | `Cpl` | `«create» buat(kurikulum, kode, pernyataan, pemilik)` (U29), `simpan()`, `cari_terbaru(kurikulum) {kelas}` (U45) |
   | `OutcomeTarget` | `periksa_target(baris, kode_cpl, program) {kelas}` (U19), `«create» buat(cpl, periode, formula, ambang, target, penetap)` (U33), `simpan()` |
   | `Period` | `cari_semua() {kelas}` (U8), `cari_kode(periode) {kelas}` (U20) |
   | `FormulaPolicy` | `cari_berlaku(program, periode) {kelas}` (U21) |
   | `Cohort` | `tautkan_ke(kurikulum, tahun) {kelas}` (U35) |
   | kelas lain | lihat jejak-uc1.md, termasuk pesan A1..A21 dari SD-1 (2/2) |

3. Operasi `{kelas}` digambar **bergaris bawah** (notasi UML untuk static).
4. **Control tidak digambar sebagai kelas** (Rosenberg). Kalau ingin menunjukkan letak logika di kode, pakai kotak catatan, misalnya "Periksa kerangka → `kaprodi_import._parse_frame`".
5. Relasi dan multiplisitas sama dengan domain model.

**Hasil:**
- `uc1-mengelola-kurikulum/class-uc1.png` + `.puml` + `sumber/spec_class_uc1.py` (kode CD-1)
- tabel "Operasi ← nomor pesan" di README UC1

### U7. Traceability matrix UC1 — sudah tersedia, perlu diperbarui

[jejak-uc1.md](uc1-mengelola-kurikulum/jejak-uc1.md) menelusuri: kalimat → layar → boundary/control/entity → pesan → kode (file:baris) → tes. Berkas ini dibuat oleh `sumber/gen_docs.py`.

**Setelah U3, U4 dan U6:**
- Ganti kode RU/RA dengan R-1 (atau R-1a/R-1b).
- Tambahkan kolom **"Kelas (CD-1)"**.
- Di atas tabel, tambahkan **baris milestone UC1** (AR-12):

  ```
  UC1 ← FR K-01..K-06 | Storyboard 19 layar | R-1 | SD-1 (1/2, 2/2) | DM-1 | CD-1 | N tes
  ```

  N = jumlah tes unik di kolom Tes, dihitung oleh skrip.

  Penerima pesan harus diambil dari `spec_sequence_uc1.py`. Contoh: `cari_terbaru` diterima `Cpl`, bukan `OutcomeTarget`.

Ubah `gen_docs.py`, lalu bangkitkan ulang. **Jangan menyunting tangan.**

---

## 9. Urutan kerja dan definisi selesai

| Urutan | Butir | Alasan |
|---|---|---|
| 1 | F2 → F5 | Dasar pemetaan untuk semua gambar lain |
| 2 | U4 → U6 | U6 satu-satunya artefak UC1 yang belum ada |
| 3 | U3 (setelah keputusan) → U5 → U7 → U0 | Merapikan dan menyambung jejak |
| 4 | U1, U2, F3, F4 | Hanya pemeriksaan |
| 5 | F1 | Paling besar dan tidak menghalangi butir lain |

```
Fondasi
[ ] F1 BPMN: 5 lane + pool SIAP; tanpa GPM, CQI, saran; setiap tugas berlabel [UCx]; README brief diperbarui
[x] F2 fondasi/README.md §2–§3 (K-01..K-15 diselaraskan, K-16 ditunda, usulan K-17..K-20)
[ ] F3 use-case-6.png dicek
[ ] F4 domain-model.png tidak diubah
[~] F5 fondasi/README.md §4 sudah; tinggal gambar fondasi/matriks-fr-uc.png (G1)

Paket UC1
[ ] U0 README UC1 tidak lagi merujuk robustness-uc1 lama
[ ] U1 storyboard dicek (3 hal)
[ ] U2 nama di teks = nama di robustness
[ ] U3 robustness sesuai keputusan; lolos KV-7
[ ] U4 domain-model-uc1.png (DM-1) + paragraf perubahan
[ ] U5 judul SD-1 (1/2), (2/2); setiap control muncul di sequence
[ ] U6 class-uc1.png (CD-1): atribut asli + operasi dari sequence, tanpa kelas control
[ ] U7 jejak-uc1.md dibangkitkan ulang: kode R-1, kolom CD-1, baris milestone
```

## 10. Laporan agen penggambar

*(diisi oleh agen)*

Isinya:
- berkas yang dibuat atau diubah (path lengkap)
- butir yang belum selesai dan alasannya
- **temuan**: perbedaan antara dokumen, gambar, dan kode

Jangan menjawab Q1–Q6 kontrak atau U-4..U-7 baseline sendiri. Cukup catat.
