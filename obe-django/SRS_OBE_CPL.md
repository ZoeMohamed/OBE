# SRS Bisnis — Sistem Penilaian CPL Berbasis OBE

## Dokumen kebutuhan bisnis dan aturan pengukuran

**Versi:** 2.0 — Business First  
**Tanggal:** 1 Oktober 2026  
**Tujuan dokumen:** menyamakan pemahaman Kaprodi, GPM, dosen, dan pengembang
tentang proses penilaian CPL sebelum membahas detail teknis aplikasi.

> Fokus dokumen ini adalah **alur akademik, arti data, aturan penilaian, rumus,
> tanggung jawab pengguna, dan hasil yang dibutuhkan**. Nama framework, tabel
> database, API, dan detail deployment bukan bagian utama dokumen ini.

---

## 1. Ringkasan bisnis

Sistem Pengukuran CPL adalah sistem yang menghubungkan perencanaan pembelajaran
dengan hasil belajar mahasiswa.

Rantai bisnis utamanya adalah:

```text
Kurikulum
  → Profil Lulusan
  → CPL Program Studi
  → Mata Kuliah pendukung CPL
  → CPMK dalam RPS
  → Sub-CPMK dan pertemuan
  → Asesmen dan rubrik
  → Nilai mahasiswa
  → Poin kontribusi MK
  → Nilai CPL mahasiswa
  → Capaian kelas/angkatan/kurikulum
  → Evaluasi dan tindak lanjut CQI
```

RPS OBE berada di **lapisan tengah**. RPS menerjemahkan CPL yang ditetapkan
program studi menjadi CPMK, aktivitas pembelajaran, asesmen, dan rubrik yang
dapat menghasilkan nilai. Dashboard tidak menciptakan nilai baru; dashboard
mengagregasikan hasil penilaian yang sudah sah dan menunjukkan gap untuk
ditindaklanjuti.

### 1.1 Tujuan utama

1. Menjamin setiap nilai CPL mempunyai asal yang jelas.
2. Menyamakan rumus pengukuran antar dosen dan mata kuliah.
3. Menampilkan nilai CPL mahasiswa secara individual.
4. Menampilkan pola capaian per kelas, angkatan, periode, dan kurikulum.
5. Membedakan **nilai CPL**, **persentase mahasiswa lulus CPL**, dan
   **cakupan pengukuran**.
6. Menghindari mahasiswa atau mata kuliah dihitung ganda.
7. Menjadi dasar evaluasi kurikulum dan CQI, bukan hanya tampilan grafik.

### 1.2 Masalah yang ingin diselesaikan

- Nilai akhir MK ada, tetapi kontribusinya terhadap CPL belum mudah dijelaskan.
- Satu CPL dapat didukung banyak MK dengan bobot berbeda.
- Satu MK dapat memiliki banyak CPMK dan komponen asesmen.
- MK yang belum/tidak diambil sering salah dianggap bernilai nol.
- Mahasiswa yang muncul pada beberapa MK berisiko dihitung berkali-kali.
- Perbandingan periode dapat salah jika data semester tercampur.
- Angka dashboard sulit dipercaya jika tidak dapat ditelusuri ke sumbernya.
- Hasil pengukuran belum otomatis menjadi proses evaluasi dan tindak lanjut.

---

## 2. Prinsip bisnis

| ID | Prinsip | Penjelasan |
|---|---|---|
| PB-01 | CPL dimiliki program studi | Rumusan CPL ditetapkan pada versi kurikulum, bukan dibuat bebas oleh setiap dosen. |
| PB-02 | RPS menerjemahkan CPL | Dosen menyusun CPMK dan asesmen untuk mengukur CPL yang sudah ditetapkan. |
| PB-03 | Nilai harus punya jejak | Angka CPL harus dapat ditelusuri ke MK, CPMK, asesmen, rubrik, dan nilai mahasiswa. |
| PB-04 | Kontribusi dijumlahkan | Setelah bobot dinormalisasi, kontribusi MK/CPMK di-**SUM**, tidak dibagi lagi dengan jumlah MK atau CPMK. |
| PB-05 | Tidak diambil bukan nol | MK yang tidak diambil tidak boleh menurunkan nilai CPL mahasiswa. Ia memengaruhi coverage, bukan diberi nilai nol. |
| PB-06 | Mahasiswa unik | Agregasi angkatan memakai satu hasil per mahasiswa × CPL dalam konteks yang dipilih. |
| PB-07 | Hanya nilai sah | Nilai Draft atau belum dirilis tidak masuk perhitungan resmi. |
| PB-08 | Hasil adalah snapshot | Hasil resmi disimpan sebagai keadaan pada saat dihitung; perubahan berikutnya membuat versi/perhitungan baru. |
| PB-09 | Target tidak sama dengan nilai | Nilai CPL individu, ambang lulus individu, dan target persentase cohort adalah tiga hal berbeda. |
| PB-10 | AI hanya membantu | Saran AI tidak boleh otomatis mengubah RPS, mapping, nilai, atau keputusan kelulusan. |

