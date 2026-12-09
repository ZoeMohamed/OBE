# 00 — INDUK: konteks bersama proyek OBELIKS (semua aktor)

Keadaan per **10 Desember 2026**. Berkas ini adalah **pusat** paket handoff. Setiap berkas aktor (`10-kaprodi.md` … `50-mahasiswa.md`) hanya memuat hal yang khusus aktornya, lalu menunjuk ke bagian di sini dengan format **INDUK §n**. Nomor bagian di berkas ini **tidak boleh diubah**; bila menambah, tambahkan di akhir bagian atau sebagai subbagian baru.

Semua path relatif terhadap `/Users/zoemohamed/project/research-system/`, kecuali ditulis lengkap.

---

## §0 Cara memakai paket ini

| Berkas | Untuk |
|---|---|
| `README.md` | Daftar isi paket dan **prompt pembuka** untuk tiap room aktor |
| `00-INDUK.md` | Konteks bersama: pengguna, batasan, domain, proses, kebutuhan, use case, artefak, implementasi, keputusan, koordinasi |
| `10-kaprodi.md` | Room Kaprodi |
| `20-dosen-pengampu.md` | Room Dosen Pengampu |
| `30-gpm.md` | Room GPM |
| `40-dosen-wali.md` | Room Dosen Wali |
| `50-mahasiswa.md` | Room Mahasiswa |

Aturan jejak:
1. Setiap klaim di berkas aktor menyebut sumbernya: bagian INDUK (`INDUK §4.5`), dokumen (`docs/iconix/…`), atau kode (`obe/services.py:56`).
2. ID yang dipakai bersama:

| Awalan | Arti | Daftar ada di |
|---|---|---|
| `A01`–`A64` | Aksi di activity diagram end-to-end v2 | §6.2 |
| `K-01`… | Kebutuhan (nomor pengguna) | §7 |
| `UC-01`… | Use case | §8 |
| `R-01`… | Aturan bisnis | §4.5 |
| `S-01`… | Selisih implementasi yang tidak boleh digambar sebagai rancangan | §4.6 |
| `A-01`… (bertanda hubung) | Asumsi pada alur bisnis | §6.3 |
| `PB-01`… | Prinsip bisnis SRS | §4.4 |
| `KV`, `KC`, `KA` | Konvensi sequence, class, activity | §9.1 |

3. Bila room aktor mengubah sesuatu yang menyangkut aktor lain atau berkas bersama, ikuti §15. Catat perubahannya di berkas aktornya bagian "Log sesi", lalu laporkan ke room utama supaya INDUK diperbarui.
4. Transkrip percakapan asal (untuk menelusuri keputusan) ada di `~/.claude/projects/-Users-zoemohamed-project-research-system/`:

| Sesi | Isi | Periode |
|---|---|---|
| `971e3083-…` | **Room utama**: analisis awal, fitur dashboard, SRS, ICONIX Kaprodi (robustness, sequence, class), activity v2, handoff | Sep–Des 2026 |
| `90c0c68d-…` | Room Dosen Pengampu: analisis kebutuhan K-07..K-13, implementasi alur Excel, UAT | 26 Nov–9 Des |
| `36826ff4-…` | Room Kaprodi: rencana hemat, draf UC-13 dan UC-14 | 26 Nov–9 Des |
| `9c3fdf71-…` | Migrasi ke `obeliks-v2` | 16 Nov |

---

## §1 Pengguna dan cara bekerja

- Mahasiswa S1 Informatika di Indonesia. Skripsi: **Sistem Pengukuran CPL berbasis OBE** (aplikasi OBELIKS). Aplikasi sudah berjalan; yang dikerjakan adalah **dokumentasi metode ICONIX** dan penutupan celah implementasi secara selektif.
- Mengetik cepat dengan banyak salah ketik. Tafsirkan maksudnya; jangan mengoreksi ejaannya.
- **Mudah kewalahan.** Jawab singkat, satu hal dalam satu waktu, hal terpenting di awal, lalu tawarkan langkah berikutnya.
- Selalu berikan **path lengkap** untuk setiap berkas yang dibuat atau dirujuk.
- Bahasa Indonesia. Label diagram pakai kalimat sederhana, jangan "terlalu AI".
- Handoff dikirim sebagai markdown di chat atau berkas; bukan artifact.
- Keluaran yang biasa diminta: **brief untuk agen ilustrator**, yaitu README yang diikuti agen lain untuk menggambar diagram.
- Penomoran diagram mengikuti **nomor kebutuhan K-xx**. Contohnya, "robustness 5" berarti K-05.
- Preferensi yang pernah disebut:
  - Persistensi ditulis `simpan()` ("gak usah operasi insert").
  - Dasar desain adalah domain/bisnis; implementasi hanya pelengkap.
  - Kerjakan satu aktor dalam satu waktu.

## §2 Batasan keamanan (wajib di setiap room)

1. Jangan menghapus, mengosongkan, atau memindah:
   - `~/Library/Caches` secara keseluruhan
   - `~/Library/Application Support`, `Containers`, `Group Containers`, `Keychains`, `Cookies`, `HTTPStorages`, `Preferences`
   - profil browser atau data login aplikasi apa pun

   Jangan menyentuh, membaca, atau menyalin `~/.appdata-backups.noindex`. Untuk membersihkan disk: ukur dulu, tunjukkan path dan ukurannya, hapus hanya yang disetujui pengguna, dan jalankan `~/.local/bin/appdata-backup` sebelumnya.
2. Jangan menghapus akun atau melakukan logout di proyek Codex-Manager.
3. **Basis data acuan** `obe-django/db.sqlite3` (terakhir berubah 20 November 2026):
   - Hanya dibaca dengan `sqlite3 -readonly`.
   - Jangan menjalankan `seed_* --reset`, `rebuild_cpl_import`, `replace_domain_seed`, atau perintah apa pun dengan `--apply` terhadapnya.
   - Uji coba memakai **salinan** dengan pola `uat/jalankan_uat.sh` (§3.4).
4. Satu-satunya data nyata adalah `~/Downloads/Asesmen_CPL_Anonim.xlsx` (185 mahasiswa, SHA-256 diawali `2210ccc9`; tidak ada di repo).
5. Jangan menulis password atau email pengguna di dokumen.
6. **`obe-django` bukan repo git.** Sebelum mengubah kode, salin berkas yang akan diubah ke `obe-django/backups/kode-sebelum-<topik>-<YYYYMMDD>/`. Pola ini sudah dipakai di `backups/kode-sebelum-alur-dosen-20261126/`.

---

## §3 Proyek dan lingkungan

### §3.1 Folder

