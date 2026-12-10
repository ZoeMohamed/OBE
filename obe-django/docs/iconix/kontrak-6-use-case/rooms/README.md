# Empat room ICONIX OBELIKS (11 Des 2026)

Room **Pusat** adalah chat utama. Di sana keputusan diambil dan laporan dikumpulkan. Room lain hanya mengerjakan bagiannya, lalu melapor balik ke Pusat.

| No | Nama room | Ingat sebagai | Isi | Berkas handoff | Mulai |
|---|---|---|---|---|---|
| 1 | **Pondasi** | "pondasi rumah" | BPMN revisi kecil, gambar matriks FR×UC, validasi domain model dan diagram use case, penyelesaian paket UC1 | [ROOM-1-PONDASI.md](ROOM-1-PONDASI.md) | sekarang |
| 2 | **Ruang Dosen** | "ruang kerja dosen" | UC2 Mengelola RPS + UC3 Mengelola Nilai | [ROOM-2-RUANG-DOSEN.md](ROOM-2-RUANG-DOSEN.md) | setelah Pondasi menyelesaikan robustness UC1 |
| 3 | **Ruang Pantau** | "ruang memantau capaian" | UC4 Radar + UC5 Matriks + UC6 Jejak | [ROOM-3-RUANG-PANTAU.md](ROOM-3-RUANG-PANTAU.md) | bersamaan dengan Ruang Dosen |
| 4 | **Ruang Rakit** | "merakit semuanya" | Class diagram gabungan, domain model akhir, tabel milestone, jejak end-to-end, **Peta Artefak ↔ Aplikasi** | [ROOM-4-RUANG-RAKIT.md](ROOM-4-RUANG-RAKIT.md) | setelah Ruang Dosen dan Ruang Pantau selesai |

```
Pondasi ──► Ruang Dosen ──┐
        └─► Ruang Pantau ─┴─► Ruang Rakit ──► bawa ke Pak Edy
```

**Hemat token:** paling banyak **2 room berjalan bersamaan** (Ruang Dosen dan Ruang Pantau). Jangan memakai subagent di room mana pun.

---

## 1. Baca dulu (semua room)

| Urutan | Berkas | Isi |
|---|---|---|
| 1 | [../README.md](../README.md) | Kontrak 6 UC: keputusan K1–K17, asumsi A-1..A-6, spesifikasi UC1–UC6 (§6), rumus (§7), tabel milestone (§8) |
| 2 | [../fondasi/README.md](../fondasi/README.md) | Kebutuhan K-01..K-20, matriks FR→UC, jejak rinci FR → BPMN → UC → kode → tes, ID BPMN B1..B19, temuan T-1..T-5 |
| 3 | [../uc1-mengelola-kurikulum/README.md](../uc1-mengelola-kurikulum/README.md) | **Pola baku** satu paket UC: storyboard, teks, robustness, sequence, jejak, beserta skrip `sumber/` |
| 4 | [../../baseline-bimbingan-20261210/README.md](../../baseline-bimbingan-20261210/README.md) | 58 arahan dosen (AR-xx), dibaca bila perlu dasar keputusan |

Kalau dua sumber berbeda: **baseline → kontrak → kode**. Catat bedanya sebagai temuan, jangan memilih sendiri.

## 2. Aturan wajib (semua room)

1. **`db.sqlite3` tidak boleh diubah.** Kalau perlu membaca, pakai `sqlite3 -readonly`. Jangan menjalankan `seed_* --reset`, `rebuild_cpl_import`, `replace_domain_seed`, atau perintah apa pun dengan `--apply`.
2. **Jangan mengunggah apa pun ke server 8000** (basis data utama) **maupun 8001** (server latihan pemilik). Untuk mencoba alur, pakai *test client* Django pada basis data cerita milik room sendiri (bagian 4).
3. Jangan membuka atau menyalin `~/Downloads/Asesmen_CPL_Anonim.xlsx`. Jangan menulis password atau email asli.
4. **Jangan mengubah kode aplikasi** (`obe/`, `templates/`, `config/`). Kalau diagram tidak cocok dengan kode, catat sebagai temuan.
5. Hanya tulis di **folder milik room sendiri**:

   | Room | Boleh menulis di |
   |---|---|
   | Pondasi | `fondasi/`, `domain-model/`, `use-case-6.*`, `sumber/`, `uc1-mengelola-kurikulum/`, `../bpmn-alur-end-to-end/` |
   | Ruang Dosen | `uc2-mengelola-rps/`, `uc3-mengelola-nilai/` |
   | Ruang Pantau | `uc4-radar-mahasiswa/`, `uc5-matriks-cpl/`, `uc6-jejak-capaian/` |
   | Ruang Rakit | `integrasi/` (baru), kontrak `../README.md` §8 dan §10; setelah Pondasi selesai, juga `domain-model/` |

   Setiap room juga mengisi bagian "Laporan" di berkas handoff-nya sendiri.
6. Jangan commit. Jangan memakai subagent.

## 3. Konvensi yang menyatukan semua room

**Nama** (KV-1..KV-9, sama dengan UC1):

