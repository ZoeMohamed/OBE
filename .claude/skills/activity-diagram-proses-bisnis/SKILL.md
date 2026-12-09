---
name: activity-diagram-proses-bisnis
description: Menyusun brief activity diagram UML (diagram aktivitas) untuk proses bisnis dengan swimlane per peran, siap diserahkan ke agen ilustrator. Pakai saat pengguna minta activity diagram, diagram aktivitas, proses bisnis, business process, swimlane, alur kerja antarperan, atau proses berjalan/usulan untuk skripsi OBE (Kaprodi, GPM, Dosen Pengampu, Dosen Wali, Mahasiswa).
---

# Brief activity diagram proses bisnis

Skill ini menghasilkan **brief** (README) untuk agen ilustrator, bukan gambar akhir. Gaya dan disiplinnya sama dengan brief robustness, sequence, dan class di `obe-django/docs/iconix/`.

## 1. Kedudukan dalam ICONIX

- Activity diagram proses bisnis adalah **konteks sebelum use case**: siapa melakukan apa, dalam urutan apa, dan di mana keputusan bisnis diambil.
- ICONIX menjabarkan alur use case dengan **teks use case**, bukan activity diagram. Karena itu aksi di activity diagram berhenti di **tingkat tugas bisnis**. Langkah layar, tombol, validasi isian, dan keunikan kode tidak digambar; semua itu sudah ada di robustness dan sequence.
- Setiap aksi harus bisa ditelusuri ke kebutuhan (K-xx), use case (UC-xx), atau langkah SRS.

## 2. Sumber yang wajib dibaca dulu

Urutan prioritas mengikuti `obe-django/docs/iconix/MASTER-CONTEXT-SEQUENCE.md` bagian 2: **domain dan bisnis → metodologi → implementasi**.

| Sumber | Isi yang diambil |
|---|---|
| `obe-django/SRS_OBE_CPL.md` bagian 3, 5, 9, 10, 14 | Peran, tahap proses A–F, aturan RPS, pengecualian, keputusan yang perlu disahkan |
| `obe-django/docs/iconix/00-penurunan-kebutuhan.md` | Daftar kebutuhan dan aktor yang belum pasti |
| `obe-django/docs/iconix/02-spesifikasi-use-case.md` | Langkah UC-01..UC-11 |
| `obe-django/docs/iconix/MASTER-CONTEXT-SEQUENCE.md` bagian 5–7 | Glosarium, aturan R-xx, selisih S-xx, pemetaan K↔UC |
| `obe-django/obe/services.py`, `obe/permissions.py`, `obe/models.py` | **Pelengkap saja**: status yang dipakai, siapa yang boleh, pemeriksaan yang ada |

Basis data hanya boleh dibaca dengan `sqlite3 -readonly`. Jangan menjalankan perintah yang mengubah data.

## 3. Langkah kerja

1. **Tentukan jenis proses.** *Usulan* (to-be, ada lajur Sistem) atau *berjalan* (as-is, tanpa lajur Sistem). Jangan mengarang proses berjalan tanpa data wawancara atau dokumen; tulis sebagai pertanyaan terbuka.
2. **Inventaris peran.** Satu lajur per peran. Peran yang aktornya belum pasti tetap digambar di lajur sementara dan dicatat sebagai asumsi.
3. **Daftar aksi bisnis per tahap**, masing-masing dengan sumber dan label [B]/[P]/[D]/[I].
4. **Tentukan keputusan, perulangan, dan paralelisme.** Keputusan hanya untuk keputusan bisnis (layak/tidak, lengkap/tidak, efektif/tidak). Fork hanya bila dua kegiatan benar-benar tidak saling bergantung.
5. **Pecah bila terlalu padat.** Satu diagram ikhtisar (AD-00) dengan aksi panggil (⋔) ke diagram rinci. Satu diagram rinci tidak lebih dari kira-kira 15 aksi.
6. **Tulis tabel node dan tabel alur** untuk setiap diagram (format di bagian 6). Tabel adalah acuan; PlantUML hanya pratinjau.
7. **Render PlantUML** untuk memastikan alurnya tersambung, lalu lihat gambarnya.
8. **Jalankan pemeriksa struktur**: `python3 .claude/skills/activity-diagram-proses-bisnis/scripts/cek_brief.py <README.md>`.
9. **Isi quality gate** (bagian 7) dan beri vonis.

## 4. Konvensi tetap

