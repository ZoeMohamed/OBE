# Paket handoff per aktor — OBELIKS (10 Desember 2026)

Paket ini dipakai untuk membuka **satu room per aktor**. Setiap room hanya membaca berkas aktornya, dan merujuk ke `00-INDUK.md` bila butuh konteks bersama. Hasil kerja tiap room dicatat di bagian "Log sesi" berkas aktornya, lalu dibawa kembali ke **room utama** (sesi `971e3083-…`) supaya induk diperbarui.

Folder: `/Users/zoemohamed/project/research-system/obe-django/docs/handoff/2026-12-10/`

| Berkas | Isi | Baris kunci |
|---|---|---|
| `00-INDUK.md` | Konteks bersama, register ID, implementasi, keputusan, aturan koordinasi | §0 cara pakai, §15 koordinasi |
| `10-kaprodi.md` | Kaprodi: UC-13, UC-14, UC-12, UC-10; brief form lama | Kode belum dibangun |
| `20-dosen-pengampu.md` | Dosen: K-07..K-13; alur Excel sudah jalan | ICONIX belum dibuat |
| `30-gpm.md` | GPM: verifikasi RPS, kembalikan RPS, CQI | Hanya tombol Verifikasi yang ada |
| `40-dosen-wali.md` | Dosen Wali: membaca mahasiswa bimbingan | H01 bocor |
| `50-mahasiswa.md` | Mahasiswa: membaca capaian pribadi | H01 bocor |

---

## Matriks jejak semua aktor

| Aktor | Aksi activity | Kebutuhan | Use case | Robustness / sequence | Class | Kode | UAT / tes |
|---|---|---|---|---|---|---|---|
| Kaprodi | 14 (A01…A50) | K-01..K-06 | UC-13, UC-14, UC-12 (draf); UC-10 (ADA) | Versi form ✔; UC-13, UC-14, UC-10 ✗ | Versi form ✔; perlu pembaruan | ✗ (hanya Admin) | ✗ |
| Dosen Pengampu | 15 (A18…A63) | K-07..K-13 ✔ | Usulan 4 UC (belum ditulis) | ✗ | ✗ | ✔ Excel + tombol | ✔ UAT K66; 6 tes |
| GPM | 11 (A08…A60) | ✗ (usulan mulai K-14) | ✗ | ✗ | ✗ | Verifikasi ✔; kembalikan dan CQI ✗ | lewat UAT Dosen |
| Dosen Wali | 2 (A51, A52) | ✗ | ✗ | ✗ | ✗ | ADA (baca); H01 | P4, P5 di UAT Dosen |
| Mahasiswa | 3 (A34, A36, A53) | ✗ | ✗ | ✗ | ✗ | ADA (baca); H01 | 1 tes peran |
| Sistem | 19 | (UC-09) | UC-09 | ✗ | — | ✔ `calculate_class` | lewat tes Dosen |
| Semua | 64 | — | — | Activity v2 ✔ (A1) | — | — | 39 tes OK |

Bergantung pada:
- Dosen membutuhkan bobot Approved dari Kaprodi dan verifikasi dari GPM.
- GPM membutuhkan RPS Submitted dari Dosen.
- Wali dan Mahasiswa membaca hasil perhitungan.
- Perbaikan H01 menyentuh Wali dan Mahasiswa sekaligus; kerjakan di **satu** room saja.

---

## Prompt pembuka (tempel di room baru)

Ganti hanya bagian dalam tanda kurung siku bila perlu.

**Room Kaprodi**

```text
Kamu melanjutkan dokumentasi ICONIX skripsi OBELIKS khusus aktor KAPRODI.
Baca, berurutan:
1. /Users/zoemohamed/project/research-system/obe-django/docs/handoff/2026-12-10/00-INDUK.md bagian §0, §1, §2, §15
2. /Users/zoemohamed/project/research-system/obe-django/docs/handoff/2026-12-10/10-kaprodi.md seluruhnya
Ikuti batasan di §2 (basis data hanya dibaca; bukan repo git; cadangkan sebelum mengubah kode).
Jawab singkat dalam bahasa Indonesia, satu hal dalam satu waktu, dan beri path lengkap.
Mulai dengan menanyakan apakah teks UC-13 dan UC-14 sudah disetujui.
```