| Folder | Isi |
|---|---|
| `obe-django/` | Aplikasi yang berjalan: Django 5.2.17, SQLite, Django Templates, JavaScript canvas, openpyxl. 61 tabel. **39 tes lolos** (10 Des 2026). |
| `obe-django/SRS_OBE_CPL.md` | SRS bisnis v2.0: peran, proses tahap A–F, rumus, aturan RPS, keputusan yang perlu disahkan |
| `obe-django/docs/iconix/` | Dokumen ICONIX (§9) |
| `obe-django/docs/handoff/2026-12-10/` | Paket handoff ini |
| `obe-django/uat/` | Perangkat UAT alur Dosen Pengampu (§3.4) |
| `obe-django/backups/` | Lima salinan basis data (September), cadangan kode sebelum alur Dosen, dan cadangan analisis Dosen sebelum revisi |
| `obeliks-v2/` | Rancangan ulang (discovery), belum ada kode. Dokumen ICONIX adalah rancangan *to-be* untuk proyek ini. Handoff teknis: `obeliks-v2/docs/handoff/2026-11-15/HANDOFF.md`. |
| `rps-obe-studio/` | Editor RPS React di browser; tidak terhubung ke Django |
| `gibsteam/` | Referensi GIBS/SPMI (Vue + Express). Pola unduh-isi-unggah Excel diambil dari sini. |
| `.claude/skills/activity-diagram-proses-bisnis/` | Skill activity diagram beserta skrip pengecek dan penggambar |

### §3.2 Menjalankan aplikasi

```sh
cd /Users/zoemohamed/project/research-system/obe-django
.venv/bin/python manage.py runserver 127.0.0.1:8000
```

Server yang dijalankan agen mati sendiri sekitar 10 menit; sarankan pengguna menjalankannya sendiri di terminal.

### §3.3 Akun uji dan identitas domainnya

Password tidak ditulis; minta kepada pengguna. Login memakai username.

| Login | Identitas domain | Peran | Catatan |
|---|---|---|---|
| `admin2`, `shakilaAdmin` | U01 | KAPRODI + superuser | Satu-satunya yang bisa membuka `/admin/` dan `/tables/` |
| `kaprodi` | U01 | KAPRODI | Melihat 200 kelas, 260 mahasiswa program studinya |
| `dosen` | U02 | DOSEN_PENGAMPU | 70 kelas yang diampu |
| `gpm` | U03 | GPM | Cakupan sama dengan Kaprodi |
| `wali` | U04 | DOSEN_WALI | 70 baris perwalian (semuanya milik U04) |
| `mahasiswa` | US001 | MAHASISWA | Hanya dirinya sendiri |

### §3.4 UAT dan tes

- UAT alur Dosen:
  - `sh uat/jalankan_uat.sh --reset` menyalin basis data ke `uat/db-uat.sqlite3` dan menjalankan server di port **8001** (`DJANGO_SQLITE_PATH`).
  - Skenario: `uat/UAT-dosen-pengampu.md`, kelas K66.
  - Berkas uji: `rps-K66-salah.xlsx`, `nilai-K66-uat.xlsx`, `nilai-K66-salah.xlsx`.
- Tes otomatis: `.venv/bin/python manage.py test obe`. Hasil 10 Des 2026: **39 tes, OK**, termasuk 6 tes `DosenFlowTests`. Tes memakai basis data tes terpisah.

---

## §4 Domain OBE

### §4.1 Rantai bisnis (SRS bagian 1)

```text
Kurikulum → Profil Lulusan → CPL → Mata Kuliah pendukung → CPMK dalam RPS → Sub-CPMK dan pertemuan
→ Asesmen dan rubrik → Nilai mahasiswa → Poin kontribusi MK → Nilai CPL mahasiswa
→ Capaian kelas/angkatan/kurikulum → Evaluasi dan CQI
```

RPS adalah lapisan tengah: ia menerjemahkan CPL milik program studi menjadi CPMK, asesmen, dan rubrik yang menghasilkan nilai. Dashboard tidak menciptakan nilai baru.

### §4.2 Glosarium

| Istilah | Arti | Kelas / tabel | Yang memutuskan |
|---|---|---|---|
| Program studi | Pemilik kurikulum dan mata kuliah; data awal | `Program` | Di luar sistem |
| Kurikulum | Kerangka resmi program studi, berversi, memuat anggaran poin | `Curriculum` | Kaprodi |
| Anggaran poin | Baku **144**; dibagi ke CPL sebanding SKS | atribut `Curriculum.total_points` | Kaprodi (keputusan pembimbing) |
| Profil lulusan | Gambaran peran lulusan; dihubungkan ke CPL | `GraduateProfile`, `CplProfileMap` | Kaprodi |
| Mata kuliah / penempatan | Kode, nama, SKS / mata kuliah di kurikulum pada semester tertentu | `Course` / `CurriculumCourse` | Kaprodi |
| CPL | Capaian Pembelajaran Lulusan, berlaku pada satu kurikulum | `Cpl` | Kaprodi |
| Bobot kontribusi | Sumbangan satu mata kuliah-dalam-kurikulum terhadap satu CPL; diusulkan lalu disetujui | `CourseCplMap` | Kaprodi |
| Ambang / target | Nilai minimal mahasiswa / persentase mahasiswa yang harus mencapai ambang | `OutcomeTarget` | Kaprodi |
| Periode, angkatan | Semester akademik; kelompok tahun masuk yang mengikuti satu kurikulum | `Period`, `Cohort` | Di luar sistem / Admin Akademik |
| Kelas, penugasan dosen, peserta | Penyelenggaraan mata kuliah pada periode dan angkatan | `ClassSection`, `TeachingAssignment`, `Enrollment` | Admin Akademik (SRS 3) |
| RPS | Rencana Pembelajaran Semester per kelas, berversi | `Rps` | Dosen; diverifikasi GPM |
| CPMK | Capaian Pembelajaran Mata Kuliah | `Cpmk`, `RpsCpmk`, `CpmkCplMap` | Dosen |
| Asesmen, rubrik, nilai | Alat ukur, kriteria, skor | `Assessment`, `AssessmentCpmkMap`, `Rubric*`, `Score` | Dosen |
| Kebijakan formula | Kebijakan perhitungan capaian | `FormulaPolicy` | Program studi |
| Capaian | Hasil perhitungan per mahasiswa dan per kelas, beserta jejak sumbernya | `CalculationRun`, `Achievement`, `AchievementSource` | Sistem |
| CQI | Temuan, akar masalah, tindakan, bukti, verifikasi, penutupan | `Cqi`, `CqiAction`, `Evidence`, `CqiVerification` | GPM; PIC = Dosen |
| Perwalian | Pasangan dosen wali dan mahasiswa | `StudentAdvisor` | Admin Akademik |

### §4.3 Rumus