---

## 3. Aktor dan tanggung jawab

| Aktor | Tanggung jawab bisnis | Keputusan yang dibuat |
|---|---|---|
| Kaprodi | Menetapkan kurikulum, CPL, hubungan CPL–MK, target program | Kurikulum aktif, bobot MK terhadap CPL, target capaian |
| GPM | Memeriksa konsistensi OBE dan memantau mutu | RPS layak diverifikasi, hasil perlu CQI atau tidak |
| Dosen Pengampu | Menyusun RPS, CPMK, asesmen, rubrik, dan memberi nilai | Desain pembelajaran dan nilai pada kelas yang diampu |
| Dosen Wali | Memantau capaian mahasiswa bimbingan | Saran akademik dan perhatian pada CPL rendah |
| Mahasiswa | Mengikuti pembelajaran dan melihat hasil pribadi | Tidak membuat keputusan agregat |
| Admin Akademik | Menjaga master data, kelas, peserta, periode | Kelengkapan dan konsistensi administrasi |
| Pimpinan/Reviewer | Membaca ringkasan dan bukti evaluasi | Arah perbaikan program dan pengesahan tindak lanjut |

### 3.1 Pemisahan peran

- Penyusun RPS tidak boleh menjadi satu-satunya pihak yang mengesahkan RPS.
- Pemberi nilai bertanggung jawab atas nilai kelasnya; pengelola program tidak
  boleh diam-diam mengubah nilai sumber.
- Penutup CQI harus berbeda atau mempunyai fungsi verifikasi yang sah terhadap
  pelaksana tindak lanjut.
- Mahasiswa hanya melihat hasil dirinya sendiri.

---

## 4. Objek bisnis dan arti datanya

### 4.1 Kurikulum dan angkatan

| Objek | Arti bisnis | Pemilik utama |
|---|---|---|
| Program Studi | Unit yang memiliki kurikulum dan CPL | Kaprodi |
| Kurikulum | Versi aturan akademik untuk kelompok angkatan | Kaprodi |
| Angkatan | Kelompok mahasiswa berdasarkan tahun masuk dan kurikulum | Admin/Kaprodi |
| Periode | Semester akademik saat kelas diselenggarakan | Admin Akademik |
| Mata Kuliah | Unit pembelajaran yang mendukung satu atau lebih CPL | Kaprodi |
| Kelas | Penyelenggaraan MK pada angkatan dan periode tertentu | Admin/Dosen |

Satu angkatan harus mengikuti satu versi kurikulum yang jelas. Analisis antar
angkatan yang berbeda kurikulum tidak boleh menyamakan kode CPL hanya karena
namanya sama; versi dan rumusannya harus diperhatikan.

### 4.2 Profil Lulusan dan CPL

| Objek | Arti bisnis |
|---|---|
| Profil Lulusan (PL) | Gambaran peran/karakter lulusan yang ingin dihasilkan |
| CPL | Kemampuan lulusan yang harus dapat dibuktikan melalui pembelajaran |
| Mapping PL–CPL | Alasan CPL tertentu mendukung profil lulusan tertentu |

CPL memiliki kode, pernyataan, versi, status, dan target. CPL tidak langsung
menerima nilai; CPL diukur melalui MK dan CPMK yang dipetakan kepadanya.

### 4.3 MK, CPMK/RC, dan Sub-CPMK

