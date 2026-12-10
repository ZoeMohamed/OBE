# Baseline Arahan Bimbingan, 10 Desember 2026

| | |
|---|---|
| Fungsi | **Baseline** untuk semua artefak ICONIX dan Bab 3–4. Setiap artefak harus bisa ditelusuri ke salah satu arahan `AR-xx` di dokumen ini |
| Sumber | Rekaman bimbingan 10 Des 2026 dalam 3 bagian, ditranskripsi otomatis (TurboScribe) oleh pengguna: **Bagian 1** (tanpa penanda waktu), **Bagian 2a** (±25 menit), **Bagian 2b** (±23 menit) |
| Peserta | Mahasiswa; pembimbing 2 (bidang penulisan), yang di rekaman juga membahas isi sistem |
| Ringkasan keputusan | [../kontrak-6-use-case/README.md](../kontrak-6-use-case/README.md) §2 (K1–K17). Dokumen ini adalah **sumber rinci** di balik K1–K17 |
| Status | Arahan pembimbing 2. Masih menunggu kesepakatan Pak Edy (pembimbing 1), lihat AR-04 |

**Cara memakai**
- Agen dokumentasi: kalau memberi label **[P]** (keputusan pembimbing), sebutkan kode `AR-xx`-nya.
- Urutan sumber kebenaran: dokumen ini → kontrak README → kode. Kalau kode berbeda dari arahan di sini, catat sebagai temuan, jangan dipilih diam-diam.
- Kutipan di bawah adalah **potongan asli transkrip**, hanya dirapikan seperlunya (ejaan dan istilah yang salah dengar ditulis di dalam kurung siku). Transkrip otomatis banyak salah dengar. Lihat glosarium di bagian 7.
- Bagian 1 tidak punya penanda waktu, jadi rujukannya memakai urutan topik ("B1, topik Kaprodi").

---

## 1. Ringkasan semua arahan