```text
Sasaran (model N-point, 00-penurunan-kebutuhan.md):
  nilai CPL mahasiswa = Σ poin diraih ÷ Σ paket terukur × 100      contoh 45,48 ÷ 48,00 × 100 = 94,75
  Anggaran 144 → CPL (sebanding SKS) → mata kuliah (SKS) → CPMK (bobot, bilangan bulat)

SRS bagian 6:
  nilai asesmen normal = skor ÷ skor maks × 100
  nilai CPMK           = Σ(nilai asesmen × faktor asesmen→CPMK)
  nilai CPL dari MK    = Σ(nilai CPMK × faktor CPMK→CPL)            tidak dibagi jumlah CPMK
  faktor MK            = bobot MK ÷ Σ bobot MK yang terukur
  nilai CPL mahasiswa  = Σ(nilai CPL dari MK × faktor MK)           tidak dibagi jumlah MK
  workbook: POIN = nilai akhir ÷ 100 × bobot; PAKET = Σ bobot MK yang punya nilai;
            NILAI = POIN ÷ PAKET × 100; MINIMAL = ambang ÷ 100 × PAKET
  coverage       = bobot terukur ÷ bobot penuh × 100
  capaian kohort = mahasiswa unik mencapai ambang ÷ mahasiswa unik valid × 100   (dibandingkan target)

Contoh jalur CPMK (analisis Dosen §6.12, UAT): CPMK-1 = 94×0,5 + 92×0,5 = 93;
  CPMK-2 = 90; CPL-01 dari IF001 = 93×0,90 + 90×0,10 = 92,70
```

- Pembilang rumus diisi **Dosen** (nilai). Penyebutnya ditetapkan **Kaprodi** (bobot, SKS, anggaran).
- Mata kuliah yang tidak diambil **bukan nol**. Nilai nol yang sah dihitung nol.
- Mata kuliah yang diulang memakai penawaran terbaru.
- Pembulatan ROUND_HALF_UP dua desimal.

### §4.4 Prinsip bisnis (SRS 2)

| ID | Prinsip |
|---|---|
| PB-01 | CPL milik program studi |
| PB-02 | RPS menerjemahkan CPL |
| PB-03 | Setiap nilai punya jejak |
| PB-04 | Kontribusi dijumlahkan |
| PB-05 | Mata kuliah yang tidak diambil bukan nol |
| PB-06 | Mahasiswa dihitung unik |
| PB-07 | Hanya nilai Released yang dihitung |
| PB-08 | Hasil disimpan sebagai snapshot |
| PB-09 | Target berbeda dari nilai |
| PB-10 | AI hanya membantu |

### §4.5 Aturan bisnis (master context 6.1)

Label sumber: [B] dokumen bisnis, [P] pembimbing, [D] domain OBE, [I] hanya di implementasi (dicatat sebagai asumsi).

| ID | Aturan | Sumber | Status |
|---|---|---|---|
| R-01 | Kurikulum dimiliki satu program studi | [B][I] | pasti |
| R-02 | Program, kode, dan versi kurikulum tidak kembar | [I] | perlu konfirmasi |
| R-03 | Kurikulum aktif tidak diubah; perubahan lewat versi baru | [B][I] | pasti |
| R-04 | Anggaran 144, dibagi ke CPL sebanding SKS | [P][I] | pasti |
| R-05 | Mata kuliah dimiliki satu program studi | [B][I] | pasti |
| R-06 | Kode mata kuliah unik dalam program studi | [I] | perlu konfirmasi; untuk impor, mata kuliah lama dipakai ulang bila nama dan SKS sama (keputusan pengguna 26 Nov) |
| R-07 | SKS menentukan pembagian anggaran | [P][B] | pasti |
| R-08 | Mata kuliah ditempatkan paling banyak sekali per kurikulum | [B][I] | sebagian perlu konfirmasi |
| R-09 | CPL berlaku pada satu kurikulum | [B][I] | pasti |
| R-10 | Kode CPL unik per kurikulum dan versi | [I] | perlu konfirmasi |
| R-11 | Bobot untuk pasangan mata-kuliah-dalam-kurikulum dan CPL | [B][I] | pasti |
| R-12 | Bobot > 0 | [I] | perlu konfirmasi |
| R-13 | Satu pasangan sekali per versi | [I] | perlu konfirmasi |
| R-14 | Bobot diusulkan lalu disetujui; hanya yang disetujui yang dipakai | [B][I] | pasti |
| R-15 | Bobot yang disetujui tidak diubah | [I] | perlu konfirmasi |
| R-16 | Ambang menilai mahasiswa; target menilai program studi | [B][D] | pasti |
| R-17 | Ambang dan target per CPL per periode | [B][I] | pasti |
| R-18 | Ambang dan target mengacu ke kebijakan formula | [I] | perlu konfirmasi |
| R-19 | Satu target untuk CPL atau CPMK, tidak keduanya | [I] | perlu konfirmasi |

Aturan alur Dosen dan GPM yang dipakai di kode (`obe/services.py`):
- Penyusun RPS bukan verifikatornya.
- Total bobot asesmen Published = 1.
- Setiap CPMK punya asesmen dan pemetaan Approved ke CPL mata kuliah kelasnya.
- 16 pertemuan [I].
- Rubrik Published lengkap [I].
- Nilai hanya bisa dirilis dari RPS Verified.
- Released terkunci.

### §4.6 Selisih implementasi yang tidak boleh digambar sebagai rancangan

| ID | Perilaku `obe-django` | Status 10 Des |
|---|---|---|
| S-01 | Tidak ada form untuk Kaprodi; semua lewat Admin superuser | masih; rencana UC-13/14 |
| S-02 | Pelaku penetapan bobot tidak dicatat | masih; semua 66 bobot Approved tanpa pengusul atau penyetuju |
| S-03 | Target dikunci permanen begitu dibuat dan tidak dibatasi keunikannya | masih |
| S-04 | Ambang tidak seragam: 70 di kebijakan formula, 60 di sebagian target dan di workbook | masih |
| S-05 | Status memakai dua kata untuk satu keadaan (Active/Approved) di CPL dan CPMK | masih |
| S-06 | CPL bisa ditambahkan ke kurikulum yang sudah disetujui | masih |
| S-07 | Persetujuan bobot tidak punya perintah sendiri | masih; rencana UC-14 |

### §4.7 Keputusan yang harus disahkan prodi (SRS 14)

- Ambang (baseline 60 workbook) dan target kohort.
- Mata kuliah ulang memakai yang terbaru.
- Mata kuliah tidak diambil bukan nol.
- CPL lintas versi tidak digabung.
- Definisi mahasiswa valid.
- Bobot MK–CPL oleh Kaprodi.
- Bobot CPMK–CPL oleh dosen, diverifikasi GPM/Kaprodi.
- Penyusun dan pengesah RPS berbeda.
- AI hanya rekomendasi.

---

## §5 Peran dan batas kewenangan

