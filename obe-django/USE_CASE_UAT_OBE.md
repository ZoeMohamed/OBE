# Use Case dan UAT Bisnis — Sistem Penilaian CPL OBE

## Panduan pengujian bersama dosen, GPM, Kaprodi, dan pengguna akademik

**Versi:** 2.0 — Business First  
**Tanggal:** 1 Oktober 2026  
**Tujuan:** memastikan alur dan hasil sistem sesuai proses akademik, bukan
sekadar memastikan halaman dapat dibuka.

> UAT dilakukan dengan bahasa bisnis: pengguna, keputusan, data yang dipakai,
> hasil yang diharapkan, dan bukti. Detail teknis aplikasi bukan syarat tester.

---

## 1. Cara memakai dokumen ini

1. Pemilik proses membaca tujuan dan aturan pada setiap use case.
2. Tester menyiapkan data dan aktor yang disebutkan.
3. Tester menjalankan langkah uji dengan urutan yang sama.
4. Tester mencatat **hasil aktual**, screenshot bila perlu, dan status.
5. Jika hasil berbeda, catat angka dan konteks lengkap; jangan hanya menulis
   “salah”.
6. Dosen/GPM memutuskan apakah perbedaan itu defect, aturan yang belum
   disepakati, atau perubahan kebutuhan.

### Status

| Status | Arti |
|---|---|
| Not Run | Belum diuji |
| Pass | Hasil sesuai harapan |
| Fail | Hasil tidak sesuai kebutuhan |
| Blocked | Tidak dapat diuji karena data/akun/proses belum tersedia |
| Deferred | Sengaja dipindahkan ke fase berikutnya |
| Waived | Diterima pemilik proses dengan alasan tertulis |

### Prioritas

- **Critical:** salah angka, salah penyebut, data bocor, atau keputusan tidak sah.
- **High:** alur utama tidak dapat digunakan atau konteks filter salah.
- **Medium:** hasil benar tetapi penjelasan/label membingungkan.
- **Low:** masalah tampilan tanpa dampak keputusan.

---

## 2. Data dan peran uji

### 2.1 Peran bisnis

| Kode | Peran | Fokus pengujian |
|---|---|---|
| A1 | Admin Akademik | Kelengkapan master, kelas, periode, dan peserta |
| A2 | Kaprodi | Kurikulum, CPL, mapping MK, target, dan dashboard program |
| A3 | GPM | Review RPS, validitas pengukuran, gap, dan CQI |
| A4 | Dosen Pengampu | RPS, CPMK, asesmen, rubrik, dan nilai kelas |
| A5 | Dosen Wali | Detail capaian mahasiswa bimbingan |
| A6 | Mahasiswa | Hasil dan rincian capaian pribadi |
| A7 | Reviewer/Pimpinan | Ringkasan dan bukti evaluasi |

### 2.2 Data minimum

Tester perlu menyiapkan atau memilih:

- satu versi kurikulum;
- minimal tiga CPL;
- minimal tiga MK yang memetakan ke CPL;
- satu angkatan dan dua periode;
- satu RPS dengan beberapa CPMK/RC;
- asesmen dengan bobot dan rubrik;
- mahasiswa yang mengambil paket MK berbeda;
- satu mahasiswa yang tidak mengambil salah satu MK;
- nilai di atas dan di bawah ambang;
- satu nilai Draft dan satu nilai Released;
- satu kelas yang belum dihitung; dan
- satu gap yang dapat dijadikan CQI.

### 2.3 Angka pembanding yang digunakan

| Kasus | Data |
|---|---|
| Bobot MK ganda | MK-A 70, MK-B 70, total 140 |
| Nilai MK ganda | MK-A 80, MK-B 60 |
| Hasil CPL contoh | 80×50% + 60×50% = 70 |
| Threshold individu | 60/100 untuk dataset workbook aktif |
| Paket mahasiswa A | 15 dengan poin 10,11 → nilai 67,40; minimal 9,00 |
| Paket mahasiswa B | 18 dengan poin 12,14 → nilai 67,44; minimal 10,80 |
| Agregasi cohort | 120 tercapai dari 150 valid → 80% |

