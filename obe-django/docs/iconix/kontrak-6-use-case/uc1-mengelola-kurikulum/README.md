# UC1 Mengelola Kurikulum — artefak ICONIX (pola untuk UC2–UC6)

Folder ini berisi semua artefak ICONIX untuk UC1, dari storyboard sampai tabel jejak. Folder ini juga menjadi **contoh baku** bagi room lain yang mengerjakan UC2–UC6.

Kode yang menjadi acuan: `obe-django` per **10 Des 2026 malam**, sudah termasuk pembaruan AR-21 (kontribusi ≤ 1), AR-27 (kolom `angkatan` di Excel), dan AR-58 (label "Data Akademik").

## 1. Daftar berkas (baca berurutan)

| No | Berkas | Isi | Milestone ICONIX |
|---|---|---|---|
| 1 | [storyboard.md](storyboard.md) + `storyboard-*.png` (19 gambar) | GUI storyboard: urutan layar Kaprodi, tombol yang ditekan, layar galat. Ringkasan alur di [storyboard-00-alur.png](storyboard-00-alur.png) | Requirements Review |
| 2 | [teks-use-case.md](teks-use-case.md) | Teks use case format Rosenberg, setiap kalimat bernomor dan berlabel sumber [B]/[P AR-xx]/[D]/[I] | Requirements Review |
| 3 | [../domain-model/](../domain-model/README.md) | Domain model semua UC (dipakai bersama) | Requirements Review |
| 4 | [robustness-uc1.png](robustness-uc1.png) / [.puml](robustness-uc1.puml) | Robustness diagram: alur utama + 4a, 4b, 4c, 6a, 6b | Preliminary Design Review |
| 5 | [sequence-uc1-utama.png](sequence-uc1-utama.png) / [.puml](sequence-uc1-utama.puml) | Sequence alur utama + 4a, 4b, 4c (48 pesan) | Critical Design Review |
| 6 | [sequence-uc1-alternatif-6a-6b.png](sequence-uc1-alternatif-6a-6b.png) / [.puml](sequence-uc1-alternatif-6a-6b.puml) | Sequence alternatif 6a (Edit target) dan 6b (Tautkan angkatan) (21 pesan) | Critical Design Review |
| 7 | [jejak-uc1.md](jejak-uc1.md) | Tabel jejak: kalimat → layar → boundary/control/entity → pesan → kode (file:baris) → tes. Juga kamus nama pesan ↔ fungsi kode | Delivery |
| — | `sumber/` | Skrip yang membuat semua gambar dan tabel di atas | — |

## 2. Cara membuat ulang

**PlantUML tidak tersedia** di komputer ini: `which plantuml` kosong, tidak ada berkas `plantuml*.jar`, dan `brew list plantuml` → "No such keg". Java 17 ada, Graphviz tidak ada. Isi diagram tidak dikirim ke server PlantUML online, dan tidak ada paket baru yang dipasang.

Karena itu, setiap diagram punya **satu spesifikasi Python** yang menghasilkan dua keluaran dengan isi yang sama:
- `.puml`: sumber PlantUML resmi. Bila kelak PlantUML tersedia, berkas ini bisa langsung dirender. Tata letaknya akan berbeda, tetapi elemen dan pesannya sama.
- `.png`: digambar sendiri (SVG → Chrome headless), hitam putih (KV-9).

```sh
cd /Users/zoemohamed/project/research-system/obe-django
S=docs/iconix/kontrak-6-use-case/uc1-mengelola-kurikulum/sumber
.venv/bin/python docs/iconix/kontrak-6-use-case/domain-model/sumber/spec_domain.py   # domain model
.venv/bin/python $S/spec_robustness_uc1.py   # robustness (+ cek tabrakan garis)
.venv/bin/python $S/spec_sequence_uc1.py     # 2 sequence
.venv/bin/python $S/gen_docs.py              # teks-use-case.md + jejak-uc1.md (nomor baris kode diambil ulang)
```

Tangkapan layar storyboard (hanya pada basis data contoh, **bukan** `db.sqlite3`):

