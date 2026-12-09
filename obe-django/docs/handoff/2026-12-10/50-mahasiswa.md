# 50 — Room MAHASISWA

Keadaan per 10 Desember 2026. **Baca dulu** `00-INDUK.md` §1 (pengguna), §2 (batasan), §15 (koordinasi). Rujukan "INDUK §n" menunjuk ke berkas itu.

Belum ada room khusus Mahasiswa sebelumnya.

**Keadaan singkat:**
- Mahasiswa hanya **membaca** capaian dirinya sendiri; halamannya sudah ada (ADA).
- Aksi lain (mengikuti perkuliahan, mengerjakan asesmen) terjadi di luar sistem.
- Analisis kebutuhan, use case, dan diagram ICONIX **belum ada**.
- Masalah terbesarnya: **H01**, mahasiswa bisa melihat data mahasiswa lain lewat matriks impor (INDUK §10.6).

---

## 1. Peran dan batas

- **Tanggung jawab** (SRS 3): mengikuti pembelajaran dan melihat hasil pribadi. Mahasiswa tidak membuat keputusan agregat.
- **Pemisahan peran** (SRS 3.1): **mahasiswa hanya melihat hasil dirinya sendiri.**
- **Cakupan data** (`obe/permissions.py`): `Student.user = identitas domain pengguna`. Akun uji `mahasiswa` = US001.
- **Dasar SRS:** 3, 3.1, 8.3, dan `00-penurunan-kebutuhan.md` kebutuhan 12.

## 2. Aksi di activity v2

| ID | Aksi | Realisasi |
|---|---|---|
| A34 | Mengikuti perkuliahan (paralel dengan dosen) | LUAR |
| A36 | Mengerjakan asesmen | LUAR. Skornya masuk lewat impor nilai dosen (`20-dosen-pengampu.md`). |
| A53 | Melihat capaian CPL pribadi | **ADA**: `/students/<nim>/cpl/` (radar, nilai, cakupan, mata kuliah pembentuk). Di activity diberi catatan "Hanya data diri sendiri"; cabangnya selesai sendiri (flow final). |

## 3. Kebutuhan

**Belum dianalisis.** Kebutuhan inti kemungkinan hanya satu: **melihat capaian CPL pribadi**, yaitu tujuan akhir sasaran skripsi (INDUK §3.1 dan §4.3: satu angka per mahasiswa per CPL). Nomor dilanjutkan sesuai INDUK §7.

Pertanyaan kunci untuk analisis:
- Angka mana yang dilihat mahasiswa: jalur resmi atau jalur impor, model poin atau snapshot (T-01, T-02)?
- Apakah mahasiswa perlu melihat rincian per asesmen?

## 4. Use case

**Belum ada.** `02-spesifikasi-use-case.md` menyebut mahasiswa sebagai "pembaca tambahan" (di luar lingkup inti).

Kandidat: **Lihat capaian CPL pribadi** (ADA).

## 5. Artefak ICONIX

| Artefak | Keadaan |
|---|---|
| Analisis kebutuhan, use case, robustness, sequence, class | Belum |
| Activity | Tercakup di activity v2 (INDUK §6) |

Robustness dan sequence mengikuti halaman yang ada:
- Boundary: Detail Capaian Mahasiswa.
- Entity: Student, Achievement (atau ImportedCplMeasurement), Cpl.

## 6. Implementasi

| Halaman | Keadaan untuk mahasiswa |
|---|---|
| `/students/` | Hanya dirinya (1 baris) |
| `/students/<nim>/cpl/` | Detail dirinya; **profil impor dulu**, baru profil resmi |
| `/classes/<id>/` | 404 bila bukan peserta kelas itu. Bila peserta, melihat RPS tanpa nilai teman dan tanpa tombol (tes `test_student_sees_class_but_cannot_act`). |
| `/cqi/` | Ditolak |
| Bukti InternalQA | Ditolak |
| `/`, `/matriks/` | Terbuka untuk semua pengguna yang login. **Sumber impor bocor (H01).** |

Temuan (INDUK §10.6):

| ID | Temuan | Dampak bagi mahasiswa |
|---|---|---|
| **H01** | Matriks sumber impor mengembalikan **185 baris untuk mahasiswa yang berhak 1 baris** (184 di luar haknya). Dicek ulang 10 Des: **masih terjadi**. | Melanggar SRS 3.1 secara langsung. Perbaikan harus di backend (batasi query sesuai `students_for()`), bukan sekadar menyembunyikan baris di browser. |
| T-01 | Detail memakai poin bulat (92,25 vs 92,70) | Angka pribadi berbeda dari hasil kelas |
| T-02 | Detail mendahulukan profil impor | Mahasiswa dari dataset impor melihat angka workbook, bukan jalur resmi |
| T-03 | Nilai CPL lintas mata kuliah tidak disimpan; dihitung ulang setiap kali halaman dibuka | Angka bisa berubah bila pemetaan berubah |

Skrip pemeriksa H01 (hanya baca, aman):

```sh
cd /Users/zoemohamed/project/research-system
obe-django/.venv/bin/python obeliks-v2/docs/handoff/2026-11-15/reproduce_import_scope.py   # exit 1 = bocor, exit 0 = aman
```

## 7. Pertanyaan terbuka

1. Apakah perbaikan H01 dikerjakan sekarang? Ini paling mendesak untuk aktor ini. Perbaikan yang sama berlaku untuk wali; koordinasikan dengan `40-dosen-wali.md` supaya tidak dikerjakan dua kali.
2. Angka resmi yang ditampilkan ke mahasiswa (T-01, T-02).
3. Apakah mahasiswa boleh melihat dashboard program studi (agregat)? Sekarang boleh.

## 8. Urutan kerja yang disarankan

1. Analisis kebutuhan singkat (satu kebutuhan) dan teks use case "Lihat capaian CPL pribadi".
2. Robustness dan sequence mengikuti halaman detail.
3. Bila pengguna setuju, perbaiki H01. Langkah dan koordinasinya ada di `40-dosen-wali.md` §8 butir 3. **Satu room saja yang mengerjakan.**

## 9. Jejak balik

| Butuh | Lihat |
|---|---|
| Sasaran skripsi dan rumus | INDUK §3.1, §4.3 |
| Empat jalur perhitungan | INDUK §10.4 |
| H01 asli | `obeliks-v2/docs/handoff/2026-11-15/HANDOFF.md` bagian 8 |
| Cakupan peran | INDUK §5 |

## 10. Log sesi

| Tanggal | Room | Perubahan | Berkas | Tes |
|---|---|---|---|---|
| | | *(isi baris baru setiap sesi)* | | |
