# Rencana dan trace implementasi Dosen Pengampu

> **Pembaruan 10 Desember 2026 (setelah bimbingan).** Yang berlaku sekarang ada di [kontrak 6 use case](../iconix/kontrak-6-use-case/README.md). Perubahan untuk Dosen Pengampu:
> - **K12:** template RPS sekarang **satu sheet `RPS_Kelas`**, dengan penanda `[Bagian]`, dropdown kode, dan sel terkunci. Berkas enam sheet lama tetap diterima. Editor di browser memakai `rps_template_tables`.
> - **K13:** template nilai sekarang **satu tab** (`nim, nama, kode_asesmen, asesmen, skor_maks, nilai`). Format kolom A1/A2 lama tetap diterima.
> - **K4:** verifikasi RPS dianggap dilakukan aplikasi lain. Di kode, alur GPM (verifikasi/kembalikan) masih ada dan dipakai sebagai pengganti saat demo.
> - Menu "Kelas & RPS" sekarang bernama **Perkuliahan**, dengan filter tahun ajaran dan semester. Tombol Hitung capaian hanya untuk dosen kelas.
> - Isi di bawah adalah catatan sebelum bimbingan.

Tanggal: 10 Desember 2026. Aplikasi: `obe-django`. Acuan awal: commit `2a74461` ditambah perubahan kerja Kaprodi yang belum di-commit. Dokumen ini mencatat pekerjaan yang diminta pengguna setelah analisis gap, bukan pengesahan SRS baru oleh dosen pembimbing.

## 1. Tujuan dan batas keputusan

Menutup hambatan alur Dosen Pengampu dari penyusunan RPS sampai hasilnya dapat ditelusuri. Django dan kontrak Excel yang sudah berjalan dipertahankan. Form browser menjadi cara lain untuk memasukkan data ke validator dan layanan yang sama.

Acuan:

- [Penurunan kebutuhan Dosen Pengampu](../iconix/analisis-kebutuhan-dosen-pengampu.md): K-07–K-13, terutama bagian 3, 4, 6, 8, 9.
- [Handoff Dosen](../handoff/2026-12-10/20-dosen-pengampu.md) dan [GPM](../handoff/2026-12-10/30-gpm.md).
- [Audit kode dan data](../audit/2026-12-10/REANALISIS.md), [bukti profil](../audit/2026-12-10/profile-probe.json).
- Implementasi aktual: `obe/dosen_import.py`, `obe/services.py`, `obe/views.py`, `templates/obe/class_detail.html`, `DosenFlowTests`.

Keputusan pelaksanaan:

1. Data acuan `db.sqlite3` tidak ditulis. Tes memakai database sementara; browser memakai data dummy terpisah.
2. Simpan RPS selalu menghasilkan versi Draft baru. Versi lama, nilai, dan snapshot capaian tidak ditimpa.
3. Draft tetap berarti RPS lengkap yang belum diajukan. Penyimpanan RPS sebagian belum menjadi kontrak aplikasi; editor menampilkan kesalahan tanpa membuang isian.
4. GPM dapat mengembalikan RPS Submitted menjadi Draft dengan alasan wajib. Isi versi yang dikembalikan dipertahankan; dosen memperbaikinya menjadi versi baru. Hanya GPM prodi terkait, bukan penulis RPS, dapat mengambil keputusan.
5. Penggunaan ulang RPS terbatas pada kelas yang diampu pengguna, dengan mata kuliah dan kurikulum yang sama. Tidak menyalin nilai, persetujuan, atau target. Pemetaan tetap divalidasi terhadap bobot Approved kelas tujuan.
6. Koreksi nilai Draft tetap pada attempt yang sama. Released tetap terkunci. Koreksi setelah Released memerlukan keputusan tentang pemberi persetujuan, alasan, dan dampak snapshot; jangan menciptakan kewenangan baru hanya karena kolom `attempt` tersedia.
7. Profil yang hilang setelah revisi CPMK diperbaiki dari jejak hasil perhitungan yang sudah sah. Tidak membuat target CPMK baru atau menyalin target lama secara diam-diam.
8. Rumus profil metode poin dan rumus snapshot kelas tidak disamakan tanpa keputusan domain. Keduanya diberi label dan jejak yang jelas; angka lama tidak dihitung ulang otomatis.
9. Kelas, penugasan pengampu, dan peserta tetap prasyarat dari pengelola akademik. Penautan angkatan Kaprodi sudah dikerjakan pada pekerjaan sebelumnya.