| Kode | Konvensi |
|---|---|
| KA-1 | Lajur (swimlane) tegak, satu per peran. Nama lajur persis nama peran: Kaprodi, GPM, Dosen Pengampu, Dosen Wali, Mahasiswa, Sistem. |
| KA-2 | Label aksi: kata kerja aktif berawalan me- + objek, bahasa Indonesia, maksimal kira-kira 7 kata. Tanpa nama tombol, layar, kelas, atau method. |
| KA-3 | Aksi Sistem hanya digambar bila sistem **memeriksa aturan bisnis, menghitung, atau mengubah status**. Menampilkan data dan menyimpan isian biasa tidak digambar. |
| KA-4 | Status ditulis di label aksi Sistem, memakai istilah yang sama dengan teks use case (belum aktif/aktif, usulan/Approved, Draft/Submitted/Verified, Draft/Released, Open/Completed/Closed). Tidak memakai object node. |
| KA-5 | Keputusan: belah ketupat, pertanyaan ditulis di sampingnya. Setiap alur keluar punya guard dalam kurung siku, dan guard-guardnya saling lengkap. |
| KA-6 | Merge: belah ketupat tersendiri untuk menyatukan alur, terutama titik awal perulangan. Keputusan dan merge tidak digabung dalam satu belah ketupat. |
| KA-7 | Fork dan join: batang hitam tebal. Cabang yang selesai sendiri tanpa memengaruhi alur utama diakhiri **flow final** (⊗), tanpa join. |
| KA-8 | Aksi yang dirinci di diagram lain adalah **aksi panggil** dengan simbol garpu (⋔) di pojok kanan bawah, dan nomor diagram rinciannya di catatan. |
| KA-9 | Pemeriksaan isian, keunikan, login, dan hak akses tidak digambar. |
| KA-10 | Gaya hitam putih, garis 1,5 px, tanpa warna dan bayangan, Arial/Helvetica, tanpa judul besar di kanvas. |

## 5. Notasi untuk ilustrator

| Elemen | Bentuk |
|---|---|
| Awal | Lingkaran hitam penuh, diameter 20 px |
| Akhir aktivitas | Lingkaran hitam di dalam cincin (bullseye), 24 px |
| Akhir alur (flow final) | Lingkaran dengan tanda X, 22 px |
| Aksi | Persegi panjang bersudut bulat, teks 11–12 px di tengah |
| Aksi panggil | Aksi dengan simbol garpu ⋔ kecil di pojok kanan bawah |
| Keputusan dan merge | Belah ketupat 28 px |
| Fork dan join | Batang hitam, tebal 6 px |
| Alur | Garis utuh dengan kepala panah terbuka, siku-siku (orthogonal) |
| Guard | Teks `[ … ]` 10 px di dekat pangkal alur |
| Lajur | Kolom tegak dengan nama peran di kepala, garis pemisah tegak |

## 6. Format brief

Simpan di `obe-django/docs/iconix/brief-activity-<nama>/README.md`.

1. **Identitas**: jenis proses, peran, daftar diagram, sumber.
2. **Dasar domain**: peran dan tanggung jawab, aturan yang dipakai beserta label sumber.
3. **Konvensi**: rujuk KA-1..KA-10, tambahkan bila ada.
4. **Daftar diagram**: ID, judul, lajur, cakupan K/UC.
5. **Per diagram**, di bawah judul `### AD-xx …`:
   - tabel node dengan kepala persis `| ID | Partisi | Jenis | Label | Sumber |`
   - tabel alur dengan kepala persis `| # | Dari | Ke | Guard |`
   - catatan diagram
   - Nilai **Jenis**: `awal`, `akhir`, `akhir alur`, `aksi`, `aksi panggil`, `keputusan`, `merge`, `fork`, `join`.
6. **Keterlacakan**: setiap K/UC muncul di aksi mana.
7. **Asumsi, selisih implementasi, pertanyaan terbuka, di luar diagram.**
8. **Instruksi gambar**: nama berkas, ukuran kanvas, urutan lajur, perbedaan pratinjau dengan gambar akhir, larangan, daftar cek.
9. **PlantUML** setiap diagram.
10. **Quality gate** dan vonis.

### Pola PlantUML yang terbukti bekerja (PlantUML 1.2024.7)

```plantuml
@startuml contoh
skinparam monochrome true
skinparam shadowing false
skinparam defaultFontName Arial
skinparam ArrowThickness 1.5
skinparam swimlaneWidth same
|Peran A|
|Sistem|
|Peran A|
start
repeat
  :Mengajukan dokumen;
  |Sistem|
  :Memeriksa kelengkapan dokumen;
  backward:Merevisi dokumen;
repeat while (Dokumen lengkap?) is ([belum]) not ([lengkap])
stop
@enduml
```

