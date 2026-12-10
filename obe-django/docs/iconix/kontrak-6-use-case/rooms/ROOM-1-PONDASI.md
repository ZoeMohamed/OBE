# Room 1 — PONDASI (Fondasi + paket UC1)

**Peran:** meletakkan pondasi analisis (Requirements Review) dan menyelesaikan UC1 sebagai **pola baku** untuk Ruang Dosen dan Ruang Pantau.
**Baca dulu:** [README.md](README.md) di folder ini (aturan, konvensi, cerita data, format "coba di aplikasi").

## 0. Posisi sekarang (11 Des 2026)

| Artefak | Status | Berkas |
|---|---|---|
| BPMN keseluruhan | **Sudah digambar pemilik** (draf, revisi kecil). Berkas sumbernya **belum ada di repo** | minta pemilik menaruhnya di `docs/iconix/bpmn-alur-end-to-end/` |
| Functional requirements (F2) | Selesai, menunggu ACC | [../fondasi/README.md](../fondasi/README.md) §2–§3 |
| Allocation Matrix (F5) | Tabelnya selesai; **gambar G1 belum ada** | [../fondasi/README.md](../fondasi/README.md) §4, §9 |
| Initial domain model | Ada, 33 kelas | [../domain-model/](../domain-model/README.md) |
| Diagram use case | Ada | [../use-case-6.png](../use-case-6.png) |
| Paket UC1 | Storyboard, teks, robustness (2 berkas), sequence (2 halaman), dan jejak sudah ada. Belum ada: domain model UC1, class UC1, coba di aplikasi | [../uc1-mengelola-kurikulum/](../uc1-mengelola-kurikulum/README.md) |

Rincian teknis setiap butir ada di [../HANDOFF-GAMBAR-FONDASI-UC1.md](../HANDOFF-GAMBAR-FONDASI-UC1.md) (F1–F5, U0–U7). Berkas ini hanya menambahkan yang **baru** dan menetapkan urutan kerja.

## 1. Tugas, berurutan

### P1. BPMN: revisi kecil dan sinkronisasi ID

Kalau berkas BPMN belum ada di repo, **tanya pemilik** dulu dan kerjakan P2–P4 sambil menunggu.

1. Tambahkan gateway yang hilang. Di aplikasi, berkas RPS diperiksa **saat diunggah**: `D-SALAH-rps-kelas.xlsx` ditolak waktu tombol **Unggah RPS**, sedangkan "RPS lengkap?" baru dicek saat **Ajukan**. Tambahkan *Memeriksa berkas RPS [UC2]* → **Berkas valid?** (Tidak → kembali ke *Mengunggah Excel RPS*), di antara *Mengunggah Excel RPS* dan *Mengajukan RPS*. Polanya sama dengan kurikulum dan nilai.
2. Beri anotasi pada *Mengimpor berkas Data Akademik*: "Asumsi A-4: data dari SIAP, bukan use case (K-16 ditunda)".
3. Pastikan judul diagram tidak terpotong.
4. Beri nomor setiap tugas, **B1, B2, …**, dari kiri ke kanan sesuai gambar final. Lalu perbarui [../fondasi/README.md](../fondasi/README.md) §7 (daftar tugas) dan kolom BPMN di §5. Daftar tugas di gambar pemilik saat ini (urutan alur):
   - Kaprodi: Mengunggah Excel kurikulum → Sistem: Memeriksa berkas kurikulum (Berkas valid?) → (Semua CPL terpetakan? Tidak: Menampilkan peringatan) → Kaprodi: Mengonfirmasi impor → Sistem: Menyimpan kurikulum, MK, CPL, bobot, target, dan angkatan → Kaprodi: Mengimpor berkas Data Akademik (dari SIAP)
   - Dosen: Mengunggah Excel RPS → (baru: Memeriksa berkas RPS) → Mengajukan RPS → Sistem: Memeriksa kelengkapan RPS (RPS lengkap?) → Menandai RPS terverifikasi
   - Dosen: Mengunggah Excel nilai → Sistem: Memeriksa berkas nilai (Nilai valid?) → Menyimpan nilai Draft → Dosen: Merilis nilai → Sistem: Menetapkan nilai Released → Dosen: Memicu perhitungan capaian → Sistem: Menghitung capaian CPL dan menyimpan jejak (→ Data capaian)
   - Gateway inklusif "Permintaan hasil?" → setiap lane aktor: Melihat Radar Mahasiswa [UC4] → Telusuri capaian? → Melihat Jejak Capaian [UC6]; Melihat Matriks CPL [UC5] (tidak ada untuk Mahasiswa)

   Catatan: fondasi §7 sekarang menaruh Data Akademik di pool SIAP. Di gambar pemilik, tugas itu ada di **lane Kaprodi**, dengan message flow dari SIAP. **Gambar pemilik yang benar**; perbaiki §7.