| Kode | Arahan | Sumber | K | Artefak terdampak | Status |
|---|---|---|---|---|---|
| **Jadwal dan proses** |||||
| AR-01 | Target sidang sebelum 31 Des, kemungkinan 28–29 Des. Daftar sidang minggu ini | B1, jadwal | — | — | Tindakan pengguna |
| AR-02 | Bimbingan minimal 8 kali. Sebelum hari ini 5, hari ini ke-6, jadi kurang 2 | B1, jadwal | — | — | Tindakan pengguna |
| AR-03 | Segera tulis laporan, jangan menunggu. Minta format laporan ke teman | B1, Kaprodi | — | Bab 1–5 | Tindakan pengguna |
| AR-04 | Kontrak ke Pak Edy hari ini, urutannya: sepakati isi tulisan → tunjukkan program (bukan kode) → ACC → selesaikan laporan | 2b 18:01–22:28 | K17 | Kontrak README §12 | Tindakan pengguna |
| AR-05 | Hadapi pembimbing dengan yakin dan jangan terlihat bingung | 2b 18:27–18:46 | — | — | Catatan sikap |
| **Lingkup dan use case** |||||
| AR-06 | Use case diringkas menjadi 6: Mengelola Kurikulum, Mengelola RPS, Mengelola Nilai, Melihat Radar CPL, Melihat Matriks CPL, dan Jejak Capaian | 2b 7:26–10:59 | K1 | Use case diagram, semua robustness/sequence | ✅ Diagram dibuat |
| AR-07 | Radar CPL di use case **per mahasiswa**. Radar agregat bukan use case | 2b 10:20–10:36 | K1, K2 | UC4 | ✅ |
| AR-08 | Jejak Capaian adalah **include** dari Radar CPL, dan include hanya satu | 2b 10:03–10:04, 11:39 | K1 | UC6 | ✅ |
| AR-09 | Login dan "Melihat Perkuliahan" tidak dijadikan use case. Perkuliahan cukup jadi fitur tambahan | 2b 9:44–9:57, 11:41 | K2 | Use case diagram | ✅ |
| AR-10 | Kurikulum, RPS, dan nilai disediakan aplikasi lain. Sistem tidak bergantung pada input manual | 2b 20:21–20:28 | K3 | Asumsi A-1 | ✅ Dicatat |
| **Metode ICONIX** |||||
| AR-11 | Pakai ICONIX dan pahami isinya, karena dokumen skripsi berisi ICONIX. Sebelum use case ada **GUI storyboard** | 2b 11:49–12:32 | K16 | Storyboard ×6 | ⏳ Room 1 mengerjakan UC1 |
| AR-12 | Ada **milestone** (pemetaan): UC sekian bertemu robustness sekian, sequence sekian, domain model apa | 2b 13:37–14:41 | K16 | Tabel pemetaan (kontrak §8) | ⏳ Draf ada |
| AR-13 | Cara cepat: basis data dan kode sudah ada, jadi diagram dibuat dari keduanya, dengan acuan buku Rosenberg | 2b 6:59–7:13 | K16 | Semua diagram | ⏳ |
| AR-14 | Diagram dibuat **sesedikit mungkin**, asal pemetaannya jelas dan tidak salah | 2b 11:10–11:13, 15:58–16:02 | K16 | Semua diagram | ⏳ |
| **Kaprodi** |||||
| AR-15 | Di SIAP tidak ada format kerangka kurikulum, jadi Kaprodi mengisi template sendiri | B1, SIAP | K3 | UC1 | ✅ |
| AR-16 | Setelah login, Kaprodi masuk ke Kurikulum, bukan ke halaman pengukuran | B1, dashboard | K6 | Storyboard UC1 | ✅ |
| AR-17 | Dashboard Kaprodi hanya berisi tombol fitur (pintasan). Isi dashboard lama dipindah ke menu Radar CPL | 2a 3:11–4:50 | K6 | Storyboard | ✅ |
| AR-18 | Kaprodi mirip dosen wali, bedanya bisa memilih semua mahasiswa. Pengampu hanya mata kuliah yang diampu | 2a 2:14–2:36 | — | UC4 (cakupan data) | ✅ Sudah begitu |
| AR-19 | Isi mata kuliah dan kurikulum sesuai database. SKS dan semester perlu dipikirkan (dummy boleh) | B1, Kaprodi | K14 | UC1 | ✅ Template; SKS/semester workbook masih tebakan |
| AR-20 | "Bobot" adalah tabel pemetaan CPL (`course_cpl_map`, kolom `contribution`). Namanya ikut database | B1, bobot | K14 | UC1, domain model | ✅ Sheet `Pemetaan_CPL` |
| AR-21 | Aturan pemetaan: satu pasangan MK–CPL hanya sekali, kode harus ada, bobot > 0. **Batas maksimalnya ditanyakan** | B1, bobot | — | UC1 | ✅ Dibatasi 0–1 (keputusan pengguna 10 Des); konverter workbook menormalkan bobot mentah |
| AR-22 | Kolom alasan **sesuai database**. Kalau berbeda, berarti Excel-nya yang salah | B1, bobot | K14 | UC1 | ✅ Alasan memang di pemetaan (`rationale`) |
| AR-23 | Threshold = mirip KKM per mahasiswa. Target persen = persentase mahasiswa yang mencapai. Di bawah ambang tampil merah di dosen pengampu dan wali | B1, target | — | UC4, UC6, §7 kontrak | ✅ |
| AR-24 | **Excel Kaprodi dijadikan satu.** Tidak perlu mencari alasan kenapa dipisah | B1, Kaprodi | K11 | UC1 | ✅ Berkas A |
| AR-25 | Tabel "alasan kebutuhan" tidak penting untuk laporan | B1, Kaprodi | — | Bab 3 | ✅ Tidak dipakai |
| AR-26 | Template kerangka boleh lebih dari satu format | 2a 21:20–21:38 | — | UC1 | ✅ Sudah terpenuhi: diterima template baru, format lama (Bobot), dan workbook asesmen lewat konverter |
| AR-27 | Penautan kurikulum ke angkatan sebaiknya **ikut dari Excel langsung**. Kalau mau mengedit, lebih baik dihapus lalu diimpor lagi | 2a 23:52–24:54 | — | UC1 alternatif 6b | ✅ Kolom opsional `angkatan` di sheet Kurikulum langsung menautkan saat impor; tombol tetap ada untuk angkatan berikutnya |
| AR-28 | Kurikulum dengan versi yang sama tidak bisa diimpor ulang | 2a 22:38–22:43 | — | UC1 alternatif 4b | ✅ |
| **Dosen Pengampu** |||||
| AR-29 | Dosen baru bisa mengisi setelah Kaprodi mengunggah kurikulum | B1, pengampu | — | UC2 prasyarat | ✅ |
| AR-30 | **Excel RPS satu sheet**, dengan dropdown. Kode yang sumbernya sudah ada (misalnya kode CPL) tidak boleh diketik sembarangan. Sel lain dikunci (protect) | B1, RPS | K12 | UC2 | ✅ Berkas D |
| AR-31 | Excel boleh dibuatkan AI, asal aturannya dari kita | B1, RPS | — | — | ✅ |
| AR-32 | Urutan isi RPS: RPS → CPMK → pemetaan CPMK–CPL → asesmen → asesmen–CPMK | B1, pengampu | — | UC2 | ✅ |
| AR-33 | **Tidak ada langkah GPM.** RPS yang diajukan langsung terverifikasi. Database tetap seperti sekarang. Perubahan lain nanti kalau diminta | B1, GPM | K4 | UC2, asumsi A-3 | ✅ Ajukan → langsung Verified oleh akun sistem "Aplikasi Verifikator"; alur GPM tetap ada di kode (setelan `OBE_AUTO_VERIFY_RPS=0`) |
| AR-34 | Sampaikan bahwa verifikasi direncanakan lewat **aplikasi verifikator terpisah**. Untuk sekarang, asumsinya semua unggahan sudah terverifikasi | 2a 13:19–15:19 | K4 | Asumsi A-3 | ✅ Dicatat |
| AR-35 | Validasi Excel: nama kolom harus sesuai tabel, dan data yang tipenya tidak sesuai harus ditolak. Label "verified" kelak ada di metadata berkas | 2a 14:07–15:15 | — | UC2, UC3 | ✅ Kolom dan tipe dicek; metadata belum (aplikasi lain) |
| AR-36 | **Excel Nilai terpisah** dari RPS, karena nilai menunggu perkuliahan selesai. Isinya apa adanya: satu tab, mirip model tabel nilai | B1, nilai | K13 | UC3 | ✅ Berkas E1 |
| AR-37 | Kolom A1/A2 di template nilai membingungkan. Pikirkan bentuknya sekarang, jangan dijadikan PR | B1, nilai | K13 | UC3 | ✅ Diganti bentuk satu baris per nilai |
| AR-38 | Merilis nilai cukup lewat tombol | B1, nilai | — | UC3 | ✅ |
| **Perkuliahan (Kelas dan RPS)** |||||
| AR-39 | Nama menu "Kelas dan RPS" diganti **Perkuliahan** | 2a 11:22–11:45; 2b 3:49 | K7 | Storyboard | ✅ |
| AR-40 | Perkuliahan disaring per **tahun ajaran dan ganjil/genap**, dengan pilihan awal periode sekarang | 2a 9:54–10:33, 12:04–12:22 | K9 | Storyboard | ✅ |
| AR-41 | Perkuliahan per mata kuliah: misalnya satu MK punya 6 kelas, tampil 6 | 2a 7:02–7:21 | K9 | — | ✅ |
| AR-42 | Kaprodi boleh melihat detail RPS, hanya melihat, dan bisa membuka jejak capaian | 2a 5:07–5:18, 15:30–15:38 | K8 | UC4/UC6 | ✅ |
| AR-43 | Tombol **Hitung capaian** tidak untuk Kaprodi | 2a 6:16–6:35 | K8 | UC3 | ✅ |
| AR-44 | **CQI dilewati dulu** | 2a 10:57–11:12 | K5 | — | ✅ Disembunyikan, kode tetap ada |
| **Radar dan matriks** |||||
| AR-45 | Dashboard dosen pengampu dan wali sama, jadi namanya **Radar CPL** | 2a 1:43–2:05, 4:42–4:49; 2b 3:00 | K7 | Storyboard | ✅ |
| AR-46 | Radar per orang namanya **Radar Mahasiswa** | 2b 4:30–4:40 | K7 | UC4 | ✅ |
| AR-47 | **Matriks CPL** tetap bernama Matriks CPL, dengan filter di tampilan | 2a 4:28–4:50 | K7 | UC5 | ✅ |
| AR-48 | Menu Kurikulum boleh tetap bernama Kurikulum, dan diletakkan paling atas | 2b 4:56–5:09 | K7 | Storyboard | ✅ |
| AR-49 | Nilai di bawah ambang (KKM asesmen) diberi warna di jejak capaian | 2a 16:00–16:41 | K10 | UC6 | ✅ |
| **Dosen Wali** |||||
| AR-50 | Dosen wali tidak mengisi apa pun, hanya melihat | B1, wali | K15 | UC4, UC5 | ✅ |
| AR-51 | Dosen wali **tidak boleh melihat detail RPS**. Itu hanya untuk dosen pengampu (dan Kaprodi, AR-42) | B1, wali | K15 | UC2 | ✅ Diperbaiki 10 Des (404) |
| AR-52 | Detail satu mahasiswa perlu filter semester ("semester saat ini beda dengan semester satu") | B1, wali | — | UC4 | ✅ Filter "Capaian sampai semester N" (kumulatif) di Radar Mahasiswa |
| AR-53 | Jejak capaian juga boleh ada untuk wali | B1, wali | — | UC6 | ✅ Lewat Radar Mahasiswa |
| **Mahasiswa** |||||
| AR-54 | Mahasiswa hanya melihat datanya sendiri: satu tab radar miliknya | B1, mahasiswa | — | UC4 | ✅ |
| AR-55 | Radar mahasiswa perlu filter (semester) | B1, mahasiswa | — | UC4 | ✅ Sama dengan AR-52 (halaman yang sama untuk mahasiswa) |
| AR-56 | **Jejak Capaian** jadi fitur. Namanya dibilang "terlalu AI", tapi untuk sementara boleh | B1, mahasiswa | — | UC6 | ✅ (nama sementara) |
| **Istilah** |||||
| AR-57 | Jangan memakai istilah yang aneh-aneh | B1, Kaprodi | — | Semua dokumen dan UI | Berlaku terus |
| AR-58 | Ganti nama "data dasar" | B1, Kaprodi | — | UI, template C | ✅ Diganti "Data Akademik" (label, petunjuk, nama berkas). URL lama tetap |

