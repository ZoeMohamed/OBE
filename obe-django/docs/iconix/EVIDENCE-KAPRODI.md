# Bukti alur Kaprodi K-01 sampai K-06: dari dokumen ke web

Dijalankan 10 Desember 2026 sebagai akun `kaprodi` (Kaprodi Demo, bukan superuser) pada **salinan** basis data. Basis data acuan `db.sqlite3` tidak berubah: md5 sebelum dan sesudah sama, `194af59863f796a59e8dd48958095a45`.

Berkas uji di `obe-django/uat/` berisi data dummy. Acuan kebutuhan: `analisis-kebutuhan-kaprodi.md`.

---

## 1. Peta jejak: kebutuhan → rute → tabel

| K | Kebutuhan (dokumen) | Aksi di web | Rute | Tabel (dokumen bagian 3.1) | Bukti tampil |
|---|---|---|---|---|---|
| K-01 | Mengelola kurikulum | Impor sheet **Kurikulum** | `POST /kurikulum/impor/` | `obe_curriculum` | Detail, bagian K-01 |
| K-02 | Mendaftarkan mata kuliah | Impor sheet **MataKuliah** (kode, nama, sks) | `POST /kurikulum/impor/` | `obe_course` | Detail, bagian K-02 dan K-03 |
| K-03 | Memetakan MK ke kurikulum | Impor sheet **MataKuliah** (kolom semester) | `POST /kurikulum/impor/` | `obe_curriculum_course` | Detail, bagian K-02 dan K-03 |
| K-04 | Membuat CPL | Impor sheet **CPL** | `POST /kurikulum/impor/` | `obe_cpl` | Detail, bagian K-04 |
| K-05 | Menetapkan bobot kontribusi | Impor sheet **Bobot** | `POST /kurikulum/impor/` | `obe_course_cpl_map` | Detail, bagian K-05 (matriks) |
| K-06 | Menetapkan ambang dan target | Impor sheet **Target** | `POST /kurikulum/<id>/impor-target/` | `obe_outcome_target` | Detail, bagian K-06 |

Urutan ketergantungan di dokumen (bagian 4) dipaksakan sistem:
- K-01 sampai K-05 masuk dalam **satu transaksi**. Kurikulum dibuat dulu, lalu MK, penempatan, CPL, dan bobot.
- K-06 hanya bisa dibuka dari halaman kurikulum yang sudah ada, karena butuh CPL (K-04) dan periode.

---

## 2. Semua rute Kaprodi

| No | Rute | Metode | Fungsi | Kode |
|---|---|---|---|---|
| R1 | `/kurikulum/` | GET | Daftar kurikulum + panel impor kerangka | `obe/kaprodi_views.py` `curriculum_list` |
| R2 | `/kurikulum/template/kerangka/` | GET | Unduh template K-01 sampai K-05 | `curriculum_template` |
| R3 | `/kurikulum/impor/` | POST | Periksa atau Impor kerangka | `curriculum_import` → `obe/kaprodi_import.py` `import_curriculum_workbook` |
| R4 | `/kurikulum/<id>/` | GET | Detail K-01 sampai K-06 + panel impor target | `curriculum_detail` |
| R5 | `/kurikulum/<id>/template/target/` | GET | Unduh template K-06 | `target_template` |
| R6 | `/kurikulum/<id>/impor-target/` | POST | Periksa atau Impor target | `target_import` → `import_target_workbook` |

Rute baca yang sudah ada sebelumnya: `/` (dashboard), `/matriks/`, `/students/`, `/classes/`, `/achievement/<id>/`, `/cqi/`.

---

## 3. Walkthrough langkah demi langkah

| No | Langkah | Rute → hasil | Yang tampil | Perubahan basis data |
|---|---|---|---|---|
| 1 | Klik menu **Kurikulum** | R1 → 200 | Judul "Kurikulum"; panel "Impor kerangka kurikulum (K-01 sampai K-05)"; daftar KUR-2020 (40 MK, 12 CPL, 30 bobot), KUR-2024, KUR-POIN | tidak ada |
| 2 | **Unduh template kerangka** | R2 → 200 (.xlsx) | Sheet Petunjuk, Kurikulum, MataKuliah, CPL, Bobot, dengan baris contoh | tidak ada |
| 3 | Pilih `kerangka-salah.xlsx`, tekan **Periksa** | R3 → 302 ke R1 | "Impor ditolak. Tidak ada data yang disimpan." disusul 6 galat bersumber sheet dan baris (lihat bagian 4) | tidak ada |
| 4 | Pilih `kerangka-uat.xlsx`, tekan **Periksa** | R3 → 302 ke R1 | "Periksa lolos. Belum ada yang disimpan. Berkas ini akan menyimpan kurikulum KUR-UAT versi 1: 3 mata kuliah (2 baru, 1 dipakai ulang), 2 CPL, 4 bobot." | tidak ada |
| 5 | Pilih berkas yang sama, tekan **Impor** | R3 → 302 ke R4 | "Impor berhasil. … Status: Approved." | `obe_curriculum` +1, `obe_course` +2, `obe_curriculum_course` +3, `obe_cpl` +2, `obe_course_cpl_map` +4, `obe_audit_log` +1 |
| 6 | Halaman detail KUR-UAT | R4 → 200 | Bagian K-01, K-02 dan K-03, K-04, K-05, Alasan bobot, K-06 ("Belum ada target."), panel Impor target | tidak ada |
| 7 | **Unduh template target** | R5 → 200 (.xlsx) | Sheet Target sudah terisi CPL-01 dan CPL-02, ambang 70, target 75, periode kosong | tidak ada |
| 8 | Pilih `target-uat.xlsx`, tekan **Impor** | R6 → 302 ke R4 | "Impor berhasil. Tersimpan 2 target CPL untuk periode 2026/2027 GANJIL." | `obe_outcome_target` +2, `obe_audit_log` +1 |
| 9 | Detail KUR-UAT lagi | R4 → 200 | Tabel K-06 terisi (lihat bagian 5) | tidak ada |
| 10 | Impor kerangka yang sama lagi | R3 → 302 | "Sheet Kurikulum baris 2: kode KUR-UAT versi 1 sudah dipakai. Perubahan dilakukan dengan versi baru." | tidak ada |
| 11 | Impor target yang sama lagi | R6 → 302 | "Sheet Target baris 2: CPL-01 pada 2026/2027 GANJIL sudah punya target. Target yang sudah ada tidak diubah." (juga baris 3 untuk CPL-02) | tidak ada |