### P2. Gambar G1: Requirements Allocation Matrix

Ikuti brief di [../fondasi/README.md](../fondasi/README.md) §9. Hasilnya: `../fondasi/matriks-fr-uc.png` dan `../fondasi/sumber/spec_matriks_fr_uc.py`. Cek jumlah ● per kolom: 6, 5, 3, 3, 1, 1.

### P3. Validasi domain model dan diagram use case (Requirements Review)

1. Jalankan ulang `../domain-model/sumber/spec_domain.py`. Pastikan 33 kelas masih cocok dengan `obe/models.py`.
2. Buat daftar **semua entity** yang disebut di baris "Entity" kontrak §6 (UC1–UC6). Setiap entity harus ada di domain model. Yang belum ada (misalnya `ImportedCourseResult`, `ImportedCourseCplMap`, `ImportedCplMeasurement`, `Approval`) **dicatat**, jangan langsung ditambahkan. Tulis usulannya: masuk domain model, atau cukup catatan "[I] jalur data historis".
3. Diagram use case: 4 aktor, 6 UC, UC6 «include» dari UC4, UC5 tanpa Mahasiswa. Catat juga temuan T-1 (Mahasiswa masih bisa membuka `/matriks/` lewat URL); jangan diputuskan.
4. Tulis hasilnya sebagai **checklist Requirements Review** di `../fondasi/requirements-review.md`. Untuk setiap butir: BPMN, FR, matriks, domain model, diagram UC, storyboard UC1, teks UC1. Kolomnya: status, bukti (path), dan catatan.

### P4. Selesaikan paket UC1 (pola baku)

Ikuti U0–U7 di HANDOFF. Ringkasnya:

| Butir | Hasil |
|---|---|
| U3 robustness | **Keputusan jumlah gambar ada di prompt pembuka** (gabung jadi `robustness-uc1.png` = R-1, atau tetap 2 berkas). Kalau kosong, tanya pemilik |
| U4 domain model UC1 | `domain-model-uc1.png` (10 kelas UC1, dengan atribut asli) |
| U5 sequence | Beri judul SD-1 (1/2) dan (2/2). Setiap control muncul di sequence |
| U6 class UC1 | `class-uc1.png`: atribut asli + operasi dari pesan sequence; **control bukan kelas** |
| U7 jejak | Bangkitkan ulang `jejak-uc1.md` dengan `sumber/gen_docs.py`: kode R-1, kolom CD-1, baris milestone |
| U0 README | Hapus rujukan ke `robustness-uc1` versi lama |
| **Baru: coba di aplikasi** | `uc1-mengelola-kurikulum/coba-di-aplikasi.md`, format [README §5](README.md). Semua kalimat UC1, termasuk alternatif 4a (`A-SALAH-…`), 4b (impor A dua kali), 4c, 6a, dan 6b. Pesan diambil persis dari test client di basis data cerita |

Storyboard UC1 layar 3 dan 3b **sudah dirender ulang 11 Des** setelah petunjuk Excel dirapikan, jadi tidak perlu diulang.

### P5. Umumkan "pola siap"

Setelah U3 dan coba-di-aplikasi UC1 selesai, tulis di Laporan: **"POLA UC1 SIAP"**, beserta daftar berkas pola yang harus ditiru. Ruang Dosen dan Ruang Pantau menunggu tanda ini.

## 2. Checklist

```
[ ] P1 BPMN: gateway berkas RPS, anotasi A-4, judul, ID B1.., fondasi §5/§7 disinkronkan
[ ] P2 fondasi/matriks-fr-uc.png (cek ● 6,5,3,3,1,1)
[ ] P3 fondasi/requirements-review.md (domain model 33 kelas dicek, entity dari kontrak §6, diagram UC)
[ ] P4 UC1: R-1, domain-model-uc1, SD-1 judul, class-uc1, jejak, README, coba-di-aplikasi
[ ] P5 "POLA UC1 SIAP" ditulis di Laporan
```

## 3. Prompt pembuka (salin ke chat baru)

```
Kamu room PONDASI untuk skripsi OBELIKS (ICONIX). Baca dan kerjakan:
/Users/zoemohamed/project/research-system/obe-django/docs/iconix/kontrak-6-use-case/rooms/ROOM-1-PONDASI.md
(baca juga README.md di folder yang sama). Kerjakan berurutan P1–P5. Jangan pakai subagent.
Keputusan robustness UC1: [gabung / pisah].
Berkas BPMN saya ada di: [path, atau "belum ada"].
Lapor di bagian Laporan berkas itu.
```

## 4. Laporan

*(diisi room Pondasi)*
