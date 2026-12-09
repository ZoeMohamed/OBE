# 30 — Room GPM (Gugus Penjaminan Mutu)

Keadaan per 10 Desember 2026. **Baca dulu** `00-INDUK.md` §1 (pengguna), §2 (batasan), §15 (koordinasi). Rujukan "INDUK §n" menunjuk ke berkas itu.

Belum ada room khusus GPM sebelumnya. Bahan GPM tersebar di room utama (`971e3083`, activity v2) dan room Dosen (`90c0c68d`, tombol Verifikasi).

**Keadaan singkat:**
- Analisis kebutuhan GPM **belum ada**.
- Use case dan diagram ICONIX GPM **belum ada**.
- Di kode baru ada satu tombol GPM: **Verifikasi RPS**.

---

## 1. Peran dan batas

- **Tanggung jawab** (SRS 3): memeriksa konsistensi OBE dan memantau mutu.
- **Keputusan:** RPS layak diverifikasi; hasil perlu CQI atau tidak; tindakan CQI efektif atau tidak.
- **Pemisahan peran** (SRS 3.1):
  - GPM tidak boleh memverifikasi RPS yang ia susun sendiri.
  - Penutup CQI harus berbeda dari pelaksana atau pemilik tindakan.
- **Cakupan data:** per program studi, sama dengan Kaprodi (`obe/permissions.py`).
- **Dasar SRS:** 3, 5.1 langkah 6 (kecukupan pemetaan), 5.2 langkah 8–9 (pemeriksaan dan verifikasi RPS), 5.6 (CQI), 9 (syarat RPS siap), 13 butir 2 (GPM menyetujui struktur MK → CPMK → asesmen), 14 butir 8–9.

## 2. Aksi di activity v2

| ID | Aksi | Tahap | Realisasi di kode |
|---|---|---|---|
| A08 | Memeriksa kecukupan mata kuliah pengukur tiap CPL | 1 | **Belum.** Rencana Kaprodi: peringatan di pratinjau UC-13 dan syarat di UC-14 (`10-kaprodi.md` §4) |
| A09 | Menyampaikan CPL yang belum cukup terukur | 1 | Belum; bisa LUAR (catatan rapat) |
| A27 | Memeriksa konsistensi OBE pada RPS | 3 | GPM membaca isi RPS di halaman kelas (CPMK, pemetaan, asesmen, pertemuan) |
| A31 (+ A32 Sistem) | Memverifikasi RPS | 3 | **TOMBOL** "Verifikasi RPS versi n" → `verify_rps` |
| A28 (+ A29 Sistem) | Mengembalikan RPS dengan catatan revisi | 3 | **Belum** (lihat §6) |
| A54 | Menilai capaian CPL terhadap target | 7 | Dashboard, matriks, halaman kelas (hasil perhitungan) |
| A58, A59, A60 (+ A61 Sistem) | Menelusuri penyebab, mencatat temuan dan akar masalah, menetapkan PIC dan tindakan | 7 | CQI **dibuat otomatis** oleh `calculate_class`; isinya hanya bisa diubah lewat Admin superuser |
| A55 | Menilai efektivitas tindakan | 7 | Data `CqiVerification` hanya lewat Admin |
| A56 (+ A57 Sistem) | Menutup CQI | 7 | Layanan `close_cqi` ada, **tanpa tombol**; hanya lewat Admin |

GPM juga melihat tombol **Hitung capaian** (bersama Dosen dan Kaprodi).

## 3. Kebutuhan

**Belum dianalisis.** Usulan: pakai metode yang sama dengan analisis Dosen (penelusuran kunci asing, `docs/iconix/analisis-kebutuhan-dosen-pengampu.md` §2) dan lanjutkan nomor dari **K-14** (INDUK §7).

Titik awal penelusuran yang masuk akal:

| Status atau tabel yang diubah GPM | Tabel | Ditulis oleh |
|---|---|---|
| `obe_rps.status` Submitted → Verified, `verified_by`, `verified_at` | `obe_rps`, `obe_approval`, `obe_audit_log` | `verify_rps` |
| `obe_cqi.finding`, `root_cause`, `owner`, `due_on` | `obe_cqi` | Admin, atau otomatis oleh `calculate_class` |
| `obe_cqi_action` (tindakan, PIC, bukti yang diharapkan, tenggat) | `obe_cqi_action` | Admin |
| `obe_cqi_verification` (Effective/…, ukur ulang, bukti) | `obe_cqi_verification` | Admin |
| `obe_cqi.status` → Closed | `obe_cqi`, `obe_approval` | `close_cqi` |

Perlu diputuskan apakah verifikasi RPS adalah prasyarat angka. Analisis Dosen §2.4 berkata **ya**, karena sistem hanya memakai RPS Verified. `00-penurunan-kebutuhan.md` menganggapnya lapisan kendali mutu.

## 4. Use case

**Belum ada.** `02-spesifikasi-use-case.md` mencatat GPM sebagai "di luar lingkup inti".

Kandidat use case, dengan nomor dimulai dari nomor bebas berikutnya setelah room Dosen mengambil nomornya (INDUK §8):

| Kandidat | Aksi | Strategi |
|---|---|---|
| Verifikasi RPS | A27, A31 | TOMBOL (sudah ada) |
| Kembalikan RPS | A28 | TOMBOL dengan isian catatan (belum) |
| Periksa kecukupan pemetaan | A08, A09 | Bagian dari UC-13/UC-14 Kaprodi, atau laporan baca |
| Kelola tindak lanjut CQI | A58–A60 | IMPOR rencana CQI atau form kecil, atau TUNDA |
| Tutup CQI | A55, A56 | TOMBOL memanggil `close_cqi` |
| Lihat capaian terhadap target | A54 | ADA (bersama UC-10 Kaprodi) |