---

## 3. Use case bisnis

### UC-01 — Menetapkan versi kurikulum

| Bagian | Isi |
|---|---|
| Aktor utama | Kaprodi |
| Tujuan | Menetapkan struktur akademik yang menjadi dasar analisis |
| Prasyarat | Program studi dan data master tersedia |
| Langkah | Buat/pilih versi kurikulum → isi status dan periode berlaku → hubungkan angkatan → tetapkan daftar MK dan semester |
| Hasil | Semua kelas angkatan dapat dikaitkan ke satu versi kurikulum |
| Kegagalan | Angkatan tanpa kurikulum tidak boleh dipakai untuk laporan resmi |
| Bukti | Versi, status, angkatan, daftar MK, tanggal pengesahan |

### UC-02 — Menetapkan Profil Lulusan dan CPL

| Bagian | Isi |
|---|---|
| Aktor utama | Kaprodi; reviewer GPM |
| Tujuan | Menetapkan kemampuan lulusan yang harus diukur |
| Langkah | Tulis Profil Lulusan → rumuskan CPL → beri kode/pernyataan → hubungkan CPL ke Profil Lulusan → tetapkan target |
| Hasil | CPL jelas, tidak duplikat, mempunyai pemilik dan versi |
| Aturan | Dosen tidak membuat CPL baru hanya untuk menyesuaikan satu asesmen |
| Bukti | Daftar CPL, hubungan PL–CPL, target dan alasan |

### UC-03 — Memetakan MK ke CPL

| Bagian | Isi |
|---|---|
| Aktor utama | Kaprodi; reviewer GPM |
| Tujuan | Menentukan MK mana yang mengukur CPL dan seberapa besar kontribusinya |
| Langkah | Pilih MK → pilih CPL → masukkan bobot raw → tulis alasan akademik → review coverage |
| Hasil | Setiap CPL mempunyai peta MK yang dapat dijelaskan |
| Contoh | MK-A 70 + MK-B 70 = total raw 140; faktor masing-masing 50% |
| Kegagalan | Mapping bobot nol, CPL tidak sesuai kurikulum, atau mapping tanpa alasan |

### UC-04 — Menyusun RPS OBE

| Bagian | Isi |
|---|---|
| Aktor utama | Dosen Pengampu |
| Reviewer | GPM/Kaprodi |
| Tujuan | Menerjemahkan CPL menjadi pembelajaran yang dapat dinilai |
| Langkah | Pilih CPL yang didukung MK → rumuskan CPMK → tentukan level Bloom → buat Sub-CPMK → susun 16 pertemuan → siapkan materi/metode → mapping CPMK ke CPL |
| Hasil | RPS menjelaskan apa yang diajarkan, dilatih, dan diukur |
| Kegagalan | CPMK tidak terukur, tidak ada asesmen, atau CPMK tidak terkait CPL |

### UC-05 — Merancang asesmen dan rubrik

| Bagian | Isi |
|---|---|
| Aktor utama | Dosen Pengampu |
| Reviewer | GPM |
| Tujuan | Memastikan setiap CPMK memiliki bukti pencapaian |
| Langkah | Buat asesmen → pilih CPMK/Sub-CPMK → tentukan bobot dan skor maksimum → buat rubrik → periksa total bobot |
| Hasil | Dosen dapat menjelaskan nilai berasal dari tugas/ujian/proyek apa |
| Aturan | Asesmen yang belum siap atau belum dipublikasikan tidak boleh dipakai sebagai sumber hasil resmi |

### UC-06 — Submit dan review RPS