| Peran | Tanggung jawab (SRS 3) | Kode peran | Berkas aktor |
|---|---|---|---|
| Kaprodi | Kurikulum, profil lulusan, CPL, mata kuliah, bobot, ambang dan target; membaca capaian | `KAPRODI` | `10-kaprodi.md` |
| Dosen Pengampu | RPS, CPMK, asesmen, nilai; PIC tindakan CQI | `DOSEN_PENGAMPU` | `20-dosen-pengampu.md` |
| GPM | Memeriksa konsistensi OBE, memverifikasi RPS, memantau mutu, CQI | `GPM` | `30-gpm.md` |
| Dosen Wali | Memantau mahasiswa bimbingan; saran akademik | `DOSEN_WALI` | `40-dosen-wali.md` |
| Mahasiswa | Mengikuti pembelajaran; melihat hasil pribadi | `MAHASISWA` | `50-mahasiswa.md` |
| Sistem | Memeriksa aturan, menghitung, mengubah status | — | INDUK §10 |
| Admin Akademik | Periode, kelas, penugasan dosen, peserta, perwalian | **tidak ada di `obe_role`** | LUAR (rencana Kaprodi hemat) |
| Pimpinan/Reviewer | Membaca ringkasan evaluasi | tidak ada | LUAR |

Pemisahan peran (SRS 3.1):
- Penyusun RPS bukan pengesah tunggal.
- Pengelola program tidak boleh diam-diam mengubah nilai.
- Penutup CQI berbeda dari pelaksana tindakan.
- Mahasiswa hanya melihat data dirinya sendiri.

Cakupan data di kode (`obe/permissions.py`):
- Kaprodi dan GPM: per program studi.
- Dosen: per kelas yang diampu (`TeachingAssignment`).
- Wali: per perwalian aktif (`StudentAdvisor`).
- Mahasiswa: dirinya sendiri.
- Superuser: semuanya.

---

## §6 Proses bisnis end-to-end

Sumber resmi: `docs/iconix/brief-activity-proses-bisnis/`.
- Gambar acuan: `acuan-activity-e2e.pdf`, satu halaman A1 lanskap.
- Data: `sumber/e2e_data.py`.
- Brief: `README.md`. Vonisnya PASS WITH DOCUMENTED ASSUMPTIONS.

Ini proses **usulan** (*to-be*). Proses berjalan (*as-is*) belum dibuat karena datanya belum ada.

### §6.1 Tujuh tahap

```mermaid
flowchart TD
  T1[1 Penyiapan kurikulum — Kaprodi, GPM, Sistem — sekali per versi] --> T2
  T2[2 Penyiapan periode — ambang/target, kelas, dosen, peserta] --> T3
  T3[3 Penyusunan dan verifikasi RPS — Dosen, Sistem, GPM] --> T4
  T4[4 Pembelajaran dan penilaian — Dosen, Mahasiswa, Sistem] --> T5
  T5[5 Pengukuran capaian — Sistem] --> T6
  T6[6 Pembacaan capaian — Kaprodi, Dosen Wali, Mahasiswa paralel] --> T7
  T7[7 Evaluasi dan CQI — GPM, Dosen, Sistem] -- periode berikutnya --> T2
```

### §6.2 Daftar 64 aksi menurut lajur

| Lajur | Jumlah | ID |
|---|---|---|
| Kaprodi | 14 | A01 A03 A04 A05 A06 A10 A12 A14 A15 A16 A17 A48 A49 A50 |
| GPM | 11 | A08 A09 A27 A28 A31 A54 A55 A56 A58 A59 A60 |
| Sistem | 19 | A02 A07 A11 A13 A25 A26 A29 A32 A38 A41 A42 A43 A44 A45 A46 A47 A57 A61 A64 |
| Dosen Pengampu | 15 | A18 A19 A20 A21 A22 A23 A24 A30 A33 A35 A37 A39 A40 A62 A63 |
| Mahasiswa | 3 | A34 A36 A53 |
| Dosen Wali | 2 | A51 A52 |

| ID | Aksi | ID | Aksi |
|---|---|---|---|
| A01 | Membuat kurikulum berversi | A33 | Melaksanakan perkuliahan sesuai RPS |
| A02 | Menyimpan kurikulum berstatus belum aktif | A34 | Mengikuti perkuliahan |
| A03 | Mendaftarkan mata kuliah beserta SKS | A35 | Memberikan asesmen |
| A04 | Menempatkan mata kuliah pada kurikulum dan semester | A36 | Mengerjakan asesmen |
| A05 | Merumuskan CPL kurikulum | A37 | Memasukkan skor mentah dan skor rubrik |
| A06 | Mengusulkan bobot kontribusi mata kuliah terhadap CPL | A38 | Menyimpan nilai berstatus Draft |
| A07 | Menyimpan pemetaan berstatus usulan | A39 | Memeriksa nilai Draft |
| A08 | Memeriksa kecukupan mata kuliah pengukur tiap CPL | A40 | Merilis nilai |
| A09 | Menyampaikan CPL yang belum cukup terukur | A41 | Memeriksa syarat rilis |
| A10 | Menyetujui bobot kontribusi | A42 | Mengubah status nilai menjadi Released |
| A11 | Mengubah status pemetaan menjadi Approved | A43 | Menghitung nilai CPMK dari nilai asesmen |
| A12 | Mengaktifkan kurikulum | A44 | Menghitung nilai CPL tiap mata kuliah |
| A13 | Mengubah status kurikulum menjadi aktif | A45 | Menghitung nilai CPL mahasiswa dari poin dan paket |
| A14 | Menetapkan ambang dan target CPL periode | A46 | Membandingkan nilai dengan ambang dan menghitung cakupan |
| A15 | Membuka kelas untuk angkatan dan periode | A47 | Menyimpan snapshot beserta jejak sumbernya |
| A16 | Menugaskan dosen pengampu ke kelas | A48 | Memilih angkatan dan konteks analisis |
| A17 | Mendaftarkan mahasiswa ke kelas | A49 | Membaca nilai, cakupan, dan capaian kohort |
| A18 | Membuka kelas yang ditugaskan | A50 | Menelusuri asal nilai CPL |
| A19 | Menyusun RPS dan rencana pertemuan | A51 | Membaca capaian CPL mahasiswa bimbingan |
| A20 | Merumuskan CPMK beserta level Bloom | A52 | Memberi saran akademik |
| A21 | Memetakan CPMK ke CPL yang disetujui beserta bobotnya | A53 | Melihat capaian CPL pribadi |
| A22 | Menyusun asesmen dan bobotnya terhadap CPMK | A54 | Menilai capaian CPL terhadap target |
| A23 | Menyusun rubrik asesmen | A55 | Menilai efektivitas tindakan CQI |
| A24 | Mengajukan RPS | A56 | Menutup CQI |
| A25 | Memeriksa kelengkapan RPS | A57 | Mengubah status CQI menjadi Closed |
| A26 | Mengubah status RPS menjadi Submitted | A58 | Menelusuri penyebab gap |
| A27 | Memeriksa konsistensi OBE pada RPS | A59 | Mencatat temuan dan akar masalah |
| A28 | Mengembalikan RPS dengan catatan revisi | A60 | Menetapkan PIC, tindakan, bukti, dan tenggat |
| A29 | Mengembalikan status RPS menjadi Draft | A61 | Mencatat CQI berstatus Open beserta tindakannya |
| A30 | Merevisi RPS | A62 | Melaksanakan tindakan perbaikan |
| A31 | Memverifikasi RPS | A63 | Mengunggah bukti pelaksanaan |
| A32 | Mengubah status RPS menjadi Verified | A64 | Mengubah status tindakan menjadi Completed |

