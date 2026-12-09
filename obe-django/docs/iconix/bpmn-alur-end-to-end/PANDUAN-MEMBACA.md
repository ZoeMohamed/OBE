# Panduan Membaca Diagram "Sistem Pengukuran CPL"

Pendamping untuk diagram BPMN alur end-to-end pengukuran CPL (K-01 sampai K-15). Baca dokumen ini sambil melihat diagramnya. Brief penggambaran yang lengkap ada di [README.md](README.md).

---

## 1. Diagram ini menjawab apa?

**Bagaimana satu angka CPL mahasiswa terbentuk, dari kurikulum sampai dibaca Dosen Wali?**

Diagram menunjukkan siapa melakukan apa, berkas apa yang diunggah, keputusan apa yang diambil sistem atau orang, dan ke mana alurnya kembali bila ada yang salah.

## 2. Cara membaca dalam 30 detik

- **Baris (lane) = siapa.** Dari atas: Kaprodi, Bagian Akademik / Data Dasar, Dosen Pengampu, GPM, Sistem, Dosen Wali.
- **Kolom = tahap.** Dari kiri: A Kerangka → B Data Dasar → C RPS → D Nilai → E Hitung → F Baca.
- **Mulai di lingkaran tipis kiri atas (SE1)**, ikuti panah, dan selesai di lingkaran tebal kanan bawah (EE1).
- Panah yang **berbalik ke kiri** artinya ada yang ditolak, sehingga aktor memperbaiki lalu mengulang.
- Garis **putus-putus** ke silinder (DS1) artinya data disimpan ke basis data.

## 3. Arti simbol dan kode

| Simbol di diagram | Kode | Arti |
|---|---|---|
| Lingkaran tipis | **SE** (start event) | Awal proses |
| Lingkaran tebal | **EE** (end event) | Akhir proses |
| Kotak sudut bulat | **T** (task) | Satu aksi. Di lane manusia berarti tombol atau unggah di aplikasi; di lane Sistem berarti pemeriksaan atau perhitungan otomatis |
| Belah ketupat | **G** (gateway) | Pertanyaan ya/tidak; panah keluarnya diberi label jawaban |
| Belah ketupat bertanda × | **PG** | Titik bertemunya dua cabang |
| Kertas dengan sudut terlipat | **D** (data object) | Berkas Excel yang diunggah |
| Silinder | **DS** (data store) | Basis data OBELIKS |
| Teks kecil abu-abu di bawah label | — | Jejak ke kebutuhan (K-xx) atau aturan |

## 4. Ceritanya, tahap demi tahap

### A. Kerangka — Kaprodi menyiapkan "penyebut" rumus

1. **SE1 → T01.** Kaprodi mengunggah **Excel kerangka kurikulum (D01)**: kurikulum, mata kuliah, CPL, dan bobot mata kuliah → CPL.
2. **T02 → G01.** Sistem memeriksa isinya. Kalau salah, alur kembali ke T01 dan tidak ada yang tersimpan.
3. **T03 → G02.** Sistem menyimpan semuanya sebagai sah (Approved), lalu mengecek apakah setiap CPL sudah diukur mata kuliah. Kalau belum, sistem **hanya memberi peringatan**; alur tetap jalan.
4. **T04 → T05.** Kaprodi mengunggah **Excel target CPL (D02)**, dan sistem menyimpan **ambang** (nilai minimal per mahasiswa, misalnya 70) serta **target** (persen mahasiswa yang harus lulus ambang, misalnya 75%).

### B. Data Dasar — kelas dan orang-orangnya

5. **T06.** Kelas dibuka, dosen pengampu ditugaskan, mahasiswa didaftarkan, dan wali dipasangkan. Di aplikasi, ini dikerjakan Kaprodi dengan **Excel data dasar kelas** (lihat bagian 6).

### C. RPS — Dosen Pengampu menyiapkan alat ukur

6. **T07.** Dosen mengunggah **Excel RPS kelas (D03)**: 16 pertemuan, CPMK, pemetaan CPMK → CPL, dan asesmen.
7. **T08 → T09 → G03.** Dosen mengajukan RPS, dan sistem memeriksa kelengkapannya. Kalau tidak lengkap, alur kembali ke T07.
8. **T10 → G04.** GPM memeriksa RPS. **Layak:** RPS diverifikasi dan lanjut ke tahap Nilai. **Tidak layak:** RPS dikembalikan dengan catatan, dan alur kembali ke T07.