| Bagian | Isi |
|---|---|
| Aktor utama | Dosen Pengampu; GPM/Kaprodi |
| Tujuan | Menjamin RPS direview sebelum menjadi dasar perhitungan |
| Langkah | Dosen submit → reviewer membaca → reviewer approve/verified atau mengembalikan revisi → dosen memperbaiki → review ulang |
| Hasil | RPS berstatus Verified dan dapat dipakai menghitung |
| Aturan | Penyusun dan verifier bukan orang yang sama |
| Bukti | Status, komentar/revisi, nama verifier, waktu keputusan |

### UC-07 — Melaksanakan asesmen dan merilis nilai

| Bagian | Isi |
|---|---|
| Aktor utama | Dosen Pengampu |
| Tujuan | Menghasilkan nilai sah yang dapat dipakai sistem |
| Langkah | Masukkan skor → terapkan rubrik → periksa attempt → perbaiki bila perlu → rilis nilai |
| Hasil | Nilai Released dan dapat ditelusuri ke asesmen |
| Aturan | Nilai Draft, nilai tidak lengkap, atau attempt terakhir yang Draft tidak masuk pengukuran resmi |

### UC-08 — Menghitung nilai CPL mahasiswa

| Bagian | Isi |
|---|---|
| Aktor utama | Dosen/GPM/Kaprodi sesuai kewenangan |
| Tujuan | Menghasilkan nilai CPL individual yang konsisten |
| Langkah | Pilih kelas → jalankan pengukuran → sistem membaca RPS Verified + nilai Released → hitung CPMK → hitung MK → hitung CPL → simpan hasil |
| Hasil | Nilai CPL, status tercapai, coverage, dan rincian kontribusi |
| Aturan | Tidak ada mahasiswa valid bukan berarti 0%; proses harus memberi peringatan |

### UC-09 — Membaca detail CPL mahasiswa

| Bagian | Isi |
|---|---|
| Aktor utama | Mahasiswa, Dosen Wali, Dosen, GPM |
| Tujuan | Menjelaskan mengapa nilai CPL seseorang menjadi angka tertentu |
| Langkah | Pilih mahasiswa → pilih CPL → lihat MK → lihat CPMK/RC → lihat asesmen/nilai bila tersedia |
| Hasil | Pengguna melihat SUM kontribusi dan faktor bobotnya |
| Aturan | Mahasiswa hanya boleh melihat dirinya sendiri |

### UC-10 — Membaca dashboard angkatan

| Bagian | Isi |
|---|---|
| Aktor utama | Kaprodi/GPM/Pimpinan |
| Tujuan | Menilai pola capaian program studi |
| Langkah | Pilih sumber → angkatan → kurikulum → periode/semester/AKM/kumulatif → baca radar, coverage, attainment, dan detail MK |
| Hasil | Program mengetahui CPL kuat, CPL rendah, dan cakupan datanya |

### UC-11 — Membaca matriks POIN dan PAKET

| Bagian | Isi |
|---|---|
| Aktor utama | Kaprodi/GPM/Dosen |
| Tujuan | Melihat mahasiswa mana yang berada di bawah ambang berdasarkan MK yang diambil |
| Langkah | Pilih konteks → baca POIN → baca PAKET → baca MINIMAL → baca NILAI/100 → filter status |
| Hasil | MK yang tidak diambil tampil dash; baris di bawah minimal ditandai merah |
| Aturan | PAKET dihitung per mahasiswa, bukan satu paket global untuk semua mahasiswa |

### UC-12 — Menelusuri gap CPL

| Bagian | Isi |
|---|---|
| Aktor utama | GPM/Kaprodi |
| Tujuan | Mengetahui sumber masalah di balik CPL rendah |
| Langkah | Pilih CPL merah → lihat angkatan/kelas → lihat MK penyumbang → lihat CPMK/asesmen → pilih kelompok mahasiswa yang perlu perhatian |
| Hasil | Gap mempunyai lokasi dan dugaan penyebab, bukan hanya warna merah |

### UC-13 — Membuat dan menjalankan CQI