## 5. Artefak ICONIX

| Artefak | Keadaan |
|---|---|
| Analisis kebutuhan | Belum |
| Teks use case | Belum |
| Robustness, sequence, class | Belum |
| Activity | Tercakup di activity v2 (INDUK §6), 11 aksi di lajur GPM |

## 6. Implementasi

### `verify_rps(user, pk)` (`obe/services.py`)

Syarat:
- Peran GPM pada program studi kelas itu.
- Bukan penyusun RPS.
- RPS berstatus Submitted.
- `check_rps_complete` lolos:
  - CPMK ada.
  - Total bobot asesmen Published = 1.
  - Rantai CPMK–CPL–asesmen lengkap dan pemetaannya milik kurikulum dan mata kuliah kelas.
  - Setiap asesmen terbagi ke CPMK dengan total 1.
  - Rubrik Published lengkap.
  - 16 pertemuan.

Efek: status Verified, `verified_by`/`verified_at`, `Approval`, dan `AuditLog`.

### `close_cqi(user, pk)`

Syarat:
- GPM bukan pemilik CQI.
- CQI belum Closed.
- Semua tindakan Completed dan masing-masing punya bukti.
- Ada verifikasi Effective oleh GPM yang menutup.
- Pengukuran ulang kelas Achieved pada periode yang lebih baru, untuk sasaran yang sama.

Efek: status Closed, `Approval`, dan `AuditLog`. **Tanpa tombol.**

### CQI otomatis (`calculate_class`, `obe/services.py:184`)

Setiap hasil kelas yang tidak mencapai target membuat CQI berstatus Open dengan isian:
- `finding`: "Capaian x% di bawah target y%"
- `root_cause`: "Menunggu analisis dosen/GPM"
- `owner`: **pengguna yang menekan Hitung capaian**
- `due_on`: +30 hari

**Akibatnya:** bila GPM yang menekan Hitung, GPM menjadi pemilik CQI dan **tidak bisa menutupnya sendiri** (`close_cqi` menolak pemilik). Ini temuan yang perlu diputuskan.

### Halaman baca

`/cqi/` menampilkan daftar CQI, tindakan, dan verifikasi. Halaman ini hanya untuk peran berwenang; wali dan mahasiswa tidak bisa membukanya.

### Data acuan

- RPS: 69 Verified, 5 Draft; 65 persetujuan Submitted → Verified.
- CQI: 237 Open, 2 Closed; 2 tindakan; 67 bukti; 2 verifikasi Effective.
- Semua pemilik CQI di data seed adalah Dosen Pengampu (asumsi A-09).

### Celah yang menahan aktor lain

- **Tidak ada "Kembalikan RPS".** Importer RPS menolak unggahan baru selama masih ada RPS Submitted, sehingga bila GPM tidak mau memverifikasi, dosen tertahan sampai Admin mengubah status.
- Kecukupan pemetaan (A08) belum diperiksa di mana pun.

## 7. Pertanyaan terbuka

1. Apakah GPM saja yang memverifikasi RPS, atau juga Kaprodi (SRS 5.2 "GPM/Kaprodi"; asumsi A-07)?
2. Status RPS yang dikembalikan: kembali Draft (A-05), atau status baru "Dikembalikan"? Di mana catatan revisi disimpan (`obe_approval.comment`?)?
3. Pemilik CQI otomatis: siapa yang seharusnya (dosen kelas, bukan penekan tombol)?
4. CQI dibuat per kelas per sasaran yang gagal. Apakah GPM perlu menggabungkannya per CPL dan angkatan?
5. Strategi CQI untuk skripsi: dibangun (form atau impor) atau TUNDA?
6. Apakah verifikasi RPS termasuk kebutuhan yang diturunkan (K-14 dst.)?

## 8. Urutan kerja yang disarankan

1. Analisis kebutuhan GPM dengan metode penelusuran (mulai K-14). Hasilnya `docs/iconix/analisis-kebutuhan-gpm.md`.
2. Putuskan bersama pengguna: Kembalikan RPS (dibangun sekarang atau tidak), dan strategi CQI.
3. Teks use case GPM, lalu robustness dan sequence. "Verifikasi RPS" paling mudah karena kodenya sudah ada.
4. Bila "Kembalikan RPS" dibangun, ini menyentuh berkas bersama `services.py`, `views.py`, dan `class_detail.html`. Ikuti INDUK §15 dan beri tahu room Dosen, karena alur revisinya berubah.

## 9. Jejak balik

| Butuh | Lihat |
|---|---|
| Aturan verifikasi dan CQI | INDUK §4.5, `obe/services.py` (`verify_rps`, `close_cqi`, `calculate_class`) |
| Alur RPS sisi dosen | `20-dosen-pengampu.md` §2, §6 |
| Kecukupan pemetaan di UC-13/14 | `10-kaprodi.md` §4 |
| SRS tahap 5.2 dan 5.6 | `obe-django/SRS_OBE_CPL.md` |
| Tombol per peran | INDUK §10.3 |

## 10. Log sesi

| Tanggal | Room | Perubahan | Berkas | Tes |
|---|---|---|---|---|
| | | *(isi baris baru setiap sesi)* | | |
