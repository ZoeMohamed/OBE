# Room 4 — RUANG RAKIT (integrasi semua artefak)

**Peran:** merakit hasil Pondasi, Ruang Dosen, dan Ruang Pantau menjadi satu paket yang konsisten untuk Critical Design Review dan untuk dibawa ke Pak Edy.
**Mulai setelah:** Laporan ketiga room lain berisi checklist yang selesai. Kalau ada yang belum, rakit yang sudah ada dan tandai sisanya "menunggu".
**Baca dulu:** [README.md](README.md), lalu bagian Laporan di ROOM-1, ROOM-2, dan ROOM-3.
**Boleh menulis di:** `../integrasi/` (buat folder ini), kontrak [../README.md](../README.md) §8 dan §10, dan `../domain-model/` (setelah Pondasi selesai).

## 0. Masukan

| Dari | Berkas |
|---|---|
| Pondasi | BPMN dengan ID B1.. (`../../bpmn-alur-end-to-end/`), `../fondasi/README.md` (K-01..K-20, matriks), `../fondasi/matriks-fr-uc.png`, `../fondasi/requirements-review.md`, paket UC1 lengkap (termasuk `domain-model-uc1`, `class-uc1`, `coba-di-aplikasi.md`) |
| Ruang Dosen | paket UC2 dan UC3 (storyboard, teks, robustness, sequence, jejak, coba-di-aplikasi) |
| Ruang Pantau | paket UC4, UC5, UC6 (sama) |

## 1. Tugas

### R1. Cek konsistensi otomatis (kerjakan pertama)

Tulis skrip `../integrasi/sumber/cek_konsistensi.py` yang membaca spesifikasi Python setiap diagram (`spec_robustness_*.py`, `spec_sequence_*.py`) serta teks dan jejak setiap UC. Skrip melaporkan:
1. nama boundary/control/entity di teks ≠ di robustness ≠ di sequence;
2. control di robustness yang tidak muncul di sequence;
3. entity yang tidak ada di `obe/models.py`, atau tidak ada di domain model;
4. kalimat UC yang tidak punya baris di `coba-di-aplikasi.md`;
5. K-xx yang tidak muncul di jejak mana pun;
6. pelanggaran KV-7 (garis boundary → entity).

Kalau menemukan kesalahan, **jangan memperbaikinya di folder room lain**. Tulis daftar perbaikan per room di Laporan, untuk dikerjakan room pemiliknya.

### R2. Domain model akhir (updated domain model)

Gabungkan perubahan dari `domain-model-uc1` dan entity yang dipakai UC2–UC6 ke `../domain-model/`. Untuk entity jalur historis [I] (`Imported*`), ikuti keputusan di `requirements-review.md` dari Pondasi. Tandai perubahan dari versi awal 33 kelas.

### R3. Class diagram gabungan

- `../integrasi/class-obeliks.png` + `.puml` + spesifikasi Python. Kalau terlalu besar, pecah per paket: **CD-1 Kurikulum**, **CD-2 RPS dan Nilai**, **CD-3 Capaian**.
- Atribut asli dari `models.py`. **Operasi hanya dari pesan sequence** yang masuk ke kelas itu, dan setiap operasi diberi rujukan nomor pesan (SD-n.m).
- Control bukan kelas. Letak logikanya di kode ditulis sebagai catatan.
- `class-uc1.png` dari Pondasi harus menjadi **bagian** dari CD-1 dan tidak boleh bertentangan.

### R4. Tabel milestone (kontrak §8)

Ganti tabel kontrak §8 dengan berkas yang **benar-benar ada**: UC → storyboard → R-n → SD-n → kelas (CD) → kode → tes, untuk keenam UC. Kelompokkan sesuai milestone Rosenberg:

| Milestone | Isi |
|---|---|
| Requirements Review | BPMN, FR, matriks, domain model awal, diagram UC, storyboard, teks |
| Preliminary Design Review | robustness, domain model diperbarui |
| Critical Design Review | sequence, class |
| Delivery | kode, tes, coba di aplikasi |

Perbarui juga status di kontrak §10.

### R5. Jejak end-to-end

`../integrasi/jejak-end-to-end.md`: satu baris per kebutuhan **K-01..K-20**, dengan kolom:

```
K-xx → tugas BPMN (B..) → UC langkah → layar storyboard → R-n elemen → SD-n pesan → kelas.operasi (CD) → kode file:fungsi → tes
```

Ambil isinya dari jejak masing-masing UC; jangan mengetik ulang dengan tangan.

### R6. Peta Artefak ↔ Aplikasi (dokumen untuk Pak Edy)

`../integrasi/PETA-ARTEFAK-APLIKASI.md`: gabungan semua `coba-di-aplikasi.md`, **diurutkan mengikuti BPMN**. Polanya sama dengan walkthrough di Pusat: bagian A Kurikulum (`kaprodi`) → B Data Akademik (asumsi) → C RPS (`dosen`) → D Nilai dan Hitung → E Melihat hasil per aktor.

Setiap baris berisi: tugas BPMN → kalimat UC → elemen diagram → login → menu/URL → tombol → berkas `uat/template-contoh/` → pesan yang muncul.

Tambahkan di awal:
- cara menjalankan server latihan (`sh uat/jalankan_uat.sh`, port 8001; ulang dari awal dengan `--reset`);
- satu halaman ringkas "6 UC cukup" (matriks G1 + uji kecukupan dari fondasi §4).

Di akhir, kumpulkan temuan T-1..T-n dari semua room dan pertanyaan untuk Pak Edy (Q1–Q6 kontrak §11).

## 2. Checklist

```
[ ] R1 cek_konsistensi.py dijalankan; daftar perbaikan per room ditulis
[ ] R2 domain model akhir (perubahan ditandai)
[ ] R3 class diagram gabungan (CD-1..3), operasi berujukan SD-n.m
[ ] R4 kontrak §8 dan §10 diperbarui
[ ] R5 integrasi/jejak-end-to-end.md (K-01..K-20)
[ ] R6 integrasi/PETA-ARTEFAK-APLIKASI.md (urut BPMN, siap dibawa ke Pak Edy)
```

## 3. Prompt pembuka (salin ke chat baru)

```
Kamu room RUANG RAKIT untuk skripsi OBELIKS (ICONIX). Baca dan kerjakan:
/Users/zoemohamed/project/research-system/obe-django/docs/iconix/kontrak-6-use-case/rooms/ROOM-4-RUANG-RAKIT.md
(baca juga README.md di folder yang sama dan Laporan di ROOM-1..3).
Mulai dari R1 (cek konsistensi). Jangan pakai subagent dan jangan ubah folder milik room lain.
Lapor di bagian Laporan berkas itu.
```

## 4. Laporan

*(diisi room Ruang Rakit)*
