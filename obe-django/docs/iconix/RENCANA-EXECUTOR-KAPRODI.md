# RENCANA EXECUTOR — Halaman Kaprodi K-01 sampai K-06

Untuk: **Kaprodi executor room**. Ditulis oleh room brainstorm, 10 Desember 2026.
Acuan kebutuhan: `analisis-kebutuhan-kaprodi.md`. Keputusan yang mengikat: `KEPUTUSAN-MVP.md` (D-11 sampai D-16).
Semua path relatif terhadap `/Users/zoemohamed/project/research-system/obe-django/`.

---

## 0. Definisi selesai

Pekerjaan selesai bila semua butir ini benar:

1. Akun `kaprodi` (bukan superuser) bisa mengerjakan **K-01 sampai K-06 di aplikasi**, tanpa Django Admin dan tanpa terminal:
   - K-01 sampai K-05 lewat impor template "Kerangka kurikulum".
   - K-06 lewat impor template "Target CPL".
2. Kaprodi bisa **melihat** hasil K-01 sampai K-06 di satu halaman detail kurikulum.
3. Kebocoran H01 tertutup: `obeliks-v2/docs/handoff/2026-11-15/reproduce_import_scope.py` keluar dengan kode 0.
4. Seluruh tes lolos (alur Dosen ikut), ditambah tes baru di bagian 8.
5. Skrip UAT `uat/UAT-kaprodi.md` lolos di salinan basis data.
6. `db.sqlite3` acuan tidak berubah. Cek dengan `md5 -q db.sqlite3` sebelum dan sesudah.
7. Tidak ada migrasi basis data baru.

---

## 1. Keputusan desain (jangan diubah tanpa room brainstorm)

| Kode | Keputusan |
|---|---|
| D-11 | Kaprodi mengisi K-01 sampai K-06 lewat **impor Excel**, bukan form per entity. |
| D-12 | Status langsung sah saat impor, mengikuti simulasi acuan: kurikulum `Approved` (`approved_at` = waktu impor), CPL `Active`, bobot `Approved`. Tidak ada tombol Sahkan. |
| D-13 | Ada **dua template**: "Kerangka kurikulum" (K-01 sampai K-05, sekali per versi kurikulum) dan "Target CPL" (K-06, setiap periode). |
| D-14 | Data yang sudah diimpor **tidak diubah dan tidak dihapus**. Perubahan kerangka dilakukan dengan mengimpor **versi baru** (kode sama, versi naik). Target yang sudah ada untuk CPL+periode yang sama ditolak. |
| D-15 | Setiap impor punya tombol **Periksa** (validasi penuh, tidak menyimpan apa pun) dan **Impor** (validasi yang sama, lalu simpan). Keduanya memakai satu fungsi yang sama; Periksa membatalkan transaksinya di akhir. |
| D-03 | Mata kuliah yang kodenya sudah ada di program studi dipakai ulang bila nama dan SKS sama; bila berbeda, galat. |

---

## 2. Halaman dan URL

| URL | Nama | Isi | Siapa |
|---|---|---|---|
| `/kurikulum/` | `curriculum_list` | Daftar kurikulum program studi (kode, versi, anggaran poin, status, jumlah MK, CPL, bobot) + panel **Impor kerangka kurikulum** (unduh template, pilih berkas, tombol Periksa dan Impor) | baca: KAPRODI, GPM; impor: KAPRODI |
| `/kurikulum/<pk>/` | `curriculum_detail` | Rincian K-01 sampai K-06 (bagian 6) + panel **Impor target CPL** | baca: KAPRODI, GPM; impor: KAPRODI |
| `/kurikulum/template/kerangka/` | `curriculum_template` | Unduh template kerangka (kosong + 2 baris contoh dummy + sheet Petunjuk) | KAPRODI |
| `/kurikulum/<pk>/template/target/` | `target_template` | Unduh template target, terisi satu baris per CPL kurikulum itu | KAPRODI |
| `/kurikulum/impor/` (POST) | `curriculum_import` | `aksi` = `periksa` / `impor`; field `program`, `berkas` | KAPRODI |
| `/kurikulum/<pk>/impor-target/` (POST) | `target_import` | `aksi` = `periksa` / `impor`; field `berkas` | KAPRODI |