| Objek | Arti bisnis |
|---|---|
| Mapping MK–CPL | Menyatakan MK berkontribusi pada CPL dan berapa bobot mentahnya |
| CPMK | Kemampuan yang harus dicapai mahasiswa setelah menyelesaikan MK |
| RC | CPMK yang dipakai dalam konteks RPS untuk membentuk jalur penilaian ke CPL |
| Sub-CPMK | Target pembelajaran yang lebih kecil dan ditempatkan pada pertemuan |
| Level Bloom | Tingkat proses kognitif/afektif/psikomotor yang dituntut |

Bobot mentah MK tidak harus berjumlah 100. Contoh dua MK masing-masing berbobot
70 menghasilkan total 140. Sistem menormalisasikan faktor kedua MK menjadi
50% dan 50%. Angka 140 adalah **total bobot mentah**, bukan nilai maksimum CPL.

### 4.4 Asesmen, rubrik, dan nilai

| Objek | Arti bisnis |
|---|---|
| Asesmen | Tugas, kuis, UTS, UAS, proyek, atau aktivitas yang mengukur CPMK |
| Bobot asesmen | Porsi asesmen dalam pengukuran CPMK/MK |
| Rubrik | Kriteria dan level kualitas untuk memberi skor secara konsisten |
| Nilai mentah | Skor mahasiswa pada asesmen sebelum normalisasi |
| Nilai Released | Nilai yang sudah sah dan boleh masuk perhitungan |

Asesmen boleh mengukur lebih dari satu CPMK jika bobot keterkaitannya jelas.
RPS tidak boleh disahkan jika ada CPMK yang tidak mempunyai alat ukur yang
memadai atau total bobot melanggar kebijakan prodi.

### 4.5 Poin, paket, nilai CPL, dan coverage

| Istilah | Arti |
|---|---|
| POIN | Kontribusi nilai MK terhadap CPL dalam satuan bobot paket |
| PAKET | Total bobot MK yang benar-benar diambil/terukur oleh mahasiswa |
| MINIMAL | Poin minimal agar mahasiswa memenuhi ambang pada paketnya |
| Nilai CPL | Nilai normalisasi 0–100 dari POIN terhadap PAKET terukur |
| Coverage | Seberapa besar bobot CPL yang sudah terukur dibanding mapping penuh |
| Attainment | Apakah nilai CPL mahasiswa mencapai ambang individu |
| Capaian Cohort | Persentase mahasiswa valid yang mencapai ambang CPL |

Nilai CPL 80 dengan coverage 40% tidak mempunyai arti yang sama dengan nilai
CPL 80 dengan coverage 100%. Karena itu nilai dan coverage harus ditampilkan
bersama.

---

## 5. Proses bisnis end-to-end

### 5.1 Tahap A — Menetapkan kurikulum dan CPL

1. Kaprodi membuat atau memilih versi kurikulum.
2. Kaprodi menetapkan Profil Lulusan.
3. Kaprodi merumuskan CPL dan menghubungkannya dengan Profil Lulusan.
4. Kaprodi menetapkan daftar MK dan semester rekomendasi.
5. Kaprodi memetakan MK ke CPL beserta bobot mentah dan alasan akademiknya.
6. GPM memeriksa apakah seluruh CPL mempunyai MK pengukur yang cukup.
7. Kurikulum disahkan dan ditautkan ke angkatan.

**Keluaran:** versi kurikulum, daftar CPL, peta CPL–MK, bobot, target, dan
angkatan pengguna kurikulum.

### 5.2 Tahap B — Menyusun RPS OBE

1. Dosen membuka kelas dan MK yang ditugaskan.
2. Dosen memilih CPL yang memang dipetakan ke MK tersebut.
3. Dosen merumuskan CPMK dengan kata kerja yang dapat diukur dan level Bloom.
4. Dosen memetakan CPMK ke CPL berikut bobot kontribusinya.
5. Dosen memecah CPMK menjadi Sub-CPMK bila diperlukan.
6. Dosen menyusun pertemuan, materi, metode, dan aktivitas belajar.
7. Dosen menyusun asesmen dan rubrik untuk setiap CPMK.
8. Sistem/GPM memeriksa kelengkapan dan konsistensi.
9. Dosen submit; GPM/Kaprodi memverifikasi atau mengembalikan untuk revisi.