### D. Nilai — Dosen Pengampu mengisi "pembilang" rumus

9. **T11 → G05.** Dosen mengunggah **Excel nilai kelas (D04)**. Kalau ada skor di luar rentang atau NIM asing, alur kembali ke T11.
10. **T12.** Dosen merilis semua nilai. Setelah dirilis, nilai terkunci dan baru sah dihitung.

### E. Hitung — sistem membentuk angka CPL

11. **T13.** Sistem menghitung capaian CPL setiap mahasiswa dan capaian kelas, lalu menyimpan jejak asal setiap angka.
12. **G06.** Apakah persen mahasiswa yang lulus ambang sudah mencapai target? **Tidak:** sistem otomatis membuka **CQI (T14)** untuk ditindaklanjuti. Kedua cabang bertemu di **PG1**.

### F. Baca — Dosen Wali memakai hasilnya

13. **T15 → T16.** Wali membuka daftar mahasiswa bimbingan, lalu capaian CPL setiap mahasiswa.
14. **G07.** Ada CPL di bawah ambang? **Ya:** wali memberi saran akademik (**T17**), di luar sistem. **Tidak:** alur langsung selesai.
15. **EE1.** Capaian terbaca.

## 5. Semua keputusan dalam satu tabel

| Kode | Pertanyaan | Siapa memutuskan | Bila "ya" | Bila "tidak" |
|---|---|---|---|---|
| G01 | Kerangka valid? | Sistem | Simpan (T03) | Kembali ke T01; tidak ada yang tersimpan |
| G02 | Setiap CPL punya mata kuliah pengukur? | Sistem | Lanjut T04 | Tetap lanjut T04, dengan peringatan |
| G03 | RPS lengkap? | Sistem | Ke GPM (T10) | Kembali ke T07 |
| G04 | RPS layak? | GPM | Verified, ke T11 | Dikembalikan dengan catatan, ke T07 |
| G05 | Nilai valid? | Sistem | Rilis (T12) | Kembali ke T11; tidak ada yang tersimpan |
| G06 | Capaian kelas mencapai target? | Sistem | Ke PG1 | Buka CQI (T14), lalu ke PG1 |
| G07 | Ada CPL di bawah ambang? | Dosen Wali (dibantu tanda dari sistem) | Beri saran (T17) | Selesai (EE1) |

## 6. Berkas Excel di diagram

| Kode | Berkas | Diunggah oleh | Sheet |
|---|---|---|---|
| D01 | Kerangka kurikulum | Kaprodi | Kurikulum, MataKuliah, CPL, Bobot |
| D02 | Target CPL | Kaprodi | Target |
| — (T06) | Data dasar kelas | Kaprodi (menggantikan Bagian Akademik) | Mahasiswa, Kelas, Pengampu, Peserta, Perwalian |
| D03 | RPS kelas | Dosen Pengampu | RPS, Pertemuan, CPMK, CPMK_CPL, Asesmen, Asesmen_CPMK |
| D04 | Nilai kelas | Dosen Pengampu | Nilai |

Semua template diunduh dari aplikasi, diisi, lalu diunggah. Format setiap kolom ada di [WALKTHROUGH-PER-AKTOR.md](../../walkthrough/WALKTHROUGH-PER-AKTOR.md), dan contoh berkas ada di folder `obe-django/uat/`.

## 7. Dari diagram ke aplikasi

| Elemen | Login | Halaman | Tombol |
|---|---|---|---|
| T01 | kaprodi | Kurikulum `/kurikulum/` | Unduh template kerangka → Periksa → Impor |
| T04 | kaprodi | Detail kurikulum `/kurikulum/<id>/` | Unduh template target → Periksa → Impor |
| T06 | kaprodi | Detail kurikulum `/kurikulum/<id>/` | Tautkan angkatan; Unduh template data dasar → Periksa → Impor |
| T07 | dosen | Kelas `/classes/<id>/` | Unduh template RPS → Unggah RPS, atau Susun / revisi RPS di browser |
| T08 | dosen | Kelas | Ajukan RPS |
| T10, G04 | gpm | Kelas | Verifikasi RPS, atau Kembalikan untuk diperbaiki (dengan catatan) |
| T11 | dosen | Kelas | Unduh template nilai → Unggah nilai, atau Isi / koreksi nilai Draft |
| T12 | dosen | Kelas | Rilis semua nilai |
| T13 | dosen / gpm / kaprodi | Kelas | Hitung capaian |
| T14 | — | Tindak Lanjut CQI `/cqi/` | (dibuat otomatis, dibaca GPM dan dosen) |
| T15 | wali | Mahasiswa & CPL `/students/` | Filter "Hanya mahasiswa dengan CPL di bawah ambang" |
| T16, G07 | wali | Detail mahasiswa `/students/<nim>/cpl/` | — (ringkasan "Perlu perhatian" dan lencana ambang) |
| T02, T03, T05, T09, G01–G03, G05, G06 | — | (otomatis saat Periksa, Impor, Ajukan, Unggah, Hitung) | — |
| T17 | — | Di luar sistem | — |