Pembatasan `KEPUTUSAN-MVP.md` terhadap perubahan Dosen adalah batas tugas executor Kaprodi. Permintaan pengguna sekarang secara eksplisit mengalihkan lingkup ke implementasi Dosen; perubahan layanan Dosen yang diperlukan termasuk lingkup ini. Perlindungan data, versi, dan larangan migrasi tetap dipatuhi.

## 2. Matriks aksi → kontrak → perubahan → bukti

| ID | Aksi pengguna | Kondisi sebelum pekerjaan | Hasil implementasi yang dituju | Batas data dan hak akses | Uji penerimaan |
|---|---|---|---|---|---|
| DP-01 / K-07 | Buka kelas dan susun RPS | Template Excel terisi hanya dari kelas yang sama; tabel baca | Editor browser terisi dari RPS terbaru; pilihan memakai RPS kelas lain yang sesuai | Pengampu ditugaskan; `Rps`, `RpsMeeting`; tepat 16 pertemuan | T01, T02, T03 |
| DP-02 / K-08 | Tambah/ubah CPMK | Excel; perubahan pernyataan membuat versi CPMK baru | Editor kode, pernyataan, ranah dan level Bloom; tambah/hapus baris | CPMK milik mata kuliah; level 1–6; versi lama tidak berubah | T01, T02, T08 |
| DP-03 / K-09 | Petakan CPMK ke CPL | Excel; CPL harus punya bobot Approved | Editor pemetaan dan daftar CPL yang diizinkan | `RpsCpmk → CpmkCplMap → CourseCplMap`; tidak mengubah bobot Kaprodi | T02, T03 |
| DP-04 / K-10 | Susun asesmen dan bobot CPMK | Excel; rubrik satu kriteria otomatis | Editor asesmen dan alokasi CPMK; validator yang sama | Total asesmen = 1; alokasi per asesmen = 1; semua CPMK terukur; rubrik bawaan | T01, T02 |
| DP-05 / K-11 | Ajukan dan revisi RPS | Ajukan tersedia; Submitted menghalangi unggah, belum ada pengembalian | GPM mengembalikan dengan catatan, dosen membaca alasan lalu menyimpan revisi dan mengajukan ulang | `Submitted → Draft`; `Approval` dan `AuditLog`; bukan verifikasi sendiri | T04, T05 |
| DP-06 / K-12 | Isi/koreksi nilai | Excel saja; Draft dapat ditimpa, Released dilewati | Form nilai per mahasiswa untuk asesmen RPS Verified; koreksi Draft, Released hanya baca | NIM/enrollment dan assessment ditentukan server; rentang skor; rubrik satu kriteria | T06, T07 |
| DP-07 / K-13 | Rilis nilai | Sudah atomic, rubrik divalidasi, Released terkunci | Tetap menggunakan layanan rilis; petunjuk langkah berikutnya jelas | `Score Draft → Released`; audit; tidak menciptakan attempt koreksi resmi | T07, regresi existing |
| DP-08 / hasil | Hitung dan telusuri hasil | Tombol hitung tersedia; profil dapat kosong saat ID CPMK berubah | Profil memakai jejak CPL untuk memperoleh nilai CPMK jika snapshot target CPMK tidak tersedia | Hanya Completed + Student milik mahasiswa; sumber frozen, bukan skor Draft saat ini | T08, T09 |
| DP-09 / hasil | Pahami angka profil vs kelas | Metode poin dan snapshot berbeda namun mudah disangka angka yang sama | Label metode profil serta tautan nilai snapshot CPL per mata kuliah | Tidak mengganti rumus, ambang, target, atau data historis | T09, browser |
| DP-10 / status | Kenali versi yang sedang dikerjakan | Langkah pengajuan bisa tampak selesai karena versi lama Verified | Status penyusunan mengikuti versi terbaru; versi sumber nilai ditampilkan terpisah | Versi lama Verified tetap boleh menjadi sumber nilai saat revisi belum Verified | T10 |

## 3. Alur dan tanggung jawab

```mermaid
flowchart TD
  A[Pengelola akademik: kelas, pengampu, peserta] --> B[Dosen membuka kelas yang diampu]
  K[Kaprodi: kurikulum, MK, CPL, bobot dan target] --> B
  B --> C[Pilih RPS terbaru atau gunakan ulang kelas sesuai]
  C --> D[Isi RPS, 16 pertemuan, CPMK, pemetaan dan asesmen]
  D --> E{Validasi seluruh struktur}
  E -->|Gagal| D
  E -->|Lolos| F[Simpan versi Draft baru]
  F --> G[Dosen ajukan RPS]
  G --> H[GPM meninjau Submitted]
  H -->|Kembalikan + alasan| I[Draft dengan riwayat keputusan]
  I --> D
  H -->|Verifikasi| J[RPS Verified]
  J --> L[Dosen isi atau koreksi nilai Draft]
  L --> M[Rilis nilai: validasi rubrik dan kunci]
  M --> N[Hitung capaian secara eksplisit]
  N --> O[Snapshot CPL dan jejak sumber]
  O --> P[Profil mahasiswa dan metode poin]
```