**Keluaran:** RPS terverifikasi yang menjadi dasar sah pengukuran kelas.

### 5.3 Tahap C — Melaksanakan asesmen dan merilis nilai

1. Dosen menjalankan pembelajaran dan asesmen sesuai RPS.
2. Dosen memasukkan nilai mentah dan rubrik.
3. Sistem menormalisasikan skor terhadap skor maksimum asesmen.
4. Dosen memeriksa attempt terakhir dan kelengkapan rubrik.
5. Nilai yang benar diubah menjadi Released.
6. Nilai Draft, belum lengkap, atau tidak sah dikeluarkan dari perhitungan.

**Keluaran:** nilai Released yang siap dihitung.

### 5.4 Tahap D — Menghitung CPMK, MK, dan CPL mahasiswa

1. Sistem mengambil RPS Verified dan nilai Released.
2. Nilai asesmen dikonversi menjadi nilai CPMK sesuai bobot.
3. Kontribusi CPMK terhadap CPL dijumlahkan menjadi nilai CPL dari MK.
4. Bobot mentah setiap MK dinormalisasi terhadap total bobot MK yang terukur.
5. Kontribusi semua MK dijumlahkan menjadi nilai CPL mahasiswa.
6. Nilai dibandingkan dengan ambang individu.
7. Coverage dihitung terpisah.
8. Hasil disimpan sebagai snapshot dengan jejak sumber.

**Keluaran:** nilai CPL mahasiswa, status tercapai/tidak, coverage, dan rincian
kontribusi.

### 5.5 Tahap E — Agregasi kelas, angkatan, dan kurikulum

1. Sistem memilih satu hasil valid per mahasiswa × CPL.
2. Mahasiswa di bawah ambang diberi status belum tercapai.
3. Sistem menghitung jumlah mahasiswa valid dan jumlah yang mencapai ambang.
4. Sistem menghitung persentase capaian cohort.
5. Hasil dibandingkan dengan target cohort.
6. Dashboard menampilkan radar, gap, coverage, dan observasi.

**Keluaran:** capaian CPL kelas/angkatan/kurikulum yang dapat dibandingkan
berdasarkan konteks filter.

### 5.6 Tahap F — Evaluasi dan CQI

1. Kaprodi/GPM membuka CPL yang belum mencapai target.
2. Pengguna menelusuri MK, CPMK, asesmen, kelas, atau kelompok mahasiswa yang
   berkontribusi pada gap.
3. GPM mencatat finding dan root cause.
4. PIC, tindakan, target, bukti yang diharapkan, dan tenggat ditetapkan.
5. PIC melaksanakan tindakan dan mengunggah bukti.
6. Pada periode berikutnya, capaian diukur ulang.
7. Verifier menilai efektivitas tindakan.
8. CQI ditutup jika bukti lengkap dan tindak lanjut efektif.

**Keluaran:** siklus perbaikan yang dapat diaudit, bukan hanya daftar CPL merah.

---

## 6. Aturan perhitungan bisnis

### 6.1 Dari nilai asesmen ke CPMK

Nilai asesmen dinormalisasi ke skala 0–100:

```text
Nilai Asesmen Normal = Skor Mentah ÷ Skor Maksimum × 100
```

Jika satu CPMK diukur oleh beberapa asesmen:

```text
Nilai CPMK = SUM(Nilai Asesmen Normal × Faktor Asesmen ke CPMK)
```

Faktor asesmen untuk CPMK harus membentuk porsi pengukuran yang sah sesuai
kebijakan. Nilai Draft atau asesmen belum Published tidak masuk hasil resmi.

### 6.2 Dari CPMK/RC ke CPL dalam satu MK

Jika satu MK mempunyai beberapa CPMK yang mendukung CPL yang sama:

```text
Nilai CPL dari MK = SUM(Nilai CPMK × Faktor CPMK ke CPL)
```

Setelah faktor CPMK dibentuk, hasilnya langsung dijumlahkan. Hasil **tidak
dibagi lagi dengan jumlah CPMK**.

Contoh:

| CPMK | Nilai | Faktor ke CPL-01 | Kontribusi |
|---|---:|---:|---:|
| CPMK-1 | 80 | 70% | 56 |
| CPMK-2 | 60 | 30% | 18 |
| **Nilai CPL-01 dari MK** |  |  | **74** |

### 6.3 Dari beberapa MK ke satu CPL mahasiswa

Satu CPL dapat diukur oleh banyak MK. Bobot mentah MK dinormalisasi:

```text
Faktor MK = Bobot Mentah MK ÷ Total Bobot Mentah MK yang terukur

Nilai CPL Mahasiswa = SUM(Nilai CPL dari MK × Faktor MK)
```

Istilah “SUM” penting: sesudah faktor MK dinormalisasi, kontribusi setiap MK
dijumlahkan. Jangan membagi hasil akhir dengan jumlah MK.

#### Contoh bobot mentah 70 + 70 = 140

| MK | Nilai CPL dari MK | Bobot mentah | Faktor | Kontribusi |
|---|---:|---:|---:|---:|
| MK-A | 80 | 70 | 70/140 = 50% | 40 |
| MK-B | 60 | 70 | 70/140 = 50% | 30 |
| **Nilai CPL mahasiswa** |  | **140** | **100%** | **70** |

Angka 140 hanya penyebut normalisasi bobot. Skala nilai CPL tetap 0–100.

### 6.4 Rumus workbook historis: POIN dan PAKET

Workbook historis tidak selalu mempunyai rincian CPMK/assessment. Karena itu
pengukuran menggunakan nilai akhir MK dan bobot raw MK–CPL:

```text
POIN per MK = Nilai Akhir MK ÷ 100 × Bobot Raw MK

PAKET DIAMBIL = SUM(Bobot Raw MK yang benar-benar mempunyai nilai)

TOTAL POIN = SUM(POIN per MK)

NILAI CPL = TOTAL POIN ÷ PAKET DIAMBIL × 100

MINIMAL = Ambang Individu ÷ 100 × PAKET DIAMBIL
```

#### Contoh paket berbeda antar mahasiswa

Mahasiswa A mengambil tiga MK dengan paket total 15 dan memperoleh poin 10,11:

```text
Nilai CPL A = 10,11 ÷ 15 × 100 = 67,40
Minimal A   = 60% × 15 = 9,00
Status A    = Lulus, karena 10,11 ≥ 9,00
```

Mahasiswa B mengambil paket total 18 dan memperoleh poin 12,14:

```text
Nilai CPL B = 12,14 ÷ 18 × 100 = 67,44
Minimal B   = 60% × 18 = 10,80
Status B    = Lulus, karena 12,14 ≥ 10,80
```

Paket memang dapat berbeda karena MK pilihan, pengulangan, atau data yang belum
keluar. Karena itu status tidak boleh membandingkan semua mahasiswa dengan satu
paket global.

### 6.5 MK tidak diambil atau nilai belum tersedia

```text
MK tidak diambil       → kosong/dash; tidak masuk POIN atau PAKET
MK diambil, belum nilai → belum valid; tidak dipaksa nol
MK diambil, nilai 0 sah → masuk sebagai nilai nol
```

Perbedaan tiga kondisi tersebut wajib dipertahankan. Hanya kondisi ketiga yang
benar-benar bernilai nol.

### 6.6 Coverage pengukuran

```text
Coverage = Bobot MK yang sudah terukur ÷ Bobot penuh mapping CPL × 100
```

Coverage menjawab “seberapa lengkap CPL ini sudah diukur?”, bukan “berapa nilai
mahasiswa?”. Contoh:

- Nilai CPL 80, coverage 100%: semua bobot sudah terukur.
- Nilai CPL 80, coverage 40%: performa pada bagian yang sudah diukur baik,
  tetapi kesimpulan CPL masih sementara.

### 6.7 Ambang individu dan target cohort

| Ukuran | Pertanyaan yang dijawab | Contoh |
|---|---|---:|
| Nilai CPL individu | Seberapa tinggi nilai mahasiswa? | 72/100 |
| Ambang individu | Minimal nilai agar mahasiswa tercapai | 60/100 |
| Attainment individu | Apakah mahasiswa melewati ambang? | Ya |
| Persentase capaian cohort | Berapa persen mahasiswa valid yang tercapai? | 80% |
| Target cohort | Minimal persentase cohort yang diharapkan | 75% |