Ringkasan status (58 arahan, diperbarui 10 Des malam): ✅ 48 sudah · ⚠️ 0 perlu keputusan · ⏳ 4 belum (diagram, sedang dikerjakan room 1–4) · 6 tindakan pengguna/catatan.

---

## 2. Rincian dan kutipan: jadwal dan proses

**AR-01 Jadwal sidang** (B1)
> "Terus ujian kapan Pak? Targetnya sebelum kapan?" — "Hmm terakhir 31 ya Pak." — "Nanti sebelum 31 mungkin 28, 29." — "Ya gini nanti saya 28 sampai 31 masih bisa kalau ada jadwal di kampus. … Saya bisa datang. Saya aman."
> "Eh kalau udah memungkinkan ya udah dikunci aja di minggu itu untuk sidang. Tapi kalau bisa yang daftarnya menurut saya di minggu ini. … pilihan pertama minggu pertama, ini pilihan minggu kedua."

**AR-02 Jumlah bimbingan** (B1)
> "Minimal bimbingan itu delapan ya Mas, atau enam?" — "Iya" — "Sudah lebih dari kayaknya udah lima kali saya." — "Kurang tiga berarti?" — "Hari ini bimbingan?" — "Iya hari ini." — "Terus nanti kurang dua lagi?"