| Bagian | Isi |
|---|---|
| Aktor utama | GPM sebagai pemilik mutu; PIC tindakan |
| Tujuan | Mengubah temuan capaian menjadi perbaikan |
| Langkah | Catat finding → tulis root cause → tentukan action/PIC/tenggat → laksanakan → lampirkan evidence → ukur ulang → verifikasi efektivitas → tutup |
| Hasil | Ada riwayat sebelum–sesudah dan bukti tindakan |
| Aturan | CQI tidak boleh ditutup hanya karena statusnya diubah; evidence dan verifikasi harus ada |

### UC-14 — Membandingkan periode, semester, dan kumulatif

| Bagian | Isi |
|---|---|
| Aktor utama | Kaprodi/GPM |
| Tujuan | Membaca perkembangan tanpa mencampur konteks waktu |
| Langkah | Pilih periode tunggal atau Semester N → opsional AKM → bandingkan dengan kumulatif |
| Hasil | Pengguna dapat membedakan hasil semester, perjalanan sampai semester N, dan seluruh histori |
| Aturan | Semester N tanpa AKM ≠ Semester 1 sampai N; filter Periode tidak boleh diam-diam tetap aktif |

### UC-15 — Memeriksa dataset historis

| Bagian | Isi |
|---|---|
| Aktor utama | Admin/Kaprodi/GPM |
| Tujuan | Menggunakan workbook historis secara bertanggung jawab |
| Langkah | Verifikasi sumber → pastikan angkatan/kurikulum/threshold → pilih dataset → baca radar/matriks → telusuri source row yang tersedia |
| Hasil | Pengguna mengetahui batas lineage: workbook sampai nilai akhir MK, bukan detail CPMK jika memang tidak ada |

### UC-16 — Menggunakan saran AI secara aman

| Bagian | Isi |
|---|---|
| Aktor utama | Dosen/GPM/Kaprodi |
| Tujuan | Mendapatkan QA terhadap rumusan CPMK/RPS |
| Langkah | Kirim konteks CPMK + MK + CPL → baca alert → periksa alasan → edit/terima/tolak → simpan keputusan |
| Hasil | AI membantu menemukan inkonsistensi, bukan menentukan nilai |
| Aturan | Tidak ada perubahan akademik otomatis dan semua keputusan AI ditinjau manusia |

---

## 4. Skenario UAT perhitungan

### UAT-CALC-01 — Satu CPL dan satu MK

| Item | Expected |
|---|---|
| Data | MK-A memetakan CPL-01 dengan bobot 1; nilai MK 80 |
| Langkah | Hitung hasil mahasiswa |
| Hasil | Nilai CPL 80; coverage 100% jika tidak ada mapping lain |
| Prioritas | Critical |

### UAT-CALC-02 — Satu CPL dan dua MK: SUM kontribusi

| Item | Expected |
|---|---|
| Data | MK-A = 80, bobot 70; MK-B = 60, bobot 70 |
| Langkah | Hitung CPL-01 |
| Hasil | Total bobot 140; faktor 50% + 50%; nilai CPL 70; bukan 35 |
| Prioritas | Critical |

### UAT-CALC-03 — Banyak CPMK dalam satu MK

| Item | Expected |
|---|---|
| Data | CPMK-1 = 80×70%; CPMK-2 = 60×30% |
| Hasil | Nilai CPL dari MK = 56 + 18 = 74; tidak dibagi 2 |
| Prioritas | Critical |

### UAT-CALC-04 — Paket mahasiswa berbeda

| Item | Expected |
|---|---|
| Data | Mahasiswa A paket 15/poin 10,11; mahasiswa B paket 18/poin 12,14 |
| Hasil | A = 67,40 dengan minimal 9,00; B = 67,44 dengan minimal 10,80 |
| Prioritas | Critical |

### UAT-CALC-05 — MK tidak diambil

| Item | Expected |
|---|---|
| Data | Mahasiswa hanya mengambil MK-A; MK-B terpetakan tetapi tidak diambil |
| Hasil | MK-B dash; tidak masuk PAKET; tidak menurunkan nilai menjadi setengah |
| Prioritas | Critical |