```text
Persentase Capaian Cohort =
  Jumlah Mahasiswa Unik yang Tercapai
  ─────────────────────────────────── × 100
  Jumlah Mahasiswa Unik yang Valid
```

Target cohort diterapkan ke persentase capaian cohort, bukan ke rata-rata nilai
MK atau total poin mentah.

### 6.8 Rata-rata nilai cohort

Jika program juga ingin menampilkan rata-rata nilai CPL, ukuran ini harus
ditulis terpisah:

```text
Nilai CPL Cohort =
  SUM(Total Poin seluruh mahasiswa valid)
  ────────────────────────────────────── × 100
  SUM(Paket terukur seluruh mahasiswa valid)
```

Jangan merata-ratakan persentase kelas jika ukuran kelas berbeda. Agregasi
harus dilakukan dari pembilang dan penyebut dasarnya.

### 6.9 Mata kuliah ulang

Untuk analisis kumulatif, MK dengan kode yang sama dan diambil ulang hanya
dihitung satu kali. Baseline bisnis sistem menggunakan offering/nilai sah
terbaru. Kebijakan ini harus disahkan prodi; bila prodi memilih nilai tertinggi
atau attempt pertama, kebijakan dan laporan harus diubah secara eksplisit.

---

## 7. Aturan filter dan agregasi dashboard

### 7.1 Sumber data

Pengguna memilih satu sumber pada satu waktu:

- **Sumber official:** hasil dari RPS, asesmen, nilai Released, dan perhitungan
  resmi.
- **Sumber historis:** hasil impor workbook yang sudah diverifikasi.

Kedua sumber tidak boleh dicampur dalam satu radar karena kedalaman datanya
berbeda. Sumber official dapat ditelusuri sampai CPMK/assessment, sedangkan
workbook hanya dijamin sampai nilai akhir MK dan mapping MK–CPL.

### 7.2 Arti setiap filter

| Filter | Arti bisnis | Data yang masuk |
|---|---|---|
| Kurikulum | Versi struktur CPL dan MK | Hanya CPL/MK pada versi tersebut |
| Angkatan | Tahun masuk mahasiswa | Hanya mahasiswa cohort itu |
| Periode | Satu semester akademik penyelenggaraan | Hanya kelas pada periode tersebut |
| Semester N | Posisi semester relatif terhadap tahun masuk | Hanya semester N |
| AKM Semester N | Perjalanan mahasiswa sampai semester N | Semester 1 sampai N |
| Kumulatif | Seluruh histori yang tersedia | Semua semester valid sampai saat analisis |
| Mata Kuliah | Kontribusi satu MK | Hanya MK terpilih dan CPL yang disentuhnya |

### 7.3 Kontrak filter waktu

1. Mode **Per periode** tanpa pilihan eksplisit menggunakan periode terbaru.
2. Memilih **Semester** menggantikan pilihan Periode; keduanya tidak boleh
   membentuk irisan tersembunyi.
3. Semester 2 tanpa AKM berarti hanya Semester 2.
4. Semester 2 dengan AKM berarti Semester 1 dan 2.
5. Kumulatif tanpa semester berarti semua histori angkatan.
6. Kumulatif + Semester N berarti Semester 1 sampai N.
7. Dashboard dan Matriks dengan kombinasi filter sama harus membaca subset data
   yang sama.
8. Mengganti sumber data mengosongkan pilihan angkatan/periode/MK lama agar
   konteks sumber sebelumnya tidak terbawa.

### 7.4 Filter yang menghasilkan data kosong

Sistem harus membedakan:

| Kondisi | Pesan bisnis |
|---|---|
| Angkatan belum dipilih | “Pilih angkatan untuk memulai analisis.” |
| Tidak ada kelas sesuai filter | “Tidak ada kelas pada konteks yang dipilih.” |
| Kelas ada, hasil belum dihitung | “Kelas tersedia tetapi belum memiliki hasil resmi.” |
| MK tidak mendukung CPL pada konteks | “Tidak ada mapping/nilai valid untuk kombinasi ini.” |