**AR-03 Laporan** (B1)
> "Enggak, langsung bikin laporan aja." — "Saya masih nulis bab 1 sih Pak sebenarnya." — "Aduh. Langsung lah … Dibuat habis hari ini ya. … Kalau belum punya formatnya ya minta temanmu."

**AR-04 Kontrak ke Pak Edy** (B1 dan 2b)
> B1: "Terus kalau udah nanti segera langsung statement kalau ini sudah dikemas seperti ini, terus stakeholder … juga sudah cek bisa menghasilkan ini sudah oke, terus Pak Edi … perlu bimbingan berapa kali lagi nanti dikonfirmasi aja."
> 2b 20:05: "Yang pertama satu poin sepakati dulu apa yang mau ditulis. Termasuk use case, aplikasi udah jadi, udah bisa tinggal dikit. … Bahwa yang ini tadi RPS, nilai, sama kurikulum [disediakan] oleh aplikasi lain. Jadi nggak mengandalkan apapun."
> 2b 20:51: "Jadi kontraknya aplikasi sepakat, stakeholder sudah [ACC] semuanya, aplikasi sudah jadi, terus [ACC pembimbing] 1, terus selesaiin laporan."
> 2b 21:23–21:43: "… use case singkat, ditunjukkan kode, atau programnya, kalo kode nggak usah, ditunjukkan programnya. Use case ini, itu aktornya ini, ini, ini."
> 2b 22:16: "Bukan [besok], hari ini menurut saya. Ini masih hangat … Harus segera digulirkan dulu. Hari ini, nah besok kan bisa revisi."

**AR-05 Sikap** (2b 18:27)
> "Jadi positive vibes. Yakin, bisa … Tadi pertama ketemu saya udah bingung dulu kan. Nah itu jangan. Hindari kayak gitu. Nanti persepsinya udah jelek dulu."

---

## 3. Rincian dan kutipan: lingkup, use case, dan metode