Jalur utama boundary/controller/entity:

| Boundary (halaman) | Controller/layanan | Entity yang ditulis/dibaca |
|---|---|---|
| Detail kelas → editor RPS | `dosen_views.rps_edit` → `dosen_forms.save_rps_edit` → `import_rps_workbook` | Rps, RpsMeeting, Cpmk, RpsCpmk, CpmkCplMap, Assessment, AssessmentCpmkMap, Rubric, RubricItem, AuditLog |
| Detail kelas → Ajukan | `class_action` → `submit_rps` | Rps, AuditLog |
| Detail kelas GPM → Kembalikan | `class_action` → `return_rps` | Rps, Approval, AuditLog/JsonDocument |
| Detail kelas GPM → Verifikasi | `class_action` → `verify_rps` | Rps, Approval, AuditLog |
| Detail kelas → editor nilai | `dosen_views.score_edit` → `dosen_forms.save_score_edit` → `import_score_workbook` | Score, RubricScore, AuditLog |
| Detail kelas → Rilis | `class_action` → `release_class_scores` → `release_score` | Score, AuditLog |
| Detail kelas → Hitung | `class_action` → `calculate_class` | CalculationRun, Achievement, AchievementSource, AchievementMember, Cqi |
| Profil mahasiswa | `student_cpl_detail` → `build_student_cpl_profile` | Baca snapshot + sumber; tidak menulis target/skor |

## 4. Urutan implementasi dan pagar konsistensi

### Tahap A — hasil tetap terlihat setelah CPMK direvisi

- Temukan pasangan run/CPMK yang tidak mempunyai Achievement CPMK, tetapi muncul pada AchievementSource CPL.
- Rekonstruksi nilai CPMK dari `SUM(standardized_score × coefficient) / SUM(coefficient)` untuk cabang CPMK pada satu Achievement CPL. Normalisasi menghilangkan faktor jalur CPL; tidak memerlukan target CPMK buatan.
- Utamakan snapshot CPMK yang memang tersedia; jangan menghitung kontribusi ganda dari CPL berbeda.
- Pertahankan formula profil poin. Tampilkan nilai snapshot CPL dan tautan jejak agar perbedaan metode dapat dijelaskan.
- Uji revisi pernyataan CPMK, sebagian target hilang, nilai Draft berubah setelah snapshot, dan regresi profil yang lama.

### Tahap B — siklus review RPS

- Layanan transactional dengan pemeriksaan role, kelas/prodi, penulis berbeda, status Submitted, alasan tidak kosong.
- Simpan Approval Submitted→Draft, identitas reviewer, waktu, dan audit yang memuat alasan.
- Tampilkan riwayat keputusan kepada staf kelas, termasuk catatan versi sebelumnya setelah revisi.
- Form keputusan membawa ID RPS yang dilihat; permintaan lama tidak boleh memutuskan versi baru tanpa dilihat.

### Tahap C — editor RPS dan penggunaan ulang

- Django formsets memakai struktur enam sheet yang sudah ada.
- Prefill dari builder template; penyimpanan melalui importer existing. Tambah/hapus baris berlaku pada versi baru.
- Reuse hanya dari queryset yang dibatasi assignment + mata kuliah + kurikulum. GET hanya mengisi form, tidak membuat data.
- Sertakan versi dasar pada form dan periksa kembali dalam transaksi. Jika orang lain menyimpan versi baru, tolak form lama dengan pesan dan tetap tampilkan isian.
- Kunci kelas selama membuat versi untuk menghindari dua permintaan mengambil nomor versi yang sama. Penomoran CPMK lintas kelas dikunci lewat mata kuliah.
- Input numerik non-finite (NaN/Infinity) ditolak oleh validator, bukan menjadi error 500.

### Tahap D — editor nilai