### §6.3 Asumsi alur (status 10 Des)

| ID | Asumsi | Status |
|---|---|---|
| A-01 | Kaprodi membuka kelas, menugaskan dosen, mendaftarkan mahasiswa | **Dibalik** oleh `rencana-kaprodi-hemat.md` keputusan 1: tugas Admin Akademik (LUAR). Activity v2 **belum** diperbarui; A15–A17 masih di lajur Kaprodi. |
| A-02 | GPM memeriksa kecukupan pemetaan sebelum pengesahan | Dipakai UC-13 (peringatan di pratinjau) dan UC-14 (syarat Sahkan) |
| A-03 | Kurikulum diaktifkan setelah pemetaan disetujui | Diwujudkan UC-14: setujui dan aktifkan dalam satu tombol |
| A-04 | Ambang dan target ditetapkan setiap periode | Tetap (UC-12) |
| A-05 | RPS yang dikembalikan menjadi Draft | Fitur "kembalikan" belum dibangun. Revisi di kode = unggah ulang, yang membuat versi Draft baru. |
| A-06 | Kelengkapan RPS diperiksa saat diajukan | **Sudah di kode**: `check_rps_complete` dipanggil di `submit_rps` dan `verify_rps` |
| A-07 | Verifikator RPS adalah GPM | Sesuai kode |
| A-08 | Pemicu perhitungan | Di kode: tombol Hitung capaian untuk dosen kelas, GPM, dan Kaprodi; pemicu resmi belum diputuskan |
| A-09 | PIC CQI adalah Dosen Pengampu | Sesuai data |
| A-10 | Rubrik hanya bila perlu | Di kode: rubrik bawaan satu kriteria dibuat otomatis saat impor RPS |
| A-11 | 16 pertemuan [I] | Diisi lewat sheet Pertemuan di template RPS |
| A-12 | Total bobot asesmen = 1 [I] | Diperiksa importer dan `check_rps_complete` |
| A-13 | Efektivitas CQI dinilai pada putaran berikutnya | Tetap |

---

## §7 Kebutuhan (register K)

| K | Aktor | Kebutuhan | Dokumen asal |
|---|---|---|---|
| K-01 | Kaprodi | Mengelola kurikulum (tambah, aktivasi) | Dokumen pengguna "ANALISIS KEBUTUHAN SISTEM AKTOR KAPRODI" (di luar repo; tersalin di transkrip `90c0c68d`) |
| K-02 | Kaprodi | Mendaftarkan mata kuliah | idem |
| K-03 | Kaprodi | Memetakan mata kuliah ke kurikulum | idem |
| K-04 | Kaprodi | Membuat CPL | idem |
| K-05 | Kaprodi | Menetapkan bobot kontribusi CPL | idem |
| K-06 | Kaprodi | Menetapkan ambang dan target CPL | idem |
| K-07 | Dosen | Menyusun RPS kelas | `docs/iconix/analisis-kebutuhan-dosen-pengampu.md` |
| K-08 | Dosen | Merumuskan CPMK | idem |
| K-09 | Dosen | Memetakan CPMK ke CPL | idem |
| K-10 | Dosen | Menyusun asesmen dan memetakannya ke CPMK | idem |
| K-11 | Dosen | Mengajukan RPS | idem |
| K-12 | Dosen | Memasukkan nilai asesmen | idem |
| K-13 | Dosen | Merilis nilai | idem |
| K-14 … | GPM, Dosen Wali, Mahasiswa | **Belum dianalisis.** Usulan: lanjutkan dari K-14 dengan metode penelusuran yang sama. | — |

- Metode penurunan: *backward reasoning*, yaitu "agar hasil ini ada, data apa yang harus ada lebih dulu, dan siapa yang mengisinya?"
- Analisis Dosen (revisi 10 Des) menelusuri kunci asing dari `obe_achievement` ke akar `obe_program`. Versi sebelum revisi ada di `backups/analisis-kebutuhan-dosen-pengampu-sebelum-trace-20261210.md`.
- `docs/iconix/00-penurunan-kebutuhan.md` adalah penurunan awal lintas aktor (12 kebutuhan, nomor biasa, bukan kode K).
- Nomor 7 di sana kira-kira setara K-08 dan K-09. Analisis Dosen bagian 8 mencatat perbedaan pembagian ini sebagai hal yang perlu dikonfirmasi.

---

## §8 Register use case

| UC | Nama | Aktor | Status 10 Des | Teks |
|---|---|---|---|---|
| UC-01 | Kelola kurikulum | Kaprodi | Akan dipensiunkan bila UC-13/14 disetujui | `02-spesifikasi-use-case.md` |
| UC-02 | Kelola mata kuliah kurikulum | Kaprodi | idem | idem |
| UC-03 | Kelola CPL | Kaprodi | idem | idem |
| UC-04 | Petakan CPL–MK beserta bobot | Kaprodi | idem (langkah 4 pindah ke UC-14) | idem |
| UC-05 | Susun CPMK dan petakan ke CPL | Dosen | Teks lama berbasis form; realisasi kode lewat impor RPS. Perlu ditulis ulang. | idem |
| UC-06 | Kelola asesmen | Dosen | idem | idem |
| UC-07 | Input nilai (Draft) | Dosen | Realisasi kode lewat impor nilai | idem |
| UC-08 | Rilis nilai | Dosen | Realisasi kode: tombol rilis semua nilai kelas | idem |
| UC-09 | Hitung capaian dan snapshot | Sistem | Ada di kode; dipicu tombol | idem |
| UC-10 | Lihat capaian CPL | Kaprodi (juga GPM) | ADA. Rencana: menyerap UC-11. | idem |
| UC-11 | Telusuri asal nilai CPL | Kaprodi | ADA; rencana digabung ke UC-10 | idem |
| UC-12 | Tetapkan ambang dan target CPL | Kaprodi | **Draf**; brief robustness dan sequence ada; kode belum | `brief-robustness-UC12/README.md` bagian 0 |
| UC-13 | Impor kerangka kurikulum | Kaprodi | **Draf**; kode belum | `docs/iconix/draf-UC13-impor-kerangka-kurikulum.md` |
| UC-14 | Sahkan kurikulum | Kaprodi | **Draf**; kode belum | `docs/iconix/draf-UC14-sahkan-kurikulum.md` |
| (usulan) | Impor RPS kelas, Ajukan RPS, Impor nilai kelas, Rilis nilai kelas | Dosen | Belum bernomor dan belum ditulis. Nomor bebas berikutnya: UC-15. | — |
| (belum) | Verifikasi/kembalikan RPS, CQI | GPM | Belum ada | — |
| (belum) | Lihat capaian mahasiswa bimbingan / pribadi | Wali / Mahasiswa | Belum ada; "di luar lingkup inti" di `02-spesifikasi` | — |