---

## 4. Bukti aturan bisnis (galat langkah 3, 10, 11)

| Pesan sistem | Aturan di dokumen ICONIX |
|---|---|
| Sheet Kurikulum baris 2: versi harus bilangan bulat 1 atau lebih. | K-01, kurikulum berversi |
| Sheet MataKuliah baris 2: kode IF001 sudah terdaftar sebagai "Pemrograman", 3 SKS. Nama dan SKS harus sama dengan yang terdaftar. | R-06, D-03 (MK lama dipakai ulang) |
| Sheet MataKuliah baris 3: semester harus bilangan bulat 1 sampai 8. | R-08 |
| Sheet CPL baris 3: pernyataan wajib diisi. | R-10 |
| Sheet Bobot baris 2: bobot harus angka lebih dari 0. | R-12 |
| Sheet Bobot baris 3: kode_cpl "CPL-99" tidak ada di sheet CPL. | R-11 |
| Kode KUR-UAT versi 1 sudah dipakai. Perubahan dilakukan dengan versi baru. | R-02, R-03 |
| CPL-01 pada 2026/2027 GANJIL sudah punya target. | R-17, perbaikan S-03 |

Semua galat membuat basis data **tidak berubah**: impor bersifat semua atau tidak sama sekali.

---

## 5. Isi basis data setelah alur (cocokkan dengan dokumen bagian 6)

| K | Tabel | Baris yang tercipta |
|---|---|---|
| K-01 | `obe_curriculum` | KUR-UAT, versi 1, total_points 144, status **Approved**, owner U01 (Kaprodi Demo), approved_at terisi |
| K-02 | `obe_course` | UAT201 Uji Analisis Sistem, 3 SKS; UAT202 Uji Proyek Perangkat Lunak, 4 SKS (IF001 Pemrograman, 3 SKS dipakai ulang, tidak dibuat baru) |
| K-03 | `obe_curriculum_course` | IF001 semester 1; UAT201 semester 3; UAT202 semester 5 |
| K-04 | `obe_cpl` | CPL-01 "Menganalisis kebutuhan dan data", **Active**; CPL-02 "Merancang dan membangun solusi perangkat lunak", **Active** |
| K-05 | `obe_course_cpl_map` | UAT201→CPL-01 0,15; IF001→CPL-02 0,10; UAT201→CPL-02 0,05; UAT202→CPL-02 0,20; semuanya **Approved**, dengan alasan |
| K-06 | `obe_outcome_target` | CPL-01, 2026/2027 GANJIL, ambang 70, target 75; CPL-02, ambang 65, target 80; formula WEIGHTED-ATTAINMENT; set_by U01 |
| jejak | `obe_audit_log` | `ImportKerangkaKurikulum` dan `ImportTargetCpl` oleh U01, masing-masing dengan nama berkas, SHA-256 berkas, dan jumlah baris |

Status dan pola datanya sama dengan simulasi di `analisis-kebutuhan-kaprodi.md` bagian 6.2–6.7.

---

## 6. Bukti hak akses

| Akun | Buka detail kurikulum | Panel impor | POST impor |
|---|---|---|---|
| kaprodi | 200 | tampil | diizinkan |
| gpm | 200 | **tidak tampil** | 403 |
| dosen | 403 | — | 403 |
| mahasiswa | 403 | — | 403 |

Kebocoran H01 juga sudah ditutup: mahasiswa yang membuka `/matriks/` hanya melihat dirinya (executor, `reproduce_import_scope.py` exit 0).

---

## 7. Cara mengambil tangkapan layar untuk sidang

1. Jalankan:
   ```sh
   cd /Users/zoemohamed/project/research-system/obe-django
   sh uat/jalankan_uat.sh --reset
   ```
2. Buka http://127.0.0.1:8001/kurikulum/ dan masuk sebagai `kaprodi`.
3. Ikuti langkah 1–11 di bagian 3. Ambil tangkapan layar di:
   - langkah 3 (galat per baris),
   - langkah 4 (periksa lolos),
   - langkah 6 (keenam bagian K),
   - langkah 9 (tabel K-06),
   - langkah 10 (versi ditolak).
4. Untuk bukti hak akses, keluar lalu masuk sebagai `gpm` dan `dosen`, kemudian buka halaman yang sama.