- Satu halaman per mahasiswa dengan pilihan peserta kelas. Maksimum ukuran form mengikuti jumlah asesmen, sehingga kelas 200 mahasiswa tidak membuat ribuan input dalam satu POST.
- Nama/NIM peserta dan kode asesmen berasal dari server. Nilai Released ditampilkan terkunci.
- Nilai kosong dilewati seperti impor Excel. Simpan tidak merilis atau menghitung otomatis.
- Cegah form lama menimpa koreksi orang lain atau berpindah ke RPS Verified baru. Seluruh perubahan satu simpan atomic.
- Rubrik multi-kriteria tetap memerlukan alur rubrik tersendiri, bukan diratakan diam-diam ke skor total.

### Tahap E — verifikasi dan serah-terima

- Jalankan seluruh tes Django, system check, dan pemeriksaan tidak ada migrasi baru.
- Browser pada data dummy: susun/revisi RPS → pengembalian GPM → ajukan/verifikasi → isi/koreksi nilai → rilis → hitung → profil.
- Periksa desktop dan mobile untuk form baru, pesan validasi, batas hak akses dan console.
- Catat hasil aktual di bagian 6. Hash database acuan sebelum/sesudah harus sama.

## 5. Skenario penerimaan terperinci

| ID | Skenario | Hasil wajib |
|---|---|---|
| T01 | Dosen membuka editor terisi, mengubah pernyataan CPMK dan menyimpan | Draft versi berikutnya; versi sebelumnya dan target Kaprodi tetap; audit tersedia |
| T02 | CPL tidak diizinkan, bobot salah, minggu tidak lengkap, atau angka non-finite | Kesalahan terlihat; tidak ada RPS/CPMK/asesmen parsial; isian browser tetap |
| T03 | Reuse dari kelas sesuai dan percobaan sumber/tujuan di luar assignment atau kurikulum | Sumber sesuai dapat dipakai; lainnya 403/404; tidak ada kebocoran data atau mutasi pada GET |
| T04 | GPM mengembalikan dengan alasan lalu dosen revisi dan ajukan lagi | Draft; riwayat alasan tetap terlihat pada versi baru; dapat diajukan dan diverifikasi |
| T05 | Alasan kosong; bukan GPM; self-review; bukan Submitted; ID versi lama | Ditolak tanpa perubahan status atau audit palsu |
| T06 | Nilai baru → koreksi Draft → nilai di luar rentang/NaN; form kedaluwarsa | Nilai/rubrik konsisten; invalid atomic; koreksi terbaru tidak tertimpa form lama |
| T07 | Rilis nilai dan kirim form/edit Excel lama | Released tidak berubah; tidak muncul attempt baru; hitung tetap eksplisit |
| T08 | Revisi CPMK sehingga tidak ada target CPMK versi baru; hitung CPL | Capaian CPL tersimpan; profil tetap berisi kelompok CPL dan rincian CPMK; target tidak dibuat otomatis |
| T09 | Baca profil setelah skor berjalan berubah | Nilai rincian berasal dari AchievementSource snapshot; formula poin tetap; tautan snapshot CPL benar |
| T10 | Versi lama Verified, versi terbaru Draft/Submitted | Langkah penyusunan mengikuti versi terbaru; sumber nilai lama diberi keterangan eksplisit |

## 6. Pelaksanaan dan hasil aktual

Status awal: rencana dicatat; baseline 57 tes lolos.

### 6.1 Tahap A–D: kode (diperiksa 10 Des)

| Tahap | Realisasi | Berkas |
|---|---|---|
| A. Profil setelah revisi CPMK | `_profile_cpmk_results` merekonstruksi nilai CPMK dari `AchievementSource` (Σ skor × koefisien ÷ Σ koefisien); snapshot CPMK eksplisit diutamakan; tautan `cpl_snapshot` per mata kuliah; label metode poin di profil | `obe/services.py`, `templates/obe/student_cpl_detail.html` |
| B. Review RPS | `return_rps` (GPM prodi, bukan penulis, hanya Submitted, catatan wajib ≤ 4000) → Draft + `Approval` + audit `ReturnRPS`; `rps_id` di form menolak keputusan atas versi yang tidak dilihat; riwayat review di halaman kelas | `obe/services.py`, `obe/views.py`, `templates/obe/class_detail.html` |
| C. Editor RPS + reuse | Formset enam bagian, prefill dari builder template, simpan lewat `import_rps_workbook`; reuse dibatasi penugasan + mata kuliah + kurikulum; token versi menolak form kedaluwarsa; kunci kelas dan mata kuliah saat membuat versi; angka non-finite ditolak | `obe/dosen_forms.py`, `obe/dosen_views.py`, `obe/dosen_import.py`, `templates/obe/rps_edit.html` |
| D. Editor nilai | Satu mahasiswa per halaman; Released terkunci (disabled); koreksi Draft pada attempt yang sama; token status menolak form kedaluwarsa; simpan lewat `import_score_workbook` | `obe/dosen_forms.py`, `obe/dosen_views.py`, `templates/obe/score_edit.html` |
| T10 status | Langkah penyusunan mengikuti versi terbaru; "Nilai memakai RPS versi n (Verified)" bila sumber nilai berbeda | `obe/views.py`, `templates/obe/class_detail.html` |