- Superuser boleh semuanya.
- Peran lain mendapat `PermissionDenied` (403).
- Cakupan dibatasi program studi: `role_programs(user, [...])` dari `obe/permissions.py`.
- **Menu:** tambahkan item "Kurikulum" di `templates/obe/base.html`. Tampilkan hanya bila pengguna superuser atau punya peran KAPRODI/GPM. Tambahkan flag `can_curriculum` di `obe/context_processors.py`, seperti `can_cqi`.
- **Pilihan program studi:** isi dropdown dengan `role_programs(user, ['KAPRODI'])`. Bila hanya satu program, tetap tampilkan dropdown satu pilihan; jangan dibuat tersembunyi.
- **Pola balasan:** setelah POST, redirect ke halaman asal dengan `messages`, sama seperti `class_action`.
  - Periksa yang lolos: pesan sukses berisi ringkasan jumlah, ditambah peringatan bila ada.
  - Galat: "Impor ditolak. Tidak ada data yang disimpan. Perbaiki hal berikut:", lalu maksimal 30 galat.

---

## 3. Template "Kerangka kurikulum" (K-01 sampai K-05)

Baris 1 setiap sheet adalah judul kolom persis seperti di bawah. Data mulai baris 2. Sheet "Petunjuk" diabaikan saat impor.

| Sheet | Kolom | Contoh dummy (bukan data nyata) | K |
|---|---|---|---|
| Kurikulum | `kode`, `versi`, `anggaran_poin` | `KUR-CONTOH`, `1`, `144` | K-01 |
| MataKuliah | `kode`, `nama`, `sks`, `semester` | `CTH101`, `Contoh Pemrograman`, `3`, `1` | K-02 + K-03 |
| CPL | `kode`, `pernyataan` | `CPL-01`, `Menganalisis kebutuhan dan data` | K-04 |
| Bobot | `kode_mk`, `kode_cpl`, `bobot`, `alasan` | `CTH101`, `CPL-01`, `0.10`, `Contoh alasan` | K-05 |

Sheet Petunjuk berisi arti tiap kolom, aturan di bagian 4, dan kalimat "Perubahan dilakukan dengan versi baru".

## 4. Aturan validasi kerangka

Format pesan galat: `Sheet <nama> baris <n>: <alasan>`. Semua galat dikumpulkan dulu, baru ditolak sekaligus.

| Sheet | Aturan | Ref |
|---|---|---|
| semua | Keempat sheet dan kolomnya ada. Berkas `.xlsx` maksimal 5 MB. | — |
| Kurikulum | Tepat satu baris data. `kode` wajib diisi. `versi` bilangan bulat ≥ 1. `anggaran_poin` > 0, bila kosong = 144. | R-04 |
| Kurikulum | (program, kode, versi) belum ada. Bila sudah ada: "Kode dan versi sudah dipakai. Perubahan dilakukan dengan versi baru." | R-02, R-03 |
| MataKuliah | Minimal satu baris. `kode` unik di berkas. `nama` wajib. `sks` bulat > 0. `semester` bulat 1–8. | R-06, R-07, R-08 |
| MataKuliah | Bila `Course(program, kode)` sudah ada: nama (abaikan besar-kecil dan spasi tepi) dan SKS harus sama, lalu dipakai ulang. Bila berbeda, galat dengan menyebut nama/SKS yang terdaftar. | D-03 |
| CPL | Minimal satu baris. `kode` unik di berkas. `pernyataan` wajib. | R-10 |
| Bobot | `kode_mk` ada di sheet MataKuliah. `kode_cpl` ada di sheet CPL. `bobot` angka > 0. `alasan` wajib. Pasangan (kode_mk, kode_cpl) unik. | R-11, R-12, R-13 |
| — | **Peringatan, bukan galat:** CPL yang tidak punya baris Bobot ("CPL-xx belum diukur mata kuliah mana pun"). | A-02 |

## 5. Yang disimpan saat impor kerangka (satu transaksi)

| K | Model | Isi |
|---|---|---|
| K-01 | `Curriculum` | program terpilih, kode, versi, `total_points`, `status='Approved'`, `owner` = AppUser Kaprodi (`domain_user`), `approved_at` = sekarang |
| K-02 | `Course` | dibuat bila belum ada: program, kode, nama, `credits` = sks. Bila sudah ada dan cocok: dipakai ulang. |
| K-03 | `CurriculumCourse` | kurikulum baru, course, semester |
| K-04 | `Cpl` | kurikulum baru, kode, `statement`, `version=1`, `status='Active'`, owner |
| K-05 | `CourseCplMap` | curriculum_course, cpl, `contribution` = bobot, `version=1`, `status='Approved'`, `rationale` = alasan |
| jejak | `AuditLog` lewat `services.audit()` | actor, `action='ImportKerangkaKurikulum'`, `curriculum=<baru>`; `after` berisi nama berkas, SHA-256 berkas, dan jumlah baris per sheet |