**AR-06 sampai AR-09 Enam use case** (2b 7:26–11:41)
> "Coba yang [Kaprodi] jadi dua use case saja. Import Excel." … "Sebenarnya nanti bukan berdasarkan use case itu. Bukan per [Kaprodi]. Per use case."
> "Coba tulis mas, use case-nya adalah mengelola kurikulum, mengelola RPS. Kalau kurikulum tadi oleh [Kaprodi] ya. RPS itu oleh [pengampu]. Mengelola nilai oleh [pengampu]. Terus melihat radar CPL. Itu oleh keempatnya. Melihat matrix CPL. Itu kecuali mahasiswa."
> "Terus melihat perkuliahan. … Nggak usah melihat perkuliahan. Nanti dibikin, itu fitur tambahan saja. Kan cuma melihat. Perkuliahan isinya ngecek RPS doang. Nggak usah."
> "Terus tambah satu use case lagi, ya itu jejak capaian. Ini included dari radar CPL. Yang radar CPL dibuat per mahasiswa saja. … Yang agregat nggak usah. Nggak usah di use case-kan."
> "Ada berapa use case? 1, 2, 3, 4, 5, 6. Dikit kan? Diagramnya juga dikit. Ngapain? Bikin ribet-ribet."
> "Berarti bulat-bulat ada aktornya, ada list. Included-nya satu doang. Jejak capaian login tuh nggak usah."

**AR-11 sampai AR-14 ICONIX** (2b)
> 11:49: "… habis use case, sebenarnya sebelum use case ada GUI storyboard."
> 12:20: "Justru, [robustness], [ICONIX] itu harus paham. Karena isinya [ICONIX]. Isi dokumennya itu [ICONIX]."
> 13:37–14:41: "Jadi selain komponen yang ada di sini, juga ada yang namanya milestone. … Di antara 1, 2, 3, itu ada yang namanya milestone. Itu pemetaan. Pemetaan itu misal 1, ketemu robustness berapa, ketemu sequence berapa, di domain model apa dan lain-lain."
> 6:59: "Ada, ada cara cepetnya. Cara cepetnya adalah sudah punya base data. Kodenya juga sudah jadi. Langsung suruh bikin diagramnya. Masukkan referensi Rosenberg. Buku Rosenberg."
> 15:58: "Jadi sebaiknya sesedikit mungkin, [asal] tahu, nggak salah."

---

## 4. Rincian dan kutipan: Kaprodi

**AR-15 Format SIAP** (B1)
> "Jadi kalau kayak gitu … karena di SIAP enggak ada format buat kerangka kurikulumnya yang kayak gini, berarti Kaprodinya [isi] sendiri."

**AR-16 sampai AR-18 Dashboard dan cakupan** (B1; 2a)
> B1: "Sik-sik, ini dashboard kaprodi memang tampilannya sistem pengukuran [CPL] langsung?" — "Iya, dari harusnya masuk kurikulum aja ya Pak berarti?"
> 2a 3:13–3:51: "Kalau menurut saya Mas, Kaprodi ini dashboard itu isinya hanya fitur atau tombol fitur … kayak shortcut gitu ya. Ya tombol isinya adalah tombol fitur saja. Sementara itu dulu. Karena kalau dashboard itu kayak kesannya semuanya ada disitu. Nah yang dashboard sekarang itu nanti diturunkan ke bawah, namanya jadi radar."
> 2a 2:14–2:36: "Pengampu nih cuma mata kuliah yang diampu aja berarti Pak?" — "Iya" — "Kalau Kaprodi bisa semuanya?" — "Bisa semuanya. Kaprodi itu justru mirip dosen wali. Bedanya adalah semua mahasiswa … Kalau dosen wali hanya yang di dosen wali."

**AR-19 sampai AR-23 Isi kurikulum, pemetaan, dan target** (B1)
> "Matkul itu isinya sesuai database." — "Iya." — "Sudah sesuai itu?" — "Udah."
> "Nah sekarang CPL clear, kurikulum clear nggak ada yang aneh-aneh, matkul juga clear. Paling SKS sama semester harus dipikirin kan di dummy kayak itu bisa. … yang bobot nih belum clear nih. Bobot itu memang di database isinya ini."
> "Namanya?" — "Contribution" — "CPL map itu tabelnya ya" — "He eh" — "Nah itu CPL map aja … pemetaan CPL kan gitu?"
> "Satu pasangan mata kuliah, [CPL] ini sekali. Kode MK harus ada …, kode [CPL] harus ada … Bobot angka lebih dari nol. Nol sampai sekian gitu bukannya ya? Kan ada maksimalnya."
> "Saya enggak tahu. Kalau di database gimana? Sesuai database aja." — "Ini dari database pak …" — "Ya berarti yang salah Excel-nya." … "Sesuai dengan database saja Mas."
> "Bedanya target persen sama threshold?" — "Seingat saya threshold kayak KKM gitu Pak. … Nanti dia masuknya itu ke tampilan dosen pengampu sama dosen wali bisa ngelihat itu mahasiswa yang merah enggak nyampe ke threshold-nya." — "Persentase yang lulus?" — "Iya." — "… yang mencapai target gitu ya?" — "Iya. Jangan lupa."
> "Berarti ini semua database sudah tercover Mas ya?" — "Sudah."