### UAT-CALC-06 — Nilai nol yang benar-benar sah

| Item | Expected |
|---|---|
| Data | Mahasiswa mengambil MK-A dan mendapat nilai 0 yang sudah Released |
| Hasil | Nilai 0 masuk POIN dan PAKET; berbeda dari MK yang tidak diambil |
| Prioritas | High |

### UAT-CALC-07 — Coverage parsial

| Item | Expected |
|---|---|
| Data | Baru 40% bobot CPL mempunyai hasil valid |
| Hasil | Coverage 40% terlihat; nilai tidak disebut seolah-olah coverage 100% |
| Prioritas | High |

### UAT-CALC-08 — Agregasi mahasiswa unik

| Item | Expected |
|---|---|
| Data | 150 mahasiswa valid dari beberapa MK/kelas; 120 mencapai threshold |
| Hasil | Attainment cohort = 80%; bukan jumlah baris MK atau rata-rata persentase kelas |
| Prioritas | Critical |

### UAT-CALC-09 — MK ulang pada kumulatif

| Item | Expected |
|---|---|
| Data | Kode MK sama muncul pada dua periode |
| Hasil | Baseline memilih offering/nilai sah terbaru satu kali |
| Prioritas | High |

### UAT-CALC-10 — Nilai Draft tidak masuk

| Item | Expected |
|---|---|
| Data | Attempt terbaru Draft, attempt lama Released |
| Hasil | Jalur hasil mahasiswa belum valid; Draft tidak diam-diam dipakai |
| Prioritas | Critical |

---

## 5. Skenario UAT filter dan dashboard

| ID | Prioritas | Langkah uji | Hasil yang diharapkan | Actual | Status |
|---|---:|---|---|---|---|
| UAT-FLT-01 | Critical | Buka dashboard tanpa angkatan | Sistem meminta angkatan dan tidak menampilkan radar nol palsu |  | Not Run |
| UAT-FLT-02 | Critical | Pilih sumber historis + angkatan valid | Hanya data sumber/angkatan itu yang dipakai |  | Not Run |
| UAT-FLT-03 | High | Pilih angkatan di luar sumber | Empty state menjelaskan sumber tidak memuat angkatan |  | Not Run |
| UAT-FLT-04 | Critical | Periode kosong pada mode Per periode | Periode terbaru digunakan |  | Not Run |
| UAT-FLT-05 | Critical | Pilih periode tertentu | Hanya periode tersebut |  | Not Run |
| UAT-FLT-06 | Critical | Pilih Semester 1 | Hanya semester 1; filter periode nonaktif |  | Not Run |
| UAT-FLT-07 | Critical | Pilih Semester 2 tanpa AKM | Hanya semester 2 |  | Not Run |
| UAT-FLT-08 | Critical | Pilih Semester 2 + AKM | Semester 1 dan 2 |  | Not Run |
| UAT-FLT-09 | Critical | Pilih Kumulatif tanpa semester | Semua histori angkatan |  | Not Run |
| UAT-FLT-10 | Critical | Kumulatif + Semester 2 | Sama dengan AKM Semester 2 |  | Not Run |
| UAT-FLT-11 | High | Pilih satu MK | Detail hanya MK tersebut; MK lain tidak bocor |  | Not Run |
| UAT-FLT-12 | High | Query sama di dashboard dan matriks | Cakupan waktu dan subset mahasiswa sama |  | Not Run |
| UAT-FLT-13 | High | Ganti dataset setelah memilih filter | Filter cohort/periode/MK lama dibersihkan |  | Not Run |
| UAT-FLT-14 | Medium | Masukkan semester tidak valid | Sistem tidak error dan parameter diabaikan |  | Not Run |
| UAT-FLT-15 | High | Bandingkan radar dengan matriks | Angka dapat dijelaskan melalui POIN/PAKET/coverage |  | Not Run |

---