Sistem tidak boleh mengganti kondisi tersebut dengan nilai 0 karena 0 adalah
hasil akademik yang mempunyai arti berbeda.

---

## 8. Informasi yang harus tampil

### 8.1 Dashboard program studi

- sumber data dan status verifikasinya;
- kurikulum, angkatan, periode/semester, dan MK yang dipilih;
- jumlah kelas dan periode dalam cakupan;
- radar nilai CPL 0–100;
- garis ambang/target;
- coverage per CPL;
- jumlah mahasiswa/observasi valid;
- persentase mahasiswa yang mencapai ambang;
- daftar CPL yang perlu perhatian;
- rincian kontribusi MK; dan
- tautan menuju sumber/traceability dan CQI.

### 8.2 Matriks mahasiswa × CPL × MK

Setiap baris mahasiswa menampilkan:

- NIM dan nama;
- POIN total;
- PAKET yang benar-benar diambil;
- MINIMAL sesuai paket mahasiswa;
- nilai normalisasi 0–100;
- kontribusi tiap MK terhadap CPL;
- dash untuk MK tidak diambil;
- warna/label tidak lulus jika poin di bawah minimal; dan
- filter pencarian, lulus/tidak, semester, akumulasi, dan MK.

### 8.3 Detail mahasiswa

- radar CPL individual;
- nilai dan coverage setiap CPL;
- daftar MK pembentuk CPL;
- faktor/bobot MK;
- rincian CPMK/RC dan asesmen jika sumber official;
- warning untuk data belum lengkap; dan
- konteks periode atau kumulatif yang dipakai.

### 8.4 Laporan evaluasi

Laporan minimum untuk rapat evaluasi:

1. CPL di bawah target per angkatan/periode.
2. MK yang paling berkontribusi pada gap.
3. Coverage CPL yang masih rendah.
4. Jumlah mahasiswa valid dan belum tercapai.
5. Perbandingan sebelum–sesudah tindakan CQI.
6. Daftar tindak lanjut, PIC, tenggat, status, dan evidence.

---

## 9. Aturan RPS dan kelayakan pengukuran

RPS siap dipakai untuk penilaian jika minimal:

1. identitas MK, kelas, periode, dosen, dan versi jelas;
2. CPMK menggunakan pernyataan yang dapat diukur;
3. setiap CPMK terhubung ke CPL yang memang didukung MK;
4. level Bloom sesuai kedalaman MK;
5. pertemuan dan Sub-CPMK mencakup seluruh CPMK;
6. setiap CPMK memiliki asesmen;
7. bobot asesmen dan mapping disetujui;
8. rubrik tersedia untuk asesmen yang membutuhkannya;
9. RPS sudah direview oleh pihak berbeda; dan
10. status RPS Verified sebelum perhitungan resmi.

### 9.1 Peran AI pada RPS

AI dapat memberi alert, misalnya:

- kata kerja CPMK tidak dapat diukur;
- level Bloom tidak konsisten dengan kata kerja;
- CPMK tidak relevan dengan konteks MK atau CPL;
- ada CPL yang dipetakan tetapi tidak mempunyai asesmen;
- bobot atau coverage tampak tidak wajar; dan
- rumusan terlalu umum, duplikat, atau ambigu.

AI hanya memberi alasan dan rekomendasi. Dosen/GPM tetap memutuskan menerima,
mengedit, atau menolak saran.

---

## 10. Aturan validitas dan pengecualian

| Kondisi | Keputusan bisnis |
|---|---|
| Nilai masih Draft | Tidak masuk hasil resmi |
| Attempt terbaru Draft | Hasil mahasiswa untuk jalur itu belum valid |
| RPS belum Verified | Kelas tidak boleh dihitung resmi |
| Bobot asesmen kosong/nol | Pengukuran ditolak dan harus diperbaiki |
| Tidak ada mahasiswa valid | Tidak membuat hasil 0%; proses ditolak |
| MK tidak diambil | Tidak masuk paket; ditampilkan dash |
| Nilai sah benar-benar 0 | Masuk perhitungan sebagai 0 |
| Mapping berubah | Hasil lama tetap; lakukan snapshot/perhitungan baru |
| Kelas ada tetapi belum dihitung | Empty state “belum ada hasil resmi” |
| CPL beda versi kurikulum | Tidak digabung tanpa aturan penyetaraan |
| MK diulang | Baseline memakai offering sah terbaru |