```sh
export DJANGO_SQLITE_PATH=/tmp/room1/storyboard.sqlite3   # basis data baru yang terpisah
rm -f $DJANGO_SQLITE_PATH && .venv/bin/python manage.py migrate && .venv/bin/python manage.py seed_demo
.venv/bin/python $S/capture.py                 # akun demo tanpa password + 16 tangkapan layar
.venv/bin/python $S/render_xlsx.py /tmp/room1/xlsx/template-kerangka-kurikulum.xlsx /tmp/room1/shots/sb03-berkas-template.png "Layar 3 · Berkas Template Kurikulum"
.venv/bin/python $S/render_xlsx.py /tmp/room1/xlsx/A-kerangka-kurikulum.xlsx /tmp/room1/shots/sb03b-berkas-terisi.png "Layar 3b · Berkas terisi"
.venv/bin/python $S/overview.py                # gambar ringkasan + salin semua ke folder ini
```

| Skrip di `sumber/` | Fungsi |
|---|---|
| `uc1_text.py` | **Satu sumber** semua kalimat use case. Dipakai teks-use-case.md, margin sequence (KV-7), dan tabel jejak, jadi ketiganya selalu sama |
| `iconix_draw.py` | Penggambar ikon ICONIX, robustness, sequence, dan domain model (dipakai juga oleh room lain) |
| `spec_robustness_uc1.py`, `spec_sequence_uc1.py` | Spesifikasi diagram UC1 (posisi, elemen, pesan, padanan kode, tes) |
| `codeloc.py` | Mencari nomor baris kode dan tes secara otomatis |
| `gen_docs.py` | Membuat teks-use-case.md dan jejak-uc1.md |
| `capture.py`, `render_xlsx.py`, `overview.py` | Tangkapan layar storyboard, gambar sheet Excel, dan gambar ringkasan |

## 3. Keputusan penamaan

| Hal | Keputusan | Dasar |
|---|---|---|
| Entity | Nama kelas Inggris persis seperti `models.py`: `Curriculum`, `Cpl`, `CourseCplMap`, … | KV-2, K14/AR-19 |
| Boundary | Bahasa Indonesia, diawali "Halaman …"/"Form …"; dua pengecualian: "Berkas Template Kurikulum" (berkas Excel) dan "Pesan Hasil Periksa/Impor" (kotak pesan) | KV-2, usulan tugas |
| Control | Kata kerja bahasa Indonesia, huruf kecil kecuali awal: "Periksa kerangka", "Tautkan angkatan" | Rosenberg |
| Operasi di sequence | Bahasa Indonesia `snake_case`, diawali kata kerja: `periksa_kerangka()`, `tautkan_ke()`, `simpan()` | KV-2 |
| Operasi tingkat kelas | Akhiran ` {kelas}` (di class diagram menjadi `{static}`) | KV-3 |
| Pembuatan objek | `«create» buat(…)` dari boundary ke entity, lalu `simpan()` | KV-4, KV-1 |
| Validasi isian | `validasi_isian()` pesan ke diri sendiri di boundary; aturan bisnis di entity | KV-5 |
| Galat | "tampilkan ulang … dengan pesan galat" | KV-8 |
| Nomor kalimat | `langkah.urutan` (4.2), alternatif `4a.1`. Nomor pesan sequence: U = utama, A = alternatif (U12, A5) | Untuk tabel jejak |
| Nama berkas | `storyboard-NN-nama.png`, `robustness-ucN.puml`, `sequence-ucN-utama.puml`, `sequence-ucN-alternatif-….puml`, `teks-use-case.md`, `jejak-ucN.md` | Pola untuk room lain |

## 4. Hasil cek aturan ICONIX

Cek dijalankan otomatis oleh skrip (lihat bagian 2), lalu gambar diperiksa mata.

**Robustness** (aktor Kaprodi digambar 2 kali, 8 boundary, 13 control, 10 entity, 63 garis)

| Aturan | Hasil |
|---|---|
| Aktor hanya terhubung ke boundary | ✓ (semua garis aktor menuju boundary) |
| Boundary ↔ control; control ↔ entity; control ↔ control | ✓ (0 sambungan terlarang) |
| Tidak ada boundary → entity | ✓ |
| Tidak ada entity → entity | ✓ |
| Control = kata kerja; boundary dan entity = kata benda | ✓ (dicek manual) |
| Setiap kalimat teks use case (alur utama + alternatif) muncul di robustness | ✓ (38 kalimat; angka kecil di bawah setiap elemen) |
| Tidak ada garis yang menembus ikon atau label elemen lain | ✓ (cek tabrakan otomatis) |
| Aktor digambar dua kali (atas: alur utama, bawah: 6a/6b) | Diperbolehkan Rosenberg; mengurangi garis silang |