## 6. Skenario UAT RPS dan mutu

| ID | Prioritas | Langkah uji | Hasil yang diharapkan | Actual | Status |
|---|---:|---|---|---|---|
| UAT-RPS-01 | Critical | Buat CPMK tanpa asesmen | Sistem/reviewer menolak RPS belum lengkap |  | Not Run |
| UAT-RPS-02 | Critical | Mapping CPMK ke CPL yang tidak didukung MK | Reviewer menemukan dan menolak/revisi |  | Not Run |
| UAT-RPS-03 | High | Periksa kata kerja dan Bloom | Rumusan dapat diukur dan levelnya masuk akal |  | Not Run |
| UAT-RPS-04 | Critical | Author mencoba mengesahkan RPS sendiri | Keputusan ditolak |  | Not Run |
| UAT-RPS-05 | Critical | RPS belum Verified lalu hitung kelas | Kelas tidak menghasilkan pengukuran resmi |  | Not Run |
| UAT-RPS-06 | High | Cek 16 pertemuan | Pertemuan, Sub-CPMK, metode, dan asesmen tersambung |  | Not Run |
| UAT-RPS-07 | High | Ada asesmen published tanpa mapping CPMK | RPS/hasil ditandai tidak lengkap |  | Not Run |
| UAT-RPS-08 | Deferred | Jalankan QA AI CPMK | Jika provider belum aktif, tandai Deferred; bukan gagal MVP |  | Deferred |

---

## 7. Skenario UAT traceability dan CQI

| ID | Prioritas | Langkah uji | Hasil yang diharapkan | Actual | Status |
|---|---:|---|---|---|---|
| UAT-TRC-01 | Critical | Buka nilai CPL mahasiswa | Terlihat MK dan kontribusi pembentuknya |  | Not Run |
| UAT-TRC-02 | Critical | Buka sumber official | Dapat turun ke CPMK/asesmen/nilai jika tersedia |  | Not Run |
| UAT-TRC-03 | High | Buka sumber workbook | Minimal dapat turun ke nilai akhir MK, mapping, dan source row |  | Not Run |
| UAT-TRC-04 | Critical | Buka data di luar scope mahasiswa | Ditolak |  | Not Run |
| UAT-CQI-01 | High | CPL di bawah target | Finding dan root cause dapat dibuat |  | Not Run |
| UAT-CQI-02 | High | Buat action dan PIC | Tenggat/status/evidence yang diharapkan tersimpan |  | Not Run |
| UAT-CQI-03 | Critical | Tutup CQI tanpa evidence | Sistem menolak penutupan |  | Not Run |
| UAT-CQI-04 | Critical | Verifier menilai Effective dan follow-up membaik | CQI dapat ditutup; keputusan tercatat |  | Not Run |
| UAT-CQI-05 | High | Bandingkan sebelum/sesudah | Periode tindak lanjut dapat ditelusuri |  | Not Run |

---

## 8. Skenario UAT hak akses

| ID | Aktor | Langkah uji | Hasil yang diharapkan | Status |
|---|---|---|---|---|
| UAT-ACC-01 | Mahasiswa | Buka daftar/detail dirinya | Berhasil melihat capaian pribadi | Not Run |
| UAT-ACC-02 | Mahasiswa | Ubah URL ke mahasiswa lain | Ditolak atau tidak ditemukan | Not Run |
| UAT-ACC-03 | Mahasiswa | Buka CQI/ekspor global | Ditolak | Not Run |
| UAT-ACC-04 | Dosen | Buka kelas yang diampu | Berhasil sesuai assignment | Not Run |
| UAT-ACC-05 | Dosen | Buka kelas yang tidak diampu | Ditolak | Not Run |
| UAT-ACC-06 | GPM/Kaprodi | Buka data dalam programnya | Berhasil melihat konteks program | Not Run |
| UAT-ACC-07 | Admin | Kelola master dan ekspor | Berhasil sesuai kewenangan | Not Run |

---