---

## 11. Kebutuhan audit dan tata kelola

Setiap angka resmi harus dapat menjawab:

1. nilai berasal dari mahasiswa, kelas, MK, dan periode mana;
2. RPS dan mapping versi berapa yang dipakai;
3. asesmen dan nilai apa yang menjadi sumber;
4. siapa yang memberi dan merilis nilai;
5. formula, ambang, dan target apa yang berlaku;
6. kapan hasil dihitung;
7. data mana yang tidak masuk dan alasannya; dan
8. tindakan CQI apa yang dibuat dari hasil tersebut.

Perubahan data master tidak boleh secara diam-diam mengubah laporan historis.
Jika kebijakan atau mapping berubah, laporan harus menyebut versi/konteksnya.

---

## 12. Lingkup implementasi bertahap

### 12.1 Sudah menjadi baseline MVP

- master struktur akademik dan OBE;
- sumber official dan impor workbook yang terpisah;
- nilai CPL mahasiswa dan agregat;
- radar, matriks, filter periode/semester/AKM/kumulatif/MK;
- aturan MK tidak diambil bukan nol;
- traceability hasil official;
- daftar/detail kelas dan mahasiswa;
- CQI, evidence, audit, dan ekspor dasar; dan
- model data untuk histori saran AI.

### 12.2 Fase berikutnya

- workflow RPS khusus dosen–GPM yang lebih lengkap;
- komentar revisi dan notifikasi;
- integrasi live dengan data akademik OBELIKS/Siakad;
- pengelolaan evidence/upload yang lebih lengkap;
- QA AI langsung pada CPMK/RPS;
- dashboard perbandingan lintas angkatan/kurikulum yang disepakati; dan
- orkestrasi penghitungan besar secara asynchronous bila volume meningkat.

---

## 13. Kriteria penerimaan bisnis

Sistem diterima dari sisi bisnis apabila:

1. Kaprodi menyetujui struktur Kurikulum → CPL → MK.
2. GPM menyetujui struktur MK → CPMK → asesmen.
3. Contoh perhitungan manual dan hasil sistem sama.
4. Kontribusi setelah pembobotan di-SUM tanpa pembagian tambahan.
5. Paket dihitung per mahasiswa berdasarkan MK yang diambil.
6. MK tidak diambil tidak menjadi nol.
7. Nilai CPL, coverage, dan persentase capaian cohort ditampilkan sebagai metrik
   berbeda.
8. Dashboard dan matriks konsisten pada filter yang sama.
9. Mahasiswa dihitung unik dalam agregasi CPL.
10. Setiap hasil dapat ditelusuri ke sumber yang tersedia.
11. Pengguna hanya melihat data sesuai perannya.
12. Gap mempunyai jalur tindak lanjut CQI.

---

## 14. Keputusan yang harus disahkan dosen/Kaprodi

| No | Keputusan | Baseline saat ini |
|---:|---|---|
| 1 | Ambang individu CPL | 60/100 untuk workbook aktif; dapat berbeda per policy |
| 2 | Target capaian cohort | Ditentukan oleh kebijakan, terpisah dari ambang individu |
| 3 | Aturan MK ulang | Offering/nilai sah terbaru |
| 4 | MK tidak diambil | Tidak masuk paket dan tidak dianggap nol |
| 5 | CPL lintas versi kurikulum | Tidak digabung otomatis |
| 6 | Definisi mahasiswa valid | Memiliki sumber nilai sah pada CPL dan konteks terpilih |
| 7 | Bobot MK terhadap CPL | Ditetapkan Kaprodi dan dinormalisasi saat dihitung |
| 8 | Bobot CPMK terhadap CPL | Disusun dosen, diverifikasi GPM/Kaprodi |
| 9 | Approval RPS | Maker dan verifier berbeda |
| 10 | AI | Rekomendasi/QA saja, selalu human-in-the-loop |

Keputusan pada tabel ini harus disepakati sebelum hasil dashboard dipakai untuk
rapat evaluasi atau laporan akreditasi.
