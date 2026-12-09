# Penurunan Kebutuhan

Dokumen ini menjelaskan **dari mana daftar kebutuhan berasal**. Ia ditulis lebih dulu
daripada diagram apa pun, karena diagram hanya memindahkan bentuk — bukan membenarkan
isinya.

Setiap mata rantai di bawah disertai berkas dan baris kode yang membuktikannya, agar
dapat diperiksa ulang, bukan dipercaya begitu saja.

---

## 1. Pertanyaan

> **Bagaimana CPL mahasiswa dapat diukur?**

## 2. Sasaran

Pertanyaan di atas belum dapat diturunkan selama "terukur" masih berupa kata. Ia harus
berwujud satu angka yang dapat ditunjuk.

**Sasaran yang dipilih:** nilai CPL seorang mahasiswa, gabungan seluruh mata kuliah.

```
CPL-01 untuk 2021IF001 = 94.75 / 100
```

Dipilih karena inilah yang paling dekat dengan judul penelitian. Dua kandidat lain
sengaja tidak dipakai sebagai sasaran utama:

| kandidat | alasan tidak dipilih |
|---|---|
| nilai CPL per mata kuliah | potongan antara, bukan capaian mahasiswa secara utuh |
| persentase mahasiswa capai ambang | sudut pandang program studi, bukan mahasiswa |

**Catatan keadaan sekarang.** Sasaran ini belum memiliki tabel pada jalur CPMK; ia
dihitung ulang setiap halaman dibuka. Angka sejenis justru tersimpan pada jalur
workbook (`imported_cpl_measurement`, 3.453 baris). Ketidaksimetrisan ini dicatat apa
adanya dan dibahas pada bagian 5.

## 3. Rumus sasaran

```
nilai CPL mahasiswa = Σ poin diraih ÷ Σ paket terukur × 100
                    = 45.48 ÷ 48.00 × 100 = 94.75
```

Bukti: `services.py:513`, `services.py:505`, `services.py:506`

## 4. Rantai mundur

Tiap baris menjawab pertanyaan yang sama: *supaya ini ada, apa yang harus ada lebih
dulu?* Rantai berhenti ketika sampai pada data yang tidak lagi bergantung pada apa pun.

| # | Supaya ini ada… | …harus ada ini lebih dulu | Bukti |
|---|---|---|---|
| 1 | nilai CPL mahasiswa | poin diraih **dan** paket poin | `services.py:513` |
| 2 | poin diraih | nilai CPMK × poin CPMK | `services.py:467`, `:468` |
| 3 | poin CPMK | paket poin mata kuliah | `services.py:449` |
| 4 | paket poin mata kuliah | anggaran kurikulum, SKS, pemetaan `Approved` | `services.py:235`, `:250`, `:253`, `:254` |
| 5 | nilai CPMK | nilai asesmen ternormalisasi 0–100 | `services.py:135` |
| 6 | nilai asesmen sah | status `Released` | `services.py:133` |
| 7 | nilai | mahasiswa terdaftar pada kelas | `Score → Enrollment` |
| 8 | pendaftaran | kelas dibuka **dan** mahasiswa terdaftar | `Enrollment → ClassSection, Student` |
| 9 | kelas | mata kuliah kurikulum, angkatan, periode | `ClassSection` FK |
| 10 | asesmen | RPS | `models.py:402` |
| 11 | RPS | kelas | `models.py:285` |
| 12 | pemetaan CPMK→CPL | baris pemetaan CPL–mata kuliah | `models.py:332` |
| 13 | pemetaan CPL–mata kuliah | CPL **dan** mata kuliah kurikulum | `models.py:202` |
| 14 | CPL | kurikulum | `models.py:127` |
| 15 | mata kuliah kurikulum | kurikulum | `models.py:179` |
| 16 | kurikulum | program studi | `models.py:84` |
| 17 | program studi | — **mentok** | tidak punya FK |

### Dua kaki rumus dipegang aktor berbeda

```
nilai CPL  =  Σ poin diraih   ÷   Σ paket   × 100
                   │                  │
             Dosen Pengampu        Kaprodi
         (nilai, lewat asesmen)  (bobot CPL, SKS, anggaran)
```

Inilah sebabnya Dosen Pengampu tidak dapat disebut "yang mengukur CPL": ia hanya
mengisi pembilang. Penyebutnya ditetapkan Kaprodi.

Batas itu bukan sekadar kesepakatan, melainkan dipaksakan oleh skema:
`CpmkCplMap.course_cpl_map` menunjuk ke **baris pemetaan milik Kaprodi**, bukan langsung
ke `Cpl`. Dosen Pengampu karena itu tidak dapat menciptakan kombinasi CPL–mata kuliah
baru.