- Deklarasikan semua lajur di awal untuk mengunci urutannya.
- **Tulis ulang penanda lajur di setiap cabang** `if`/`else`; kalau tidak, aksi cabang kedua ikut lajur terakhir.
- Perulangan: `repeat … repeat while (…) is ([…]) not ([…])`, dengan `backward:` untuk aksi di jalur balik.
- Keluar dari dalam perulangan: `stop` di dalam cabang. **Jangan memakai `break` atau `goto`**; hasilnya menyesatkan.
- `fork` dengan cabang berakhir `end` tetap menggambar batang join. Catat di brief bahwa batang itu tidak digambar.
- `backward:` hanya menampung **satu** aksi. Jalur balik yang berisi beberapa aksi di beberapa lajur (misalnya GPM mengembalikan → Sistem mengubah status → Dosen merevisi) tidak bisa digambar PlantUML. Untuk diagram seperti itu, pakai penggambar sendiri (bagian 9).

Render: `java -jar plantuml.jar -tpng berkas.puml` (tidak perlu `!pragma layout smetana` untuk activity diagram).

## 7. Quality gate

**A. Sumber**: setiap aksi punya sumber dan label; tidak ada asumsi yang disajikan sebagai fakta.
**B. Peran**: setiap aksi di lajur peran yang benar-benar melakukannya; peran yang belum pasti tercatat sebagai asumsi.
**C. Struktur** (diperiksa `cek_brief.py`): satu awal; setiap aksi punya satu alur masuk dan satu alur keluar; keputusan punya minimal dua alur keluar bertanda guard; merge punya minimal dua alur masuk; fork punya satu masuk dan minimal dua keluar; join punya minimal dua masuk dan satu keluar; tidak ada node yang tidak tersambung.
**D. Tingkat rinci**: tidak ada langkah layar, validasi isian, atau nama teknis (KA-2, KA-9).
**E. Konsistensi**: istilah dan status sama dengan teks use case, robustness, dan sequence; aksi panggil menunjuk diagram yang ada.
**F. Dasar domain**: aturan berlabel [I] saja tercatat sebagai asumsi; selisih implementasi tidak digambar sebagai rancangan.

Vonis: **PASS**, **PASS WITH DOCUMENTED ASSUMPTIONS** (ada asumsi tercatat), atau **NEEDS REVISION** (sebutkan butir yang gagal).

## 8. Aturan antar-agen

Agen ilustrator menggambar dari tabel node dan alur. Ia tidak menambah, menghapus, mengganti nama, atau memindah lajur aksi, dan tidak mengubah guard. Bila ada yang tidak jelas, kembalikan ke agen analisis.

## 9. Diagram end-to-end satu lembar (PDF)

Pakai cara ini bila pengguna minta **satu diagram untuk semua aktor dalam satu halaman PDF**. Contoh lengkapnya ada di `obe-django/docs/iconix/brief-activity-proses-bisnis/` (v2).

1. **Satu sumber data.** Tulis `sumber/<nama>_data.py` berisi `PAGE`, `LANES`, `COLUMNS` (jumlah baris dan pita tahap per kolom), `NODES` (id, kolom, lajur, baris, jenis, label, sumber, `xo`, `w`), `EDGES` (dengan `route` untuk garis balik), dan `NOTES`. Lihat `e2e_data.py` sebagai pola.
2. **Kertas.** Kira-kira 60 aksi butuh A1 lanskap dengan dua kolom bersambung lewat konektor UML (lingkaran berhuruf). Di bawah A1, teks aksi turun di bawah 8 pt.
3. **Letak.**
   - Urutan lajur dipilih supaya lompatan antarlajur pendek. Lajur Sistem ditaruh di tengah karena semua peran berinteraksi dengannya.
   - Aksi di lajur lain pada baris yang sama dihubungkan dengan garis mendatar; ini menghemat baris.
   - Garis balik lewat tepi lajur (`("edge", lajur, "L"/"R", mm)`) agar tidak memotong kotak.
4. **Gambar acuan**: `python3 scripts/gambar_activity.py data.py keluaran` menghasilkan SVG, PDF satu halaman (lewat Chrome tanpa jendela), dan PNG. Lihat PNG-nya. Perbaiki tumpang-tindih teks, garis yang menembus kotak, dan garis miring catatan, lalu render ulang.
5. **Tabel brief**: `python3 scripts/tabel_dari_data.py data.py node|alur|letak|balik|hitung`. Isi README dari templat (lihat `sumber/buat_readme.py`), jangan disalin tangan.
6. **Periksa**: `cek_brief.py` pada README, pastikan PDF tepat satu halaman dengan ukuran halaman yang benar, lalu isi quality gate dengan butir G "muat di satu halaman dan terbaca".