- Panggil `full_clean()` sebelum `save()` agar CheckConstraint (bobot > 0) ikut diperiksa.
- Bila Periksa: kerjakan semuanya, lalu `transaction.set_rollback(True)` dan kembalikan ringkasan. Hasil Periksa dan Impor harus identik.

## 6. Template dan impor "Target CPL" (K-06)

Template diunduh dari halaman detail kurikulum.

- Sheet **Target**, kolom `kode_cpl`, `periode`, `ambang`, `target`.
- Sudah terisi satu baris per CPL kurikulum itu. `ambang` dan `target` diisi awal dari `FormulaPolicy` program (sekarang 70 dan 75). Kolom `periode` dikosongkan.
- Sheet **Petunjuk** memuat daftar kode periode yang sah, diambil dari `Period.code`, misalnya `2022/2023 GANJIL`.

Aturan:

| Aturan | Ref |
|---|---|
| `kode_cpl` adalah CPL kurikulum ini | R-17 |
| `periode` sama dengan salah satu `Period.code` | data awal |
| `ambang` dan `target` angka 0–100 | — |
| (kode_cpl, periode) unik di berkas, dan belum ada `OutcomeTarget` untuk (cpl, period) | R-17, perbaikan S-03 |
| Kebijakan formula = `FormulaPolicy` program dengan `effective_from` ≤ `period.starts_on` yang paling baru; bila tidak ada, galat | R-18 |
| Baris dengan `periode` kosong dilewati. Bila semua kosong, galat "Tidak ada target yang diisi." | — |

Yang disimpan per baris adalah `OutcomeTarget`:
- `cpl`, `period`, `formula`, `threshold` = ambang, `target_percent` = target.
- `set_by` = AppUser Kaprodi, `set_at` = sekarang, `cpmk` = kosong.

Ditambah satu `AuditLog` dengan `action='ImportTargetCpl'`, `curriculum`, dan `formula`.

## 7. Halaman detail `/kurikulum/<pk>/`

Satu halaman, enam bagian berurutan. Judul setiap bagian diberi kode K-nya, supaya mudah ditunjukkan saat sidang.

1. **K-01 Kurikulum:** kode, versi, anggaran poin, status, pemilik, tanggal disetujui.
2. **K-02 dan K-03 Mata kuliah:** tabel kode, nama, SKS, semester, diurutkan semester lalu kode. Di bawahnya total SKS.
3. **K-04 CPL:** tabel kode, pernyataan, status.
4. **K-05 Bobot:**
   - Matriks dengan baris MK, kolom CPL, dan sel berisi bobot (tanda "–" bila kosong).
   - Baris bawah: jumlah bobot per CPL.
   - Peringatan untuk CPL tanpa MK.
   - Di bawah matriks: daftar alasan.
5. **K-06 Ambang dan target:** tabel CPL × periode berisi ambang dan target, dengan penetap dan waktu. Tampilkan "Belum ada target" bila kosong.
6. **Panel Impor target CPL**, hanya untuk KAPRODI.

Gaya tampilan mengikuti `templates/obe/class_detail.html`. Tidak perlu JavaScript.

## 8. Tes baru (`obe/tests.py`, kelas `KaprodiFlowTests`)

Tes memakai fixture di memori (openpyxl), bukan berkas nyata.

| No | Tes |
|---|---|
| 1 | Kaprodi membuka `/kurikulum/` dan `/kurikulum/<pk>/` → 200. Dosen dan mahasiswa → 403. GPM → 200 tanpa panel impor. |
| 2 | Unduh template kerangka dan template target → berkas `.xlsx` dengan sheet yang benar |
| 3 | **Periksa** berkas benar → jumlah baris di kelima tabel tidak berubah |
| 4 | **Impor** berkas benar → baris tercipta dengan status `Approved`/`Active`/`Approved`, owner, `approved_at`, dan satu AuditLog |
| 5 | Impor ulang dengan kode+versi sama → ditolak, tidak ada yang tersimpan |
| 6 | MK yang sudah ada dengan nama dan SKS sama → dipakai ulang; berbeda → ditolak |
| 7 | Bobot ≤ 0, kode MK/CPL tidak dikenal, pasangan ganda → ditolak dengan sheet dan nomor baris |
| 8 | CPL tanpa bobot → impor tetap jalan, ada peringatan |
| 9 | Impor target benar → OutcomeTarget dengan formula, `set_by`, `set_at` |
| 10 | Target ganda (di berkas atau sudah ada di DB), periode tidak dikenal, angka di luar 0–100 → ditolak |
| 11 | Dosen menekan POST impor → 403 |
| 12 | **H01:** mahasiswa yang membuka `/matriks/` dengan dataset impor hanya melihat dirinya |