Catatan AR-22: setelah diperiksa ke kode, kolom alasan **memang** ada di pemetaan (`obe_course_cpl_map.rationale`), jadi Excel-nya sudah sesuai database. Di rekaman sempat dikira salah.

**AR-24 Excel Kaprodi satu** (B1)
> "Kaprodi cuman satu Excel" — "Iya Kaprodi satu Excel" — "… Oh target yang ini tuh dipisah toh, Excel pisah toh? … Kenapa harus dipisah, Mas?" … "Dijadiin satu semua" — "Jadiin satu aja ya? Oke" — "Udah, berarti nggak usah perlu nyari alasan kenapa dipisah."

Sebelumnya di rekaman yang sama: "Dan target itu langsung ditetapkan di website-nya? … Kenapa nggak pakai Excel?" — "Oke. Langsung masukin sini ya berarti Pak." Keputusan akhirnya digabung ke satu Excel. Edit target di web tetap ada.

**AR-25 Alasan kebutuhan** (B1)
> "Itu dipakai nggak sih di laporan? Nggak ya? Ini cuma pemetaan aja ya?" … "Berarti alasan kebutuhan nggak, nggak penting ya." — "Iya."

**AR-26 sampai AR-28 Template, workbook, dan angkatan** (2a)
> 21:20–21:38: "… bisa milih template gitu. … Kalau misalnya dinamis jadi ada mungkin beberapa format gitu. Tapi satu aja berarti pak? Beberapa format boleh?" — "Boleh."
> 21:44–22:01: "… yang menggabungkan dari assessment workbook. Di assessment workbook kan ada beberapa kolom yang ga ada, makanya harus ngikutin template yang ada di kerangka."
> 22:38: "Kalau versinya sama ga bisa ke-import dia."
> 23:52–24:54: "Ini sudah ditautkan belum? … Gimana [caranya]? Bingung? … Ikutin dari Excel langsung ya. … Menurut saya dari Excel langsung. Dan ini sudah ga ada rinciannya … Kalau mau edit mending dihapus lagi."

---

## 5. Rincian dan kutipan: Dosen Pengampu dan Perkuliahan

**AR-30 dan AR-31 Excel RPS** (B1)
> "Bisa nggak sih si Excel-nya itu kayak gini Mas? Satu sheets doang nggak bisa gitu?" — "Bisa, bisa." — "Misalnya ini ada dropdown-nya gitu." — "Oh bisa." — "Tapi bikinnya pakai AI aja. Itu jangan ngerepotin kita. Tapi idenya dari kita kan."
> "Jadi nanti ketika orang ngisi, diprotect gitu bisa nggak? … Kalau ngisi yang lain di-protect. Misalnya … materi itu sumbernya dari sini. … Nah, ini kan sudah ada sumbernya. Kalau yang kode CPL itu saya isi A, B, C, D itu nggak bisa." … "Dah pokoknya serahin AI aja yang penting kita kasih aturan gitu. Kalau boleh diganti kita kasihnya drop down."

**AR-29 dan AR-32 Urutan** (B1)
> "Pengampu itu nomor dua ya, artinya dia harus menunggu Kaprodi mengupload dulu. Nanti dia baru bisa ngisi."
> "Terus setelah itu pemetaan CPMK, [CPL]. Terus? — Penyusunan assessment dan pemetaan ke CPMK."

**AR-33 dan AR-34 GPM dan verifikasi** (B1; 2a)
> B1: "Mau dikasih [GPM] ndak?" — "Terserah sih" — "Di database ada enggak? … Kita ngikut database saja." — "Sebenarnya GPM itu kan mengubah status dia Pak … dari submit ke verified. Jadi kalau misalnya enggak ada GPM langsung verified aja." — "… verified-nya otomatis." — "Tapi database tetap sesuai ini, gitu." — "Kalau ada … perubahan baru nanti."
> B1: "Tadi pengajuan [RPS] berarti langsung verified, memasukkan nilai assessment."
> 2a 13:02–13:38: "Masih draft … Harusnya ngecek GPM … Dinyatakan aja. Jadi otomatis. Asumsinya semua upload-upload verified. Bilang aja nanti rencananya mau ada aplikasi lain, aplikasi verifikator."
> 2a 13:41–13:55: "Dosen bikin RPS lewat Excel, terus dosen bikin nilai lewat Excel … Setelah itu Excelnya di-upload ke sini."