**Sequence**

| Aturan | Hasil |
|---|---|
| Lifeline hanya aktor, boundary, dan entity dari robustness | ✓ (17 lifeline utama, 7 lifeline alternatif; semuanya ada di robustness) |
| Control bukan lifeline; setiap control terwujud sebagai pesan | ✓ (13 dari 13 control; lihat jejak-uc1.md bagian 3) |
| Setiap pesan bisa ditelusuri ke kalimat use case | ✓ (teks use case di margin kiri, KV-7) |
| Setiap pesan punya padanan fungsi kode | ✓ (jejak-uc1.md bagian 2; satu pengecualian: pesan U11 adalah aksi di luar sistem, A-1) |
| Alur alternatif 4a, 4b, 4c, 6a, 6b tergambar | ✓ (`alt`, `opt`, `loop`, catatan) |
| Hitam putih, tanpa nama kelas/metode framework di gambar | ✓ |

**Penyederhanaan yang dipakai (sengaja, dicatat):**
1. **Periksa dan Impor satu alur** (D-15): pesan 12–37 berlaku untuk keduanya; bedanya hanya di `alt [aksi = periksa]` / `[aksi = impor]` di akhir.
2. **Hak akses** (`_require_kaprodi`) hanya catatan, karena login dan hak akses bukan use case (AR-09, prasyarat P1).
3. **`audit()`** hanya catatan, karena AuditLog tidak ada di domain model.
4. **Penautan angkatan di alur utama** memakai satu pesan `Cohort.tautkan_ke()`; rinciannya (cari, cek riwayat, buat, simpan) digambar di sequence 6b karena kodenya sama (`link_cohort`).
5. Pesan antar-entity (mis. U18 `Curriculum → Course`, U37 `Cpl → CourseCplMap`, A14 `Cohort → Curriculum`) muncul karena control dialokasikan ke entity pemilik aturan. Ini wajar di sequence; robustness tetap tanpa garis entity–entity.
6. Lifeline entity digambar sejak atas walaupun objeknya baru dibuat oleh `«create»` (KV-4).

## 5. Temuan (dokumen vs kode)