Seluruh tes lama, termasuk `DosenFlowTests`, tetap lolos.

## 9. Perbaikan H01 (dikerjakan pertama)

- **Masalah:** `_imported_cpl_context` di `obe/views.py` (sekitar baris 123) membangun baris mahasiswa tanpa `students_for(request.user)`, sehingga mahasiswa melihat 185 baris.
- **Perbaikan:** saring baris mahasiswa (dan agregatnya) dengan `students_for(request.user)`. Kaprodi dan GPM tetap melihat seluruh program studinya.
- **Cek:**
  ```sh
  .venv/bin/python ../obeliks-v2/docs/handoff/2026-11-15/reproduce_import_scope.py --db <salinan>
  ```
  Hasilnya harus `exit 0`. Jalankan juga tes 12.

## 10. UAT

Mengikuti pola `uat/UAT-dosen-pengampu.md`.

- `uat/arsip-excel-lama/kerangka-uat.xlsx`: data dummy, kode kurikulum `KUR-UAT` versi 1, tiga MK, dua CPL, empat bobot.
- `uat/arsip-excel-lama/kerangka-salah.xlsx`: memuat minimal satu galat dari setiap sheet.
- `uat/arsip-excel-lama/target-uat.xlsx`: dua CPL × satu periode.
- `uat/UAT-kaprodi.md`: langkah login `kaprodi` lewat `sh uat/jalankan_uat.sh --reset` (port 8001, salinan DB):
  1. Buka Kurikulum, unduh template.
  2. Periksa berkas salah, lalu lihat galatnya.
  3. Periksa berkas benar, pastikan tidak ada yang tersimpan.
  4. Impor berkas benar, lalu buka detail.
  5. Impor target, lalu lihat bagian K-06.
  6. Ulangi impor kerangka, pastikan ditolak.

  Setiap langkah punya hasil yang diharapkan.

## 11. Urutan kerja

Setiap langkah: commit git dengan pesan jelas, lalu laporkan satu baris di `docs/iconix/LAPORAN-EXECUTOR.md`.

1. T-0 `git init` dan T-1 baseline (lihat `KEPUTUSAN-MVP.md`).
2. Perbaikan H01 ditambah tes 12.
3. Modul baru `obe/kaprodi_import.py`: pembuat template, parser, dan dua fungsi impor (`import_curriculum_workbook`, `import_target_workbook`, dengan parameter `terapkan`).
   - Helper Excel boleh diimpor dari `obe/dosen_import.py`.
   - **Jangan mengubah `dosen_import.py`.** Bila butuh helper yang berbeda, salin ke modul baru.
4. Views, URL, template halaman, dan menu.
5. Tes 1–11.
6. Berkas dan skrip UAT, lalu jalankan UAT sendiri di salinan DB.
7. Laporan akhir di `LAPORAN-EXECUTOR.md`: hasil tes, hasil UAT, md5 `db.sqlite3` sebelum dan sesudah, dan penyimpangan dari rencana ini.

## 12. Di luar lingkup

Jangan dibangun:
- Tombol Sahkan.
- Mengubah atau menghapus kurikulum, MK, CPL, bobot, atau target.
- Mengimpor ke kurikulum yang sudah ada.
- Profil lulusan.
- Penautan angkatan.
- Kelas dan peserta (tugas Admin Akademik).
- Daftar "CPL perlu perhatian" di dashboard.
- Ekspor CSV untuk Kaprodi.

## 13. Bila menemukan masalah

Berhenti, lalu tulis di `LAPORAN-EXECUTOR.md`: apa masalahnya, pilihan yang ada, dan rekomendasimu. Jangan memutuskan desain sendiri. Batasan keamanan ada di `KEPUTUSAN-MVP.md` bagian 4.