**AR-35 Validasi** (2a 14:07–15:19)
> "Yang divalidasi apanya? Kalo dari Excel ngesuain sama table ya berarti? Kolom, nama kolom sama. Dia gak boleh masukin data yang gak sesuai sama type di table." … "Verified itu nanti di metadata filenya." … "Ya belum. Soalnya aplikasi yang lain itu belum dibuat. Ini asumsinya verified dulu."

**AR-36 sampai AR-38 Excel Nilai** (B1)
> "Tapi nanti Excel-nya diperbaiki ya biar sama kayak database ya." … "Kok ada A satu A dua?" … "Agak pusing itu Mas. Gimana ya Excelnya biar bagus ya? … Kita pikirin sekarang, Mas. Jangan dijadikan PR."
> "Coba di use case. Kita mengacu pada use case dulu. … Kan memasukkan nilai assessment. Ya udah satu doang ya, berarti satu tabel aja kan sebenarnya. Merilis itu kan tombol aja ya?" — "Iya."
> "Kalau menurut saya, apa adanya aja. … Jadi apa adanya aja satu Excel ya, isinya satu tab aja udah, yang mirip sama seperti model itu."
> "Yang nilai jelas beda, kan nilai nunggu nilainya selesai. Jadi ada dua gini: RPS, terus nilai. Yang ini jadi satu Excel, nilai juga jadi satu Excel." … "release-lah ya kalau udah selesai."

**AR-39 sampai AR-44 Perkuliahan** (2a)
> 5:09: "Ini harusnya Kaprodi … bisa akses detail RPS atau bisa pak?" — "Bisa."
> 6:22–6:35: "Harusnya ga ada akses hitung capaian di Kaprodi … Kayak tombol buat merilisnya lah." — "Oh. Ya berarti ga usah ada."
> 7:07–7:21: "Kelas dan RPS ini berarti melihat kelas-kelas di mata kuliah. Misalnya ada [satu MK] ada 6 kelas, berarti ada 6."
> 9:58–10:33: "Pertama milih tahun dulu. Setelah milih tahun, tahun ajaran gitu kan … ganjil genap … Defaultnya berarti ini reset ke yang sekarang."
> 10:57–11:12: "CKI [CQI] itu apa sih? Saya juga bingung sih. Dilewati dulu ga apa-apa sih. … Berarti [CQI] ga masuk ya."
> 11:22–11:45: "Kenapa namanya kelas dan RPS? … Perkuliahan aja gimana? Perkuliahan."
> 15:30–15:38: "Berarti RPS mas semua, yang perkuliahan tadi isinya RPS ya." — "Iya. Hanya melihat. Dan ada jejak."

---

## 6. Rincian dan kutipan: radar, matriks, wali, dan mahasiswa

**AR-45 sampai AR-48 Nama menu** (2a; 2b)
> 2a 1:47–2:01: "Dashboard ini sebenernya sama seperti? Dosen pengampu dan dosen wali. Sama. … Bener-bener sama kayak dosen pengampu."
> 2a 4:28–4:50: "Matrix CPL itu tinggal filtering aja berarti yang di UI … Yang tadi radar CPL aja ga apa. Yang sekarang namanya dashboard diganti radar CPL. Terus matrix CPL tetap matrix CPL."
> 2b 3:00: "Berarti dashboard sama aja radar [CPL] aja namanya."
> 2b 4:30–4:40: "Dashboard Mahasiswa. Radar itu? Radar [CPL] kan yang keseluruhan. Berarti radar Mahasiswa. Berarti yang bentuknya umum radar [CPL], yang bentuknya khusus juga radar Mahasiswa."
> 2b 4:56–5:09: "Yang nama fitur kurikulum tadi … Kurikulum juga gak apa-apa kan mas? Kurikulum gak apa-apa. Kalau bisa diposisikan di atas nanti."

Catatan: di bagian 1 sempat disebut nama "dashboard perwalian" dan "dashboard mahasiswa". Nama itu **digantikan** oleh nama di bagian 2a/2b di atas (Radar CPL, Radar Mahasiswa).

**AR-49 Warna** (2a 16:00–16:41)
> "Yang tidak tercapai itu warnanya … Tadi kan ada not achieved, kan berarti ada nilai yang dia dibawah KKM dari assessmentnya. Itu kan belum ada indikatornya … Mau dikasih sekalian warna? — Iya."

**AR-50 sampai AR-53 Dosen Wali** (B1)
> "Dosen wali enggak input apapun?" — "Enggak." — "Dia hanya melihat ya?" — "Ya."
> "Hmm, oke enggak bisa per semester ya kalau satu orangnya ya. Ini kan rata-rata ya. … Agregat ya." … "Satu orang diklik. Nah, ini nggak ada filter." — "Belum." — "Saat ini maksudnya semester saat ini. Kan beda nanti kalau semester satu."
> "Ini harusnya dosen wali itu nggak bisa ngelihat detail RPS, cuma dosen pengampu aja." — "Oh, detail RPS. Iya, dosen pengampu aja."
> "Di tulisan wali boleh tuh kalau ada … jejak capaiannya juga."