| No | Temuan | Bukti | Usulan |
|---|---|---|---|
| T1 | Kontrak §6 menulis penautan angkatan sebagai **alternatif 5a**, padahal arahan koordinator menyebut **alur utama** | `../README.md:129`; kode `kaprodi_import.py` `import_curriculum_workbook` (lihat jejak 4.6) | Di teks ini: langkah 4.6 (alur utama, berlaku bila kolom angkatan diisi). Sesuaikan README kontrak |
| T2 | Kontrak langkah 5 hanya menyebut kurikulum, mata kuliah, CPL, pemetaan. Kode juga menyimpan **OutcomeTarget** dan menautkan **Cohort** | `../README.md:121`; tabel Entity UC1 tanpa Cohort di `../README.md:150` | Tambahkan OutcomeTarget dan Cohort |
| T3 | Kontrak §8 memakai nama lama: "Form Unggah Kerangka", "Hasil Periksa", control "Periksa berkas", "Simpan target" | `../README.md:324` | Ganti dengan nama di folder ini (Form Unggah Kurikulum, Pesan Hasil Periksa/Impor, dst.) |
| T4 | Kontrak menyebut template "kosong"; kode memberi baris contoh dummy dan contoh Target periode berjalan | `../README.md:118`; `kaprodi_import.py` `build_curriculum_template` | Ubah kata "kosong" menjadi "berisi contoh" |
| T5 | Setelah Periksa, halaman kembali ke daftar dan **berkas harus dipilih ulang** untuk Impor (berkas dibaca dua kali) | `kaprodi_views.py` `curriculum_import` (redirect ke `curriculum_list`) | Ditulis apa adanya (5.1). Bisa diperbaiki nanti, bukan wajib |
| T6 | Halaman Detail Kurikulum masih punya **impor Target CPL terpisah**, padahal AR-24 menggabungkan Excel Kaprodi | `templates/obe/curriculum_detail.html:19–26`; `kaprodi_import.import_target_workbook` | Perlu keputusan (lihat pertanyaan) |
| T7 | Petunjuk template berkata "Target periode berikutnya bisa diubah di web (Edit target)", padahal Edit target hanya mengubah target yang **sudah ada** | `kaprodi_import.py:57`; `kaprodi_edit.update_targets` | Ubah kalimat petunjuk, atau jelaskan bahwa target periode baru lewat impor Target CPL (T6) |
| T8 | Tombol **Edit kerangka** (revisi lewat formulir web → versi baru) tidak ada di kontrak dan bertentangan dengan A-1/AR-10 | `curriculum_detail.html:5`; `kaprodi_views.curriculum_edit`; `kaprodi_edit.save_curriculum_revision` | [I] perlu konfirmasi; tidak digambar |
| T9 | `curriculum_edit` dan `curriculum_cohort` tidak punya pengecualian superuser seperti view lain | `kaprodi_views.py:203`, `kaprodi_views.py:233` | Kecil; superuser di luar lingkup |
| T10 | Galat angkatan dari kolom Excel baru ketahuan **setelah** objek dibuat dan pesannya tanpa nomor baris ("Sheet Kurikulum, angkatan 2020: …") | `kaprodi_import.py` blok `link_cohort` di `import_curriculum_workbook` | Tidak salah (transaksi dibatalkan). Ditulis sebagai bagian 4a |
| T11 | Peringatan CPL tanpa pemetaan dihitung dari isi berkas, bukan dari basis data | `kaprodi_import.py` baris `measured = …` | Di sequence digambar sebagai `Cpl.cari_tanpa_pemetaan()` (rancangan) |
| T12 | `AchievementMember` dan `ImportedCplSource` dipakai kode UC3/UC5/UC6 tetapi tidak ada di daftar entity tugas | `services.py:222`, `views.py:1235`, `services.py:786` | Lihat `../domain-model/README.md` bagian 3 |

Nomor baris lengkap setiap fungsi ada di `jejak-uc1.md` (dibangkitkan otomatis).

## 6. Pola untuk room UC2–UC6

1. **Struktur folder:** `docs/iconix/kontrak-6-use-case/ucN-nama-use-case/` berisi `README.md`, `storyboard.md` + `storyboard-NN-*.png`, `teks-use-case.md`, `robustness-ucN.puml/.png`, `sequence-ucN-utama.puml/.png` (+ `sequence-ucN-alternatif-*.puml/.png` bila panjang), `jejak-ucN.md`, dan `sumber/`.
2. **Mulai dari kalimat:** tulis `ucN_text.py` (salin bentuk `uc1_text.py`). Semua kalimat bernomor dan berlabel; margin sequence dan tabel jejak membaca berkas yang sama.
3. **Pakai ulang penggambar:** impor `iconix_draw.py` dan `codeloc.py` dari `../uc1-mengelola-kurikulum/sumber/`. Salin `spec_robustness_uc1.py` dan `spec_sequence_uc1.py` sebagai titik awal. Jalankan `check_robustness()` sampai "tidak ada tabrakan".
4. **Robustness:** angka kalimat di bawah setiap elemen (`refs`), label `[kondisi]` hanya pada panah bercabang, label entity di kanan ikon. Aktor boleh digambar dua kali.
5. **Sequence:** lifeline urut aktor → boundary (urutan dipakai) → entity. Setiap pesan diberi `ctl` (nama control robustness), `code` (pakai `func`/`within`/`b_` agar nomor baris otomatis), dan `tests`. Gunakan `{'t': 'div'}` untuk memisahkan skenario.
6. **Storyboard:** tangkapan layar hanya di basis data contoh (`DJANGO_SQLITE_PATH` di `/tmp/…`), akun demo lewat `force_login`, tanda merah berisi nomor kalimat.
7. **Hitam putih**, tanpa nama kelas/metode Django di gambar; padanan kode hanya di `jejak-ucN.md`.