### 6.2 Tahap E: verifikasi

Tes otomatis `DosenEditorTests` ditambahkan di `obe/tests.py` (cadangan sebelum perubahan: `backups/tests-sebelum-dosen-editor-20261210.py`), satu tes per skenario bagian 5:

| ID | Tes | Hasil |
|---|---|---|
| T01 | `test_t01_editor_saves_new_draft_version_and_keeps_old` | Lolos: v2 Draft, CPMK-1 versi 2, CP6-1 dan target CPMK lama tetap, audit `EditRPS` |
| T02 | `test_t02_invalid_editor_input_is_atomic_and_kept` | Lolos: bobot 0,9, NaN, CPL-99, minggu ganda ditolak; isian tetap; jumlah RPS/CPMK/asesmen tidak berubah |
| T03 | `test_t03_reuse_is_scoped_and_get_does_not_write` | Lolos: reuse dari kelas kembar; sumber MK lain 404; GET tidak menulis; GPM 403 |
| T04 | `test_t04_return_then_revise_and_verify` | Lolos: Submitted → Draft dengan catatan, editor tertutup saat Submitted, revisi v3 diverifikasi, catatan tampil |
| T05 | `test_t05_invalid_returns_change_nothing` | Lolos: catatan kosong, bukan GPM, versi lama, self-review, bukan Submitted ditolak tanpa audit/Approval |
| T06 | `test_t06_score_editor_creates_corrects_and_rejects` | Lolos: baru → koreksi pada attempt 1, rubrik ikut; form kedaluwarsa, 150, NaN ditolak |
| T07 | `test_t07_released_scores_stay_locked` | Lolos: form lama ditolak setelah rilis; field terkunci; tanpa attempt baru; tanpa hitung otomatis |
| T08 | `test_t08_profile_survives_cpmk_revision_without_new_target` | Lolos: tanpa target baru; profil tetap memuat CPMK-1 = 93,00 dan CPMK-2 = 90,00 |
| T09 | `test_t09_profile_reads_frozen_snapshot_not_live_scores` | Lolos: profil tidak berubah setelah skor diubah; `cpl_snapshot` CPL-01 = 92,7 |
| T10 | `test_t10_steps_follow_latest_version_while_old_verified_feeds_scores` | Lolos: v3 Draft tidak menandai "diajukan"; sumber nilai v2 diberi keterangan |

Hasil perintah (10 Des):

| Pemeriksaan | Hasil |
|---|---|
| `manage.py test obe` | **67 tes lolos** (57 lama + 10 baru) |
| `manage.py check` | Tanpa masalah |
| `makemigrations --check --dry-run` | No changes detected |
| SHA-256 `db.sqlite3` sebelum/sesudah | `b5ae1208…` / `b5ae1208…` (sama) |

Catatan: helper tes harus mengirim `INITIAL_FORMS` sama dengan jumlah baris awal, seperti management form yang dirender browser. Dengan `INITIAL_FORMS=0`, baris yang tidak diubah dianggap baris tambahan kosong dan diabaikan.

**Belum dikerjakan:** uji browser manual (desktop dan mobile, console) pada data dummy. Jalankan `sh uat/jalankan_uat.sh --reset` lalu ikuti alur T01–T10 dengan akun `dosen` dan `gpm`.

## 7. Hal yang tetap memerlukan keputusan domain

- Penyamaan metode poin profil dan formula snapshot kelas: pilih sumber resmi bersama pemilik rumus, kemudian tentukan migrasi/versi formula dan dampak hasil historis.
- Koreksi Released: otoritas persetujuan, alasan, attempt, pembatalan/perhitungan snapshot berikutnya.
- RPS Draft parsial dan rubrik banyak kriteria: definisi kelengkapan draft vs pengajuan serta pengalaman inputnya.
- Siapa memicu perhitungan secara resmi: tombol manual tetap mengikuti aplikasi existing.

Butir tersebut bukan alasan menunda perbaikan yang telah jelas. Statusnya harus tetap disebut dalam handoff, tidak diklaim selesai dengan hanya menambah tombol.