**AR-54 sampai AR-56 Mahasiswa** (B1)
> "Mahasiswa itu setau saya dia cuma bisa ngelihat data dia sendiri kan berarti." — "Heeh, tapi ada diskusinya ya?" — "Ada."
> "Dia cuma satu tab doang berarti … Cuma bisa ngelihat radar dia sendiri." — "Tapi belum ada filternya." — "Nah berarti tambah filter ya?"
> "[CPMK] satu itu dari asesmen apa gitu? Nggak bisa ya? Oh bisa. Jejak capaian. Wih mantap. Ini mau jadi fitur?" … "Itu AI banget. Jangan." … "Ya sudahlah sementara gitu dapat jejak capaian."
> Tentang SIAP: mahasiswa melihat nilai lewat **IRS dan KHS**. Rincian bobot per komponen hanya terlihat mulai semester 4 ke atas.

**AR-57 dan AR-58 Istilah** (B1)
> "Eh Mas, istilahnya jangan yang aneh-aneh. Saya sendiri bingung."
> "Ini data target [CPL] sama data dasar. Data dasar. Namanya jangan data dasar ya."

---

## 7. Glosarium salah dengar transkrip otomatis

| Tertulis di transkrip | Maksudnya |
|---|---|
| JPL, SPL, JBL | CPL |
| Capra D, Kak Prodi, Kak Brody, kprod | Kaprodi |
| Econics | ICONIX |
| GBM, DPM | GPM |
| RS | RPS |
| PMK, TPMK, CMN | CPMK |
| bubut, Bongkeng | bobot |
| Das Board | Dashboard |
| capean | capaian |
| Gorikulum | Kurikulum |
| dozen, Dusun Wali, perbalian | dosen, dosen wali, perwalian |
| pengampung | pengampu |
| CKI | CQI |
| kulon | LMS kampus pembanding (KULON) |
| Nahasus | Mahasiswa |
| role-basena | robustness |

---

## 8. Bagian yang belum jelas (perlu konfirmasi)

| No | Hal | Kenapa belum jelas | Usulan |
|---|---|---|---|
| U-1 | ~~Penautan angkatan "ikut dari Excel" (AR-27)~~ | **Diputuskan pengguna:** kolom angkatan di Excel + tombol tetap ada | Selesai; tunjukkan ke dosen |
| U-2 | ~~Batas maksimal bobot pemetaan (AR-21)~~ | **Diputuskan pengguna:** 0–1 | Selesai |
| U-3 | ~~GPM (AR-33)~~ | **Diputuskan pengguna:** verifikasi otomatis oleh akun "Aplikasi Verifikator"; database tidak diubah | Selesai |
| U-4 | "Berarti impor itu sudah tidak ada" (2b 0:00) dan "Itu import? Nggak penting kan berarti?" (2b 2:03) | Tidak jelas impor mana yang dimaksud (kemungkinan impor workbook historis) | Tanyakan; jangan hapus fitur apa pun dulu |
| U-5 | Siapa yang mengimpor data mahasiswa, kelas, dan perwalian ("data dasar") | Dosen hanya meminta namanya diganti | Asumsi A-4 kontrak; tanyakan ke Pak Edy (Q2) |
| U-6 | Ambang lulus 60 atau 70 | Tidak dibahas | Tanyakan (Q3) |
| U-7 | Jadwal stakeholder ("di kampus 18") | Kalimat terpotong | Konfirmasi langsung |

## 9. Bagian rekaman yang sengaja tidak dicatat

Obrolan di luar sistem tidak dicatat, misalnya proyek mahasiswa lain, langganan dan akun layanan AI, serta urusan fakultas (2b 0:36–1:36, 5:29–6:20, 12:36–13:29, 15:05–15:30, 16:21–17:50). Bagian ini tidak memengaruhi isi sistem maupun dokumen.

## 10. Kaitan dengan dokumen lain

- [Kontrak 6 use case](../kontrak-6-use-case/README.md): K1–K17 adalah ringkasan dari AR-01..AR-58. Status implementasinya ada di §10 kontrak.
- [Template contoh Excel](../../../uat/template-contoh/README.md): wujud AR-20, AR-22, AR-24, AR-30, AR-36.
- [Keputusan MVP](../KEPUTUSAN-MVP.md): D-13 (dua template Kaprodi) digantikan oleh AR-24.