**Aturan penomoran:** nomor yang dipensiunkan **tidak dipakai ulang** (`rencana-kaprodi-hemat.md`).

---

## §9 Artefak ICONIX

### §9.1 Konvensi

- **Robustness:**
  - Aktor ↔ boundary.
  - Boundary ↔ aktor atau control.
  - Control ↔ boundary, entity, atau control.
  - Entity ↔ control saja.
- **Control bukan kelas.** Di sequence, control direalisasikan sebagai operasi pada kelas penerima pesan.
- Sequence adalah rancangan *to-be*. Nama framework dilarang. Login tidak digambar.
- Konvensi sequence (master context bagian 10):

| Kode | Isi |
|---|---|
| KV-1 | `simpan()` |
| KV-2 | Entity berbahasa Inggris; boundary "Form …/Daftar …"; operasi berbahasa Indonesia, snake_case |
| KV-3 | `{kelas}` di sequence → `{static}` di class diagram |
| KV-4 | `«create» buat(…)` |
| KV-5 | `validasi_isian()` di boundary; aturan bisnis di entity |
| KV-6 | Return message opsional |
| KV-7 | Teks use case di margin kiri |
| KV-8 | "tampilkan ulang form dengan pesan galat" |
| KV-9 | Hitam putih |

- KC (class diagram): atribut berbahasa Indonesia sama dengan parameter; tipe UML dasar; kunci asing digambar sebagai asosiasi; pesan dari atau ke aktor bukan operasi.
- KA-1..KA-13 (activity): lihat `.claude/skills/activity-diagram-proses-bisnis/SKILL.md`.
- Format brief sequence 9 bagian, diakhiri quality gate A–G. Vonis: PASS / PASS WITH DOCUMENTED ASSUMPTIONS / NEEDS REVISION.
- Acuan lengkap: `docs/iconix/MASTER-CONTEXT-SEQUENCE.md` (v2, 23 Nov).

### §9.2 Register artefak (semua di `docs/iconix/`)

| Artefak | Aktor / UC | Status |
|---|---|---|
| `00-penurunan-kebutuhan.md` | Lintas aktor | Selesai (Okt) |
| `01-use-case.puml/.png`, `02-spesifikasi-use-case.md` | UC-01..UC-11 | Belum memuat UC-12..UC-14 dan UC Dosen baru |
| `MASTER-CONTEXT-SEQUENCE.md` | Semua | v2. Belum menyebut UC-13/14, analisis Dosen, dan paket handoff ini. |
| `brief-robustness-UC01-aktivasi/`, `UC02/`, `UC03/`, `UC04/` (v2), `UC12/` | Kaprodi K-01..K-06 | Selesai, berbasis form |
| Robustness K-01 tambah | Kaprodi | Digambar pengguna: `brief-sequence-UC01/referensi-robustness-1.png` |
| `brief-sequence-UC01/` (v2), `UC01-aktivasi/`, `UC02/` (v2), `UC03/`, `UC04/` (v2), `UC12/` | Kaprodi | Selesai, berbasis form; versi lama di `README-v1.md` |
| `brief-class-kaprodi/` | Kaprodi | Selesai (10 entity, 31 operasi, 14 boundary), berbasis form |
| `brief-activity-proses-bisnis/` (v2) | Semua | Selesai; satu halaman A1; versi enam diagram di `v1-enam-diagram/` |
| `analisis-kebutuhan-dosen-pengampu.md` | Dosen K-07..K-13 | Revisi 10 Des (penelusuran kunci asing) |
| `draf-UC13-…`, `draf-UC14-…`, `rencana-kaprodi-hemat.md` | Kaprodi | Draf dan usulan (26 Nov) |
| `HANDOFF-2026-11-26.md`, `HANDOFF-KAPRODI-2026-11-26.md` | — | **Digantikan** paket ini; lihat koreksinya di §14 |
| Robustness, sequence, class untuk Dosen, GPM, Wali, Mahasiswa | — | **Belum ada** |
| `03-robustness-UC05.puml`, `03-robustness-RA/RB.*` | — | Usang; jangan dipakai |

---

## §10 Implementasi `obe-django` (keadaan 10 Des)

### §10.1 Peta kode

| Berkas | Isi |
|---|---|
| `obe/models.py` | 61 tabel, termasuk `GraduateProfile` (:115), `CplProfileMap` (:142), `Cohort` (:102), dan `LoginProfile` |
| `obe/services.py` | `audit`, `check_rps_complete`, `verify_rps`, **`submit_rps`** (baru), `release_score`, **`release_class_scores`** (baru), `close_cqi`, `calculate_class`, proyeksi CPL (`cpl_point_budget`, `build_student_cpl_profile`, `aggregate_student_cpl_measurements`, `imported_dashboard_snapshot`) |
| `obe/dosen_import.py` (baru 26 Nov) | Template dan importer RPS kelas (sheet RPS, Pertemuan, CPMK, CPMK_CPL, Asesmen, Asesmen_CPMK, plus Daftar_CPL) dan nilai kelas. Semua-atau-tidak-sama-sekali; hasilnya Draft; batas 5 MB; rubrik bawaan otomatis. |
| `obe/importers.py` | Impor workbook historis (jalur kedua) |
| `obe/permissions.py` | Cakupan per peran (§5) |
| `obe/views.py` | dashboard, matrix, students, student_cpl_detail, classes, class_detail (diperluas), **class_action**, **class_template**, trace, cqi_list, ai_list, table_list (superuser), export_csv, evidence_download |
| `obe/admin.py` | Semua model, hanya untuk superuser; `frozen()` mengunci baris berversi yang sudah disahkan |
| `templates/obe/class_detail.html` | Penanda 6 langkah, tombol per peran, tabel pemetaan, nilai, dan hasil |
| `obe/tests.py` | 39 tes, termasuk `DosenFlowTests` (6) |

### §10.2 Alamat