## 8. Benang merah: data yang mengalir antar lane

```text
Kaprodi  ── bobot MK→CPL ───────────►  Dosen (T07): hanya boleh memetakan CPMK ke CPL ini
Kaprodi  ── ambang & target ────────►  Sistem (T13, G06) ──► Dosen Wali (G07: "di bawah ambang 70")
Data dasar ── dosen ditugaskan ─────►  kelas muncul di akun dosen
Data dasar ── peserta ──────────────►  daftar NIM di Excel nilai (D04)
Data dasar ── perwalian ────────────►  daftar mahasiswa di akun wali (T15)
Dosen    ── RPS Submitted ─────────►  GPM (T10) ── Verified ──► Dosen boleh mengisi nilai (T11)
Dosen    ── nilai Released ────────►  Sistem (T13) ──► Dosen Wali (T16) dan Mahasiswa
```

## 9. Contoh satu putaran dengan angka

Kelas 2026-IF006-A, mahasiswa 2026IF001 (data uji di `obe-django/uat/`):

| Tahap | Data |
|---|---|
| A | IF006 berkontribusi ke CPL-01; ambang 70, target 75% |
| C | CPMK-1 diukur Tugas dan UTS; CPMK-2 diukur Proyek/UAS; CPMK-1 → CPL-01 = 0,90, CPMK-2 → CPL-01 = 0,10 |
| D | Tugas 94, UTS 92, Proyek/UAS 90 → dirilis |
| E | CPMK-1 = 93, CPMK-2 = 90 → **CPL-01 = 93 × 0,90 + 90 × 0,10 = 92,70**. Kelas: 8 dari 10 mahasiswa ≥ 70 = 80% ≥ 75% → G06 "ya". CPL-03 hanya 60% → G06 "tidak", sehingga CQI terbuka. |
| F | Wali melihat 2026IF001 tanpa tanda, sedangkan 2026IF007 ditandai "Perlu perhatian: CPL-01, CPL-02, CPL-03" |

## 10. Hal yang perlu diketahui

- **Diagram ini rancangan usulan (*to-be*)**, dan sudah sesuai dengan aplikasi per 10 Desember 2026.
- **Dua anotasi di brief sudah usang:**
  - A02 ("data dasar hanya lewat Django Admin"): T06 sekarang lewat Excel di aplikasi.
  - A03 ("jalur dikembalikan belum ada"): tombol Kembalikan RPS sekarang sudah ada.
- **G02 bukan penghenti.** CPL tanpa mata kuliah pengukur tetap tersimpan dengan peringatan; perbaikannya lewat versi kurikulum baru.
- **T13 dipicu tombol "Hitung capaian".** Siapa pemicu resminya belum diputuskan.
- **Yang belum ada di aplikasi:** pembuatan akun login baru, dan penutupan CQI oleh GPM (masih lewat Django Admin).

## 11. Istilah singkat

| Istilah | Arti |
|---|---|
| CPL | Capaian Pembelajaran Lulusan, milik program studi |
| CPMK | Capaian Pembelajaran Mata Kuliah, disusun dosen di RPS |
| RPS | Rencana Pembelajaran Semester per kelas |
| Ambang | Nilai minimal agar **seorang mahasiswa** dianggap menguasai CPL |
| Target | Persen mahasiswa yang harus mencapai ambang agar **kelas atau prodi** berhasil |
| Draft / Submitted / Verified / Released | Status: draf, diajukan, diverifikasi GPM, dirilis (sah dan terkunci) |
| CQI | Continuous Quality Improvement: tindak lanjut bila target tidak tercapai |