## 5. Daftar kebutuhan hasil penurunan

Rantai di atas dibaca terbalik, dari mentok ke sasaran. Kolom terakhir adalah
pembenaran keberadaan tiap kebutuhan.

| # | Aktor | Kebutuhan | Ada karena |
|---|---|---|---|
| 1 | Kaprodi | Kelola kurikulum | rantai 16 — CPL dan mata kuliah butuh wadah |
| 2 | Kaprodi | Kelola mata kuliah kurikulum beserta SKS | rantai 15 — SKS menentukan pembagian paket poin (rantai 4) |
| 3 | Kaprodi | Kelola CPL | rantai 14 — tanpa CPL tidak ada yang diukur |
| 4 | Kaprodi | Petakan CPL–mata kuliah, beri bobot, setujui | rantai 13 dan 4 — menetapkan penyebut rumus |
| 5 | Kaprodi | Buka kelas pada periode dan angkatan | rantai 9 — nilai hanya bisa ada di dalam kelas |
| 6 | Kaprodi | Daftarkan mahasiswa ke kelas | rantai 8 — nilai melekat pada pendaftaran, bukan pada mahasiswa |
| 7 | Dosen Pengampu | Susun CPMK dan petakan ke CPL | rantai 12 — penghubung nilai menuju CPL |
| 8 | Dosen Pengampu | Buat asesmen dan petakan ke CPMK | rantai 10 — alat ukurnya |
| 9 | Dosen Pengampu | Input nilai | rantai 7 — mengisi pembilang rumus |
| 10 | Dosen Pengampu | Rilis nilai | rantai 6 — hanya `Released` yang sah dihitung |
| 11 | Sistem | Hitung capaian dan simpan snapshot | rantai 2 dan 5 — mengubah nilai menjadi capaian |
| 12 | Kaprodi, Dosen Wali, Mahasiswa | Lihat nilai CPL mahasiswa | bukan prasyarat, melainkan **tujuan** sasaran |

**Dua belas kebutuhan.** Nomor 1–11 adalah prasyarat yang diturunkan dari rantai;
nomor 12 adalah tujuannya, sehingga dicantumkan terpisah agar tidak terbaca seolah
ikut diturunkan.

## 6. Yang tidak muncul, dan mengapa

Bagian ini sama pentingnya dengan bagian 5: ia membuktikan penurunan dilakukan, bukan
daftar disalin dari aplikasi.

| Tidak muncul | Alasan |
|---|---|
| Kelola Sub-CPMK dan pertemuan | nilai CPL tidak melewatinya; asesmen menempel pada RPS, bukan pada pertemuan |
| Kelola rubrik | memeriksa kewajaran nilai, tidak mengubah angka capaian |
| Penugasan dosen pengampu ke kelas | menentukan **hak akses**, bukan angka — tidak pernah disebut `services.py`, hanya `permissions.py` |
| Periksa, verifikasi, kembalikan RPS (GPM) | lapisan kendali mutu; angka tetap terbentuk tanpanya |
| CQI | tindak lanjut sesudah pengukuran |
| Impor workbook historis | jalur data kedua, bukan bagian jalur CPMK |
| Rekomendasi AI, ekspor laporan | tidak memengaruhi angka capaian |
| Kelola program studi | ujung rantai (rantai 17), diperlakukan sebagai data awal di luar batas sistem |

Seluruhnya tetap ada di dalam aplikasi. Yang dinyatakan di sini hanyalah bahwa mereka
bukan prasyarat terbentuknya sasaran, sehingga berada di luar lingkup inti.

## 7. Temuan yang perlu dibahas

1. **Kebutuhan 5 dan 6 belum punya aktor yang pasti.** Rantai menuntut kelas dibuka dan
   mahasiswa didaftarkan, tetapi basis data tidak merekam siapa yang berwenang. Untuk
   sementara dilekatkan pada Kaprodi dan perlu dikonfirmasi.
2. **Sasaran tidak diawetkan.** Nilai CPL mahasiswa dihitung ulang setiap halaman dibuka
   dan tidak disimpan, padahal angka sejenis tersimpan pada jalur workbook. Perlu
   diputuskan: dicatat sebagai batasan, atau diusulkan sebagai perbaikan.
3. **Dua model perhitungan masih hidup berdampingan.** Halaman detail mahasiswa memakai
   model poin; dashboard dan matriks jalur CPMK masih memakai faktor mata kuliah.
   Sebaiknya diselesaikan sebelum diagram berikutnya dibuat.