## 9. Checklist sesi UAT

### Sebelum sesi

- [ ] Rumus bobot MK, CPMK, threshold, dan target disahkan.
- [ ] Satu contoh manual disiapkan dan disetujui.
- [ ] Dataset, angkatan, kurikulum, dan periode dicatat.
- [ ] Akun tester sesuai peran tersedia.
- [ ] Data mahasiswa dengan paket berbeda tersedia.
- [ ] Data MK tidak diambil dan nilai nol sah tersedia.
- [ ] Hasil pengukuran/snapshot siap atau skenario perhitungannya disiapkan.

### Saat sesi

- [ ] Catat aktor dan konteks filter pada setiap test.
- [ ] Catat angka expected dan actual.
- [ ] Simpan screenshot untuk Fail/Critical.
- [ ] Jangan mengubah data produksi tanpa persetujuan.
- [ ] Tandai apakah masalahnya rumus, data, label, hak akses, atau kebutuhan.

### Setelah sesi

- [ ] Semua Critical Pass atau memiliki waiver tertulis.
- [ ] Semua Must Pass atau memiliki keputusan pemilik proses.
- [ ] Defect diberi ID dan pemilik perbaikan.
- [ ] Retest dilakukan setelah perbaikan.
- [ ] Dosen/GPM menandatangani hasil.

---

## 10. Kriteria penerimaan bisnis

MVP diterima apabila:

1. Alur Kurikulum → CPL → MK → CPMK → Asesmen → Nilai → Dashboard dapat
   dijelaskan oleh pengguna non-teknis.
2. Contoh bobot 70 + 70 menghasilkan nilai 70, bukan 35.
3. Nilai CPL selalu berada pada skala 0–100.
4. PAKET dan MINIMAL dihitung berdasarkan MK yang diambil setiap mahasiswa.
5. MK yang tidak diambil tidak dianggap nol.
6. Nilai, coverage, attainment, dan target tampil sebagai ukuran terpisah.
7. Semester tunggal, AKM, kumulatif, periode, dan filter MK tidak tercampur.
8. Dashboard dan matriks menunjukkan konteks yang sama.
9. Mahasiswa tidak dihitung berulang dalam capaian cohort.
10. CPL rendah dapat ditelusuri ke MK/CPMK/asesmen yang relevan.
11. Gap dapat diteruskan menjadi CQI dengan PIC dan evidence.
12. Pengguna hanya melihat data yang menjadi tanggung jawabnya.

---

## 11. Template hasil dan sign-off

| ID UAT | Tester | Tanggal | Actual Result | Status | Defect/Keputusan |
|---|---|---|---|---|---|
|  |  |  |  |  |  |
|  |  |  |  |  |  |
|  |  |  |  |  |  |

### Keputusan akhir

```text
Dataset dan konteks yang diuji:
Versi kurikulum:
Threshold individu:
Target cohort:
Aturan MK ulang:
Jumlah Critical Pass:
Jumlah Critical Fail:
Waiver:
Fitur yang ditunda ke fase berikutnya:
Keputusan: Accept / Accept with waiver / Reject
```

| Peran | Nama | Keputusan | Tanggal | Tanda tangan/catatan |
|---|---|---|---|---|
| Kaprodi/Pemilik proses |  |  |  |  |
| GPM/Reviewer |  |  |  |  |
| Dosen perwakilan |  |  |  |  |
| Admin/QA |  |  |  |  |

---

## 12. Batasan yang perlu disebut saat presentasi

- Workbook historis adalah sumber historis; integrasi live dengan OBELIKS belum
  boleh diasumsikan hanya karena datanya tampil di dashboard.
- AI belum menjadi penilai otomatis; keputusan akademik tetap oleh dosen/GPM.
- Ngrok hanya jalur demo sementara, bukan deployment produksi.
- Perbedaan threshold, aturan MK ulang, dan definisi mahasiswa valid harus
  disahkan sebelum laporan resmi atau akreditasi.