| Alamat | Isi |
|---|---|
| `/` | Dashboard radar |
| `/matriks/` | Matriks |
| `/students/`, `/students/<nim>/cpl/` | Daftar dan detail mahasiswa |
| `/classes/`, `/classes/<id>/` | Daftar dan halaman kelas |
| `/classes/<id>/aksi/` | POST: `impor_rps`, `ajukan_rps`, `verifikasi_rps`, `impor_nilai`, `rilis_nilai`, `hitung` |
| `/classes/<id>/template/<rps\|nilai>/` | Unduh template Excel |
| `/achievement/<id>/` | Jejak asal nilai |
| `/cqi/` | Daftar CQI; hanya peran berwenang (Kaprodi, GPM, Dosen) |
| `/ai/` | Rekomendasi AI |
| `/evidence/<id>/` | Unduh bukti |
| `/tables/` | Ekspor CSV; **hanya superuser** |
| `/admin/` | Django Admin; hanya superuser |

### §10.3 Tombol di halaman kelas menurut peran (`_class_roles`)

| Peran di kelas | Tombol |
|---|---|
| Dosen yang ditugaskan | Unduh template RPS, Unggah RPS, Ajukan RPS, Unduh template nilai, Unggah nilai, Rilis semua nilai |
| GPM program studi | Verifikasi RPS (saat ada RPS Submitted) |
| Dosen, GPM, Kaprodi | Hitung capaian (saat RPS Verified dan ada nilai Released) |
| Kaprodi | Melihat nilai dan hasil; tidak ada tombol tulis lain |
| Wali | Melihat RPS; tidak melihat nilai teman; tanpa tombol |
| Mahasiswa | 404 bila bukan peserta |

### §10.4 Empat jalur perhitungan yang tidak boleh tertukar

1. **Snapshot per kelas** (`calculate_class`). Hasil kelas = persentase mahasiswa mencapai ambang. Otomatis membuat CQI bila target kelas tidak tercapai.
2. **Dashboard dan matriks resmi.** Agregasi berbobot mata kuliah–CPL yang **terkini**.
3. **Detail mahasiswa resmi.** Alokasi poin bulat dari 144, dihitung saat halaman dibuka. Inilah sumber selisih **92,25 vs 92,70** di UAT.
4. **Impor workbook.** Poin ÷ paket dari bobot mentah, disimpan di tabel `Imported*`.

`student_cpl_detail` memakai profil impor lebih dulu, baru jatuh ke profil resmi. Pilihan sumber data di dashboard tidak ikut ke halaman detail.

### §10.5 Isi basis data acuan (dibaca 26 Nov dan 10 Des, tidak berubah)

| Data | Isi |
|---|---|
| Program / kurikulum | 1 / KUR-2020, KUR-2024, KUR-POIN (v1, semuanya Approved, anggaran 144) |
| Angkatan | COH1–COH4 (2020–2023) → CUR1; COH5–COH7 (2024–2026) → CUR2; PT-COH (2027) → PT-KUR |
| CPL, profil lulusan, peta profil | 19 (15 Active, 4 Approved), 4, 6 |
| Mata kuliah, penempatan, bobot | 44, 54, 66 (semuanya Approved) |
| Target / kebijakan formula | 197 (50 CPL, 147 CPMK), ambang 70 dan 60 bercampur / WEIGHTED-ATTAINMENT, ambang 70, target 75 |
| Kelas, peserta, mahasiswa | 200 kelas; 5.704 baris peserta; 260 mahasiswa |
| Penugasan, perwalian | 70 penugasan (semuanya U02); 70 perwalian (semuanya U04) |
| RPS / nilai / asesmen | 69 Verified, 5 Draft / 1.819 Released, 50 Draft / 199 Published, 15 Draft |
| Perhitungan / CQI | 64 Completed / 237 Open, 2 Closed, 2 tindakan, 67 bukti, 2 verifikasi Effective |
| Dataset impor | `XLSX-2210ccc92d0c` Active: 185 mahasiswa, 4.985 hasil, 148 baris `ImportedCourseCplMap` |

### §10.6 Temuan yang belum diperbaiki

| ID | Temuan | Menyangkut |
|---|---|---|
| H01 | Cakupan matriks dataset impor bocor: mahasiswa yang berhak 1 baris mendapat 185 (184 di luar haknya). **Masih terjadi**, dicek ulang 10 Des dengan `obe-django/.venv/bin/python obeliks-v2/docs/handoff/2026-11-15/reproduce_import_scope.py` (hanya baca; exit 1 = bocor). Penyebab: `imported_dashboard_snapshot()` tidak dibatasi hak pengguna. | Wali, Mahasiswa (juga dashboard impor) |
| T-01 | Detail mahasiswa memakai poin bulat, sehingga 92,25 ≠ 92,70 dari snapshot | Mahasiswa, Wali, Kaprodi |
| T-02 | Detail mahasiswa mendahulukan profil impor | Mahasiswa, Wali |
| T-03 | Nilai CPL lintas mata kuliah (sasaran skripsi) tidak disimpan; dihitung ulang setiap kali halaman dibuka | Semua pembaca |
| T-04 | Importer workbook **tidak** menulis `CourseCplMap` resmi, tidak membuat Curriculum, OutcomeTarget, atau TeachingAssignment, dan butuh Program/Curriculum/Cohort/Period sudah ada | Kaprodi |
| T-05 | Daftar periksa analisis Dosen bagian 8 melompat dari nomor 1 ke 3 | Dosen (rapikan) |

---

## §11 Strategi realisasi (masukan dosen pembimbing, 26 Nov)

> Analisis semua aktor dan semua aksi. Tidak semua harus diimplementasikan atau dibuat ulang. Contoh: Kaprodi tidak punya form; strategi tercepat adalah impor Excel.

| Kode | Cara |
|---|---|
| ADA | Pakai fitur yang sudah jalan |
| IMPOR | Template Excel → unggah → pratinjau (dry-run atau Draft) → terapkan |
| TOMBOL | Satu tombol yang memanggil layanan, supaya pelaku dan waktunya tercatat |
| LUAR | Di luar sistem |
| TUNDA | Tetap dianalisis, tetapi tidak dibangun |

| Aktor | Ringkasan strategi | Keadaan kode |
|---|---|---|
| Kaprodi | IMPOR kerangka kurikulum (UC-13), TOMBOL Sahkan (UC-14), FORM kecil ambang dan target (UC-12), ADA membaca (UC-10) | **Belum dibangun** |
| Dosen | IMPOR RPS, TOMBOL Ajukan, IMPOR nilai, TOMBOL Rilis, TOMBOL Hitung | **Sudah dibangun** (26 Nov), UAT dan tes ada |
| GPM | TOMBOL Verifikasi (sudah ada); TOMBOL Kembalikan RPS; CQI IMPOR/TUNDA; TOMBOL Tutup CQI | Verifikasi ada; sisanya belum |
| Dosen Wali | ADA membaca; saran LUAR; data perwalian IMPOR (Admin Akademik) | ADA |
| Mahasiswa | ADA membaca; perkuliahan dan asesmen LUAR | ADA |