**Room Dosen Pengampu**

```text
Kamu melanjutkan dokumentasi ICONIX skripsi OBELIKS khusus aktor DOSEN PENGAMPU.
Baca, berurutan:
1. /Users/zoemohamed/project/research-system/obe-django/docs/handoff/2026-12-10/00-INDUK.md bagian §0, §1, §2, §15
2. /Users/zoemohamed/project/research-system/obe-django/docs/handoff/2026-12-10/20-dosen-pengampu.md seluruhnya
Kode alur Dosen sudah jalan; yang belum ada adalah teks use case baru, robustness, sequence, dan class diagram.
Ikuti batasan di §2. Jawab singkat dalam bahasa Indonesia, satu hal dalam satu waktu, dan beri path lengkap.
Mulai dengan mengusulkan teks use case "Impor RPS kelas".
```

**Room GPM**

```text
Kamu memulai analisis dan dokumentasi ICONIX skripsi OBELIKS khusus aktor GPM.
Baca, berurutan:
1. /Users/zoemohamed/project/research-system/obe-django/docs/handoff/2026-12-10/00-INDUK.md bagian §0, §1, §2, §15
2. /Users/zoemohamed/project/research-system/obe-django/docs/handoff/2026-12-10/30-gpm.md seluruhnya
Analisis kebutuhan GPM belum ada; pakai metode penelusuran seperti docs/iconix/analisis-kebutuhan-dosen-pengampu.md, mulai nomor K-14.
Ikuti batasan di §2. Jawab singkat dalam bahasa Indonesia, satu hal dalam satu waktu, dan beri path lengkap.
Mulai dengan menanyakan dua keputusan: apakah "Kembalikan RPS" dibangun sekarang, dan strategi CQI.
```

**Room Dosen Wali**

```text
Kamu memulai analisis dan dokumentasi ICONIX skripsi OBELIKS khusus aktor DOSEN WALI.
Baca, berurutan:
1. /Users/zoemohamed/project/research-system/obe-django/docs/handoff/2026-12-10/00-INDUK.md bagian §0, §1, §2, §10.6, §15
2. /Users/zoemohamed/project/research-system/obe-django/docs/handoff/2026-12-10/40-dosen-wali.md seluruhnya
Ikuti batasan di §2. Jawab singkat dalam bahasa Indonesia, satu hal dalam satu waktu, dan beri path lengkap.
Mulai dengan menanyakan apakah perbaikan H01 dikerjakan di room ini (bukan di room Mahasiswa).
```

**Room Mahasiswa**

```text
Kamu memulai analisis dan dokumentasi ICONIX skripsi OBELIKS khusus aktor MAHASISWA.
Baca, berurutan:
1. /Users/zoemohamed/project/research-system/obe-django/docs/handoff/2026-12-10/00-INDUK.md bagian §0, §1, §2, §10.6, §15
2. /Users/zoemohamed/project/research-system/obe-django/docs/handoff/2026-12-10/50-mahasiswa.md seluruhnya
Ikuti batasan di §2. Jawab singkat dalam bahasa Indonesia, satu hal dalam satu waktu, dan beri path lengkap.
Mulai dengan analisis kebutuhan singkat "Melihat capaian CPL pribadi". Jangan memperbaiki H01 bila room Dosen Wali sudah mengambilnya.
```

**Kembali ke room utama** (setelah sesi aktor selesai)

```text
Perbarui paket handoff /Users/zoemohamed/project/research-system/obe-django/docs/handoff/2026-12-10/
dari Log sesi berkas [nama berkas aktor]. Perbarui 00-INDUK.md bagian yang terdampak (§7 K, §8 UC, §9 artefak, §10 kode, §12 log keputusan).
```

---

## Yang digantikan paket ini

- `obe-django/docs/iconix/HANDOFF-2026-11-26.md`
- `obe-django/docs/iconix/HANDOFF-KAPRODI-2026-11-26.md`

Keduanya tetap disimpan sebagai riwayat. Koreksi atas isinya ada di INDUK §14.