| Kode | Aturan |
|---|---|
| KV-1 | Pesan simpan ke entity selalu `simpan()` |
| KV-2 | Nama entity dalam bahasa Inggris, sama persis dengan `models.py` (`Rps`, `Cpmk`, `Score`, `Achievement`, …). Boundary memakai "Halaman …", "Form …", "Berkas …", atau "Pesan …" |
| KV-3 | Operasi dalam bahasa Indonesia, snake_case. Operasi tingkat kelas diberi `{kelas}` |
| KV-4 | Pembuatan objek: `«create» buat(…)` |
| KV-5 | Validasi isian di boundary: `validasi_isian()` |
| KV-6 | Galat: "tampilkan ulang … dengan pesan galat" |
| KV-7 | Robustness: aktor → boundary; boundary ↔ control; control ↔ entity/control. **Tidak boleh** boundary → entity. Nama control berupa kata kerja |
| KV-8 | Sequence: lifeline diambil dari robustness, teks UC ada di margin kiri |
| KV-9 | Hitam putih |

**Nama layar** mengikuti menu dan tombol di aplikasi: Kurikulum, Perkuliahan, Radar Mahasiswa, Matriks CPL, Jejak Capaian, Unggah RPS, Ajukan, Unggah nilai, Rilis, Hitung capaian. Lihat `templates/obe/*.html` (AR-57: jangan memakai istilah aneh).

**ID yang sama di semua artefak:**

```
K-xx (kebutuhan) → Bn (tugas BPMN) → UCn langkah x.y → R-n (robustness) → SD-n (sequence, halaman 1/2…) → CD (class) → kode file:fungsi → tes
```

| Artefak | Nama berkas | Kode |
|---|---|---|
| Robustness | `robustness-ucN.png` + `.puml` (**satu per UC**) | R-N |
| Sequence | `sequence-ucN.png` (boleh `-1`, `-2` kalau terlalu panjang) | SD-N (1/2) |
| Teks UC | `teks-use-case.md` | kalimat bernomor 1.1, 4a.1, … |
| Storyboard | `storyboard.md` + `storyboard-*.png` | Layar n |
| Jejak | `jejak-ucN.md` | — |
| Coba di aplikasi | `coba-di-aplikasi.md` (bagian 5) | — |

## 4. Satu cerita data untuk semua storyboard

Semua storyboard memakai cerita yang **sama** dengan UC1 dan contoh Excel:

> KUR-UAT (angkatan 2028) → kelas **2028-UAT201-A** → dosen `u2` (akun `dosen`) → wali `u4` (akun `wali`) → mahasiswa 2028IF001–003 → CPL-01 100% Achieved, CPL-02 66,67% Not Achieved (2028IF003 di bawah ambang CPL-02).

Buat basis data cerita **di folder sementara room sendiri**. Jangan memakai salinan `db.sqlite3`. Resep ini sudah diuji 11 Des, 13 langkah lolos:

```sh
cd /Users/zoemohamed/project/research-system/obe-django
export DJANGO_SQLITE_PATH=/tmp/<nama-room>/cerita.sqlite3   # mis. /tmp/ruang-dosen/cerita.sqlite3
export CONTOH_OUT=/tmp/<nama-room>/xlsx                       # supaya uat/template-contoh tidak ditimpa
mkdir -p "$CONTOH_OUT"
.venv/bin/python manage.py migrate -v0
.venv/bin/python manage.py seed_demo
.venv/bin/python uat/buat_template_contoh.py                  # A → C → D → Ajukan → E1/E2 → Rilis → Hitung
```

- Hasilnya: basis data yang sudah melewati **seluruh alur**. Cocok untuk layar "sesudah" dan untuk Ruang Pantau.
- Untuk layar "sebelum", misalnya kelas yang belum punya RPS, buat basis data kedua dengan `migrate` dan `seed_demo` saja. Lalu jalankan langkah yang perlu lewat *test client* di skrip capture room. Contohnya ada di `uat/buat_template_contoh.py` dan `uc1-…/sumber/capture.py`.
- Akun di basis data cerita **tidak punya password**. Masuklah lewat `client.force_login(...)`, seperti skrip contoh.

## 5. Tabel "coba di aplikasi" (wajib di setiap paket UC)

Tujuannya: setiap kalimat use case bisa dicoba pemilik di aplikasi, dan setiap diagram terbukti sama dengan kondisi aplikasi sekarang.

| Kalimat UC | Elemen diagram (R / SD) | Login | Buka (menu → URL) | Lakukan (tombol, berkas di `uat/template-contoh/`) | Yang muncul (pesan/layar persis) | Layar storyboard | Tes |
|---|---|---|---|---|---|---|---|
| contoh: UC3 3 | R-3 "Rilis nilai"; SD-3 pesan 14 | `dosen` | Perkuliahan → 2028-UAT201-A (`/classes/<id>/`) | **Rilis 6 nilai Draft** | "6 nilai dirilis dan sekarang terkunci." | 3-04 | `DosenFlowTests.test_release_is_all_or_nothing` |

- Pesan ditulis **persis** seperti yang muncul di aplikasi. Ambil dari keluaran test client, jangan dari ingatan.
- Pemilik akan mencoba tabel ini di server latihan 8001, dengan urutan seperti walkthrough di Pusat.

## 6. Melapor balik ke Pusat

Di akhir berkas handoff masing-masing (bagian "Laporan"), tulis:
1. berkas yang dibuat atau diubah (path lengkap);
2. checklist yang selesai dan yang belum;
3. **temuan**: beda antara diagram, dokumen, dan kode, beserta usulannya;
4. pertanyaan yang butuh keputusan pemilik.

Lalu pemilik menyalin ringkasan laporan itu ke chat Pusat.