**Jalur cepat vs jalur lengkap:**
- Jalur lengkap (CPMK) **sekarang sudah berjalan untuk Dosen**.
- Jalur cepat (workbook) tetap menjadi sumber data nyata.
- Keduanya tidak dicampur dalam satu radar.
- Pilihan jalur untuk bab implementasi skripsi belum disahkan dosen.

---

## §12 Log keputusan

| Tanggal | Keputusan | Sumber |
|---|---|---|
| Okt–Nov | Penomoran diagram mengikuti K; ICONIX adalah rancangan *to-be* untuk `obeliks-v2`; domain di atas implementasi | Room utama |
| 19 Nov | Master context v2 (konvensi KV, label sumber, quality gate G) | `MASTER-CONTEXT-SEQUENCE.md` |
| 20 Nov | Brief class diagram Kaprodi | `brief-class-kaprodi/` |
| 23 Nov | Activity end-to-end satu halaman A1 menggantikan enam diagram | `brief-activity-proses-bisnis/` |
| 26 Nov | Masukan dosen: analisis semua, implementasi selektif | §11 |
| 26 Nov | Alur Dosen lewat Excel dibangun (K-07..K-13) | Transkrip `90c0c68d`, `uat/UAT-dosen-pengampu.md` |
| 26 Nov | Rencana Kaprodi hemat: UC-13, UC-14, UC-12, UC-10; kelas menjadi tugas Admin Akademik; persetujuan dan aktivasi dijadikan satu tombol; UC-11 digabung ke UC-10; profil lulusan masuk template | `rencana-kaprodi-hemat.md` |
| 26 Nov | Pengguna: unggah ulang boleh selama kurikulum belum disahkan; mata kuliah lama dipakai ulang bila sama | `draf-UC13` bagian 4 |
| 10 Des | Analisis Dosen ditulis ulang dengan penelusuran kunci asing | `analisis-kebutuhan-dosen-pengampu.md` |
| 10 Des | Paket handoff per aktor ini dibuat | Room utama |

## §13 Pertanyaan terbuka lintas aktor

1. Pilihan jalur (cepat atau lengkap) untuk bab implementasi; perlu pengesahan dosen.
2. Pemicu resmi perhitungan capaian (A-08).
3. Apakah activity v2 diperbarui setelah A-01 dibalik? (A15–A17 dipindah ke lajur Admin Akademik, atau ditandai LUAR.) Bila diperbarui, ubah `sumber/e2e_data.py`, lalu render ulang (§16).
4. Apakah proses berjalan (*as-is*) diminta? Datanya belum ada.
5. Apakah analisis kebutuhan GPM, Wali, dan Mahasiswa dibuat dengan metode yang sama (K-14 dst.)?
6. Ambang mana yang berlaku: 60 atau 70 (S-04)?

## §14 Koreksi atas handoff lama (26 Nov)

| Klaim lama | Yang benar |
|---|---|
| Kaprodi bisa mengekspor CSV di `/tables/` | `/tables/` hanya untuk superuser |
| Importer workbook sudah mencakup data Kaprodi | Bobot masuk `ImportedCourseCplMap`, bukan `CourseCplMap`; Curriculum, OutcomeTarget, dan TeachingAssignment tidak dibuat (T-04) |
| Kelengkapan RPS hanya diperiksa saat verifikasi | Sejak 26 Nov juga diperiksa saat diajukan |
| 33 tes | 39 tes |
| Dosen belum bisa mengisi apa pun | Bisa lewat halaman kelas (§10.3) |

## §15 Aturan koordinasi antar room

| Kepemilikan | Berkas |
|---|---|
| **Milik room aktor** | Berkas aktornya di paket ini (bagian Log sesi), dokumen ICONIX baru untuk aktornya (`docs/iconix/brief-*-UCxx/`, `draf-UCxx-*.md`, `analisis-kebutuhan-<aktor>.md`), dan modul kode baru khusus aktornya (misalnya `obe/kaprodi_import.py`) |
| **Bersama** (ubah hanya dengan langkah di bawah) | `obe/models.py`, `obe/services.py`, `obe/views.py`, `config/urls.py`, `obe/permissions.py`, `templates/obe/base.html`, `templates/obe/class_detail.html`, `static/obe/app.css`, `obe/tests.py`, `docs/iconix/MASTER-CONTEXT-SEQUENCE.md`, `02-spesifikasi-use-case.md`, `01-use-case.puml`, `brief-activity-proses-bisnis/sumber/e2e_data.py`, dan paket handoff ini |

Langkah sebelum mengubah berkas bersama:
1. Salin berkasnya ke `obe-django/backups/kode-sebelum-<topik>-<YYYYMMDD>/` (atau `backups/<nama>-sebelum-<topik>-<YYYYMMDD>.md` untuk dokumen).
2. Ubah sesedikit mungkin dan jangan mengubah perilaku aktor lain.
3. Jalankan `.venv/bin/python manage.py test obe`. Semua tes lama harus tetap lolos.
4. Catat di berkas aktor bagian "Log sesi": berkas, alasan, tes.
5. Minta pengguna membawa log itu ke room utama supaya INDUK diperbarui.

Hal yang tidak boleh dilakukan:
- Jangan mengubah `db.sqlite3`.
- Jangan memakai ulang nomor UC atau K yang sudah dipakai.
- Jangan menghapus brief lama; simpan sebagai `README-vN-<alasan>.md`.

## §16 Alat dan perintah

```sh
# Tes
cd /Users/zoemohamed/project/research-system/obe-django && .venv/bin/python manage.py test obe
# UAT (salinan basis data, port 8001)
sh uat/jalankan_uat.sh --reset
# Membaca basis data
sqlite3 -readonly db.sqlite3 "select status,count(*) from obe_rps group by 1;"
# Activity v2: gambar ulang, bangun README, cek (dari research-system/)
SK=.claude/skills/activity-diagram-proses-bisnis/scripts; BR=obe-django/docs/iconix/brief-activity-proses-bisnis
python3 $SK/gambar_activity.py $BR/sumber/e2e_data.py $BR/acuan-activity-e2e
python3 $BR/sumber/buat_readme.py && python3 $SK/cek_brief.py $BR/README.md
```

- PlantUML: jar lama sudah terhapus; unduh ulang versi 1.2024.7 bila perlu. Untuk robustness dan class pakai `!pragma layout smetana`.
- Keterbatasan PlantUML activity: `backward:` hanya memuat satu aksi; `break` dan `goto` menyesatkan.
- Chrome tanpa jendela bisa mencetak HTML/SVG ke PDF (dipakai `gambar_activity.py`).
- Memori proyek Claude: `~/.claude/projects/-Users-zoemohamed-project-research-system/memory/`, terutama:
  - `dosen-strategi-realisasi-impor.md`
  - `alur-dosen-pengampu-excel.md`
  - `obeliks-v2-migration-context.md`
