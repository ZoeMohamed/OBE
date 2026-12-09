# Brief: gambar sequence diagram UC-04 — Petakan CPL–mata kuliah beserta bobot

Tugasmu hanya **menggambar**. Isi diagram (objek, pesan, urutan, label) sudah final dan sudah diperiksa terhadap aturan ICONIX (Rosenberg) dan terhadap kode. **Jangan menambah, menghapus, atau mengganti nama apa pun.** Kalau ada yang tidak jelas, tanyakan, jangan menebak.

Ini sequence diagram milik Kaprodi untuk UC-04, kelanjutan dari robustness diagram UC-04. Bahan acuannya:
- `../brief-robustness-UC04/README.md`: daftar lengkap elemen robustness diagram UC-04. Nama objek di sequence harus sama persis dengan nama di sana.
- `../brief-sequence-UC01/README.md` dan `../brief-sequence-UC02/README.md`: sequence diagram UC-01 dan UC-02. **Pakai notasi dan gaya yang sama persis**, termasuk pemisah langkah dari sequence UC-02.

---

## 1. Hasil yang diminta

- Satu diagram, kanvas putih, kira-kira **1950 × 1700 px**.
- Ekspor **PNG** dengan nama `04-sequence-UC04.png`, dan simpan file sumbernya dengan nama yang sama (misalnya `.drawio`, `.pen`, atau `.puml`).
- Simpan di `obe-django/docs/iconix/`.

## 2. Cara membaca robustness menjadi sequence

Ini aturan ICONIX yang dipakai untuk menyusun isi diagram. Kamu tidak perlu menerapkannya sendiri, cukup gambar sesuai bagian 4 sampai 6.

| Di robustness diagram UC-04 | Menjadi apa di sequence |
|---|---|
| Aktor Kaprodi (digambar 2 kali) | **1** lifeline Kaprodi |
| Boundary Form Bobot CPL–Mata Kuliah, Form Persetujuan Bobot | Lifeline |
| Boundary Daftar Bobot CPL (digambar 2 kali) | **1** lifeline |
| Entity CurriculumCourse, Cpl | Lifeline |
| Entity CourseCplMap (digambar 2 kali) | **1** lifeline |
| Control Validasi isian bobot | **Pesan** 2, 3, dan 4 |
| Control Periksa aturan bobot | **Pesan** 5 |
| Control Simpan usulan bobot | **Pesan** 6 |
| Control Periksa status bobot | **Pesan** 11 |
| Control Simpan persetujuan | **Pesan** 14 dan 15 |

**Control tidak pernah menjadi lifeline.** Diagram ini hanya berisi aktor, boundary, dan entity. Satu-satunya orang di diagram adalah Kaprodi.

## 3. Notasi

Sama dengan sequence diagram UC-01 dan UC-02:

| Elemen | Bentuk |
|---|---|
| Kepala lifeline | Simbol robustness: aktor (stick figure), boundary (⊢○), entity (○ dengan garis di bawah). Nama di bawah simbol, 12 px tebal. Nama kelas di baris kedua dalam kurung, 11 px biasa. |
| Lifeline | Garis tegak putus-putus dari bawah kepala sampai bawah diagram |
| Pesan | Garis utuh, kepala panah segitiga **terisi** |
| Pesan ke diri sendiri | Garis utuh yang keluar ke kanan sekitar 40 px, turun sekitar 30 px, lalu kembali ke lifeline yang sama |
| Fragmen `alt` | Persegi panjang yang membingkai pesan. Label `alt` di kotak kecil bersudut terpotong di pojok kiri atas. Dua bagian dipisah garis putus-putus mendatar, masing-masing dengan syarat dalam kurung siku di pojok kiri atasnya. |
| Pemisah langkah | Dua garis mendatar rapat (jarak 4 px) selebar semua lifeline, dengan kotak label di tengahnya berisi judul langkah, 12 px tebal |
| Catatan | Persegi panjang dengan pojok kanan atas terlipat |

Gaya:
- Hitam putih, garis 1,5 px, tanpa isi warna, tanpa bayangan.
- Label pesan: Arial/Helvetica 11 px, **di atas** garis pesan, rata tengah, dengan latar putih. Nomor pesan ditulis di depan label.
- Tidak perlu activation bar.

## 4. Lifeline (7 objek, kiri ke kanan)

Urutannya mengikuti jenis, seperti robustness: aktor, form, entity, lalu halaman daftar.

| ID | Simbol | Nama | Baris kedua | x |
|---|---|---|---|---|
| L1 | Aktor | Kaprodi | — | 480 |
| L2 | Boundary | Form Bobot ↵ CPL–Mata Kuliah | (DomainForm) | 680 |
| L3 | Boundary | Form Persetujuan ↵ Bobot | (DomainForm) | 880 |
| L4 | Entity | CurriculumCourse | — | 1080 |
| L5 | Entity | Cpl | — | 1260 |
| L6 | Entity | CourseCplMap | — | 1440 |
| L7 | Boundary | Daftar Bobot CPL | (halaman daftar) | 1640 |

Kepala lifeline sejajar di y ≈ 110. Lifeline berakhir di y ≈ 1630. Lingkaran entity dibuat sekitar 110 × 80 px supaya "CurriculumCourse" dan "CourseCplMap" muat di dalamnya dengan huruf 12 px.

## 5. Teks use case di margin kiri

Tulis di kolom x = 30 sampai 400, Arial/Helvetica 11 px, rata kiri, sejajar dengan pesan yang menjalankannya. Judul "Alur utama" dan "Alur alternatif" dicetak tebal.

| Teks (tulis persis) | Sejajar dengan pesan |
|---|---|
| **Alur utama** | di atas teks nomor 1 |
| 1. Kaprodi membuka Form Bobot CPL–Mata Kuliah, memilih mata kuliah kurikulum dan CPL, mengisi bobot, versi, status usulan, dan alasan, lalu menekan Simpan. | 1 |
| 2. Sistem memvalidasi isian dan memastikan mata kuliah kurikulum dan CPL ada. | 2–4 |
| 3. Sistem memeriksa bahwa bobot lebih dari 0 dan pasangan mata kuliah–CPL belum ada di versi itu. | 5 |
| 4. Sistem menyimpan usulan bobot dan menampilkan Daftar Bobot CPL. | 6–8 |
| **Alur alternatif** | di atas teks A1 |
| A1. Isian tidak lengkap, mata kuliah atau CPL tidak ada, bobot ≤ 0, atau pasangan sudah ada: sistem menampilkan ulang form dengan pesan galat. | 9 |
| **Alur utama (lanjutan)** | di atas teks nomor 5 |
| 5. Kaprodi memilih bobot yang akan disetujui. | 10 |
| 6. Sistem memeriksa bahwa bobot belum Approved. | 11 |
| 7. Kaprodi mengubah status menjadi Approved, lalu menekan Simpan. | 12–13 |
| 8. Sistem menyimpan persetujuan dan menampilkan Daftar Bobot CPL. | 14–17 |
| **Alur alternatif** | di atas teks A2 |
| A2. Bobot sudah Approved: sistem menampilkan bobot dalam bentuk hanya-baca, sehingga tidak bisa diubah. | 18 |
| A3. Penyimpanan gagal: lihat catatan pada pesan 6 dan 15. | di bawah A2 |

## 6. Pesan (18 pesan, urut dari atas ke bawah)

Tanda `↵` berarti pindah baris. Nilai y adalah perkiraan; jarak antarpesan boleh disesuaikan asal urutannya sama.

### Pemisah: "Langkah 1 — Usulkan bobot CPL pada mata kuliah" di y ≈ 200

| # | Dari | Ke | Jenis | Label (tulis persis, dengan nomornya) | y |
|---|---|---|---|---|---|
| 1 | Kaprodi | Form Bobot CPL–Mata Kuliah | biasa | 1. isi mata kuliah kurikulum, CPL, ↵ bobot, versi, status, alasan; klik Simpan | 250 |
| 2 | Form Bobot CPL–Mata Kuliah | Form Bobot CPL–Mata Kuliah | ke diri sendiri | 2. is_valid(), clean(): ↵ validasi isian | 320 |
| 3 | Form Bobot CPL–Mata Kuliah | CurriculumCourse | biasa | 3. get(curriculum_course_id): ↵ cek mata kuliah kurikulum ada | 390 |
| 4 | Form Bobot CPL–Mata Kuliah | Cpl | biasa | 4. get(cpl_id): ↵ cek CPL ada | 450 |
| 5 | Form Bobot CPL–Mata Kuliah | CourseCplMap | biasa | 5. full_clean(), validate_unique(): ↵ cek bobot > 0 dan pasangan belum ada di versi ini | 520 |
| 6 | Form Bobot CPL–Mata Kuliah | CourseCplMap | biasa | 6. save(): ↵ simpan usulan bobot | 620 |
| 7 | Form Bobot CPL–Mata Kuliah | Daftar Bobot CPL | biasa | 7. buka daftar + pesan berhasil | 690 |
| 8 | Daftar Bobot CPL | Kaprodi | biasa | 8. tampilkan konfirmasi | 750 |
| 9 | Form Bobot CPL–Mata Kuliah | Kaprodi | biasa | 9. tampilkan ulang form ↵ dengan pesan galat | 840 |

**Fragmen `alt` pertama**
- Bingkai dari y ≈ 570 sampai y ≈ 880, lebar dari x ≈ 440 sampai x ≈ 1690.
- Bagian atas (pesan 6–8), syarat: `[isian valid]`
- Garis pemisah putus-putus di y ≈ 790.
- Bagian bawah (pesan 9), syarat: `[isian / mata kuliah / CPL tidak valid, bobot ≤ 0, atau pasangan sudah ada]`

### Pemisah: "Langkah 2 — Setujui bobot" di y ≈ 940

| # | Dari | Ke | Jenis | Label (tulis persis, dengan nomornya) | y |
|---|---|---|---|---|---|
| 10 | Kaprodi | Form Persetujuan Bobot | biasa | 10. pilih bobot | 990 |
| 11 | Form Persetujuan Bobot | CourseCplMap | biasa | 11. get(id): ↵ ambil bobot, cek belum Approved | 1060 |
| 12 | Form Persetujuan Bobot | Kaprodi | biasa | 12. tampilkan form ubah | 1160 |
| 13 | Kaprodi | Form Persetujuan Bobot | biasa | 13. ubah status menjadi ↵ Approved; klik Simpan | 1220 |
| 14 | Form Persetujuan Bobot | Form Persetujuan Bobot | ke diri sendiri | 14. is_valid(), clean(): ↵ validasi isian | 1290 |
| 15 | Form Persetujuan Bobot | CourseCplMap | biasa | 15. save(): ↵ status = Approved | 1360 |
| 16 | Form Persetujuan Bobot | Daftar Bobot CPL | biasa | 16. buka daftar + pesan berhasil | 1420 |
| 17 | Daftar Bobot CPL | Kaprodi | biasa | 17. tampilkan konfirmasi | 1480 |
| 18 | Form Persetujuan Bobot | Kaprodi | biasa | 18. tampilkan bobot hanya-baca, ↵ tidak bisa diubah | 1560 |

**Fragmen `alt` kedua**
- Bingkai dari y ≈ 1110 sampai y ≈ 1590, lebar dari x ≈ 440 sampai x ≈ 1690.
- Bagian atas (pesan 12–17), syarat: `[bobot belum Approved]`
- Garis pemisah putus-putus di y ≈ 1510.
- Bagian bawah (pesan 18), syarat: `[bobot sudah Approved]`

Pesan 8, 9, 12, 17, dan 18 berjalan dari kanan ke kiri, melintasi lifeline lain. Itu benar; jangan dibelokkan.

### Catatan (2)

Di kolom kanan, sekitar x 1700–1930, tanpa garis penghubung. Kalimat pertama menyebut nomor pesannya.

- Catatan 1, sejajar pesan 6 (y ≈ 580–680):
  > Pesan 6: jika save() gagal, transaksi dibatalkan dan Django menampilkan halaman galat umum, bukan form dengan pesan galat.
- Catatan 2, sejajar pesan 15 (y ≈ 1320–1420):
  > Pesan 15: jika save() gagal, transaksi dibatalkan dan Django menampilkan halaman galat umum, bukan form dengan pesan galat.

## 7. Larangan

1. **Jangan menambah lifeline selain 7 lifeline di bagian 4.** Tidak ada lifeline "Admin", "Controller", "Sistem", "Database", "Server", atau "Validator".
2. **Jangan menjadikan control robustness sebagai lifeline.** Validasi isian, Periksa aturan, Simpan usulan, Periksa status, dan Simpan persetujuan menjadi pesan.
3. **Jangan menggambar Kaprodi, Daftar Bobot CPL, atau CourseCplMap dua kali.** Di sequence, satu objek cukup satu lifeline.
4. **Kaprodi hanya bertukar pesan dengan boundary.** Pesan dari atau ke Kaprodi hanya 1, 8, 9, 10, 12, 13, 17, dan 18.
5. **Jangan menambah pesan dari Daftar Bobot CPL ke Form Persetujuan Bobot.** Langkah 2 dimulai oleh Kaprodi (pesan 10).
6. **Jangan menambah aturan** seperti "total bobot per CPL = 1", "bobot maksimal 1", atau "CPL harus dari kurikulum yang sama". Aturan itu tidak ada di kode.
7. **Jangan menambah langkah menghitung capaian** atau catatan "hanya bobot Approved yang dihitung". Itu milik UC-09.
8. **Jangan menambah langkah login atau cek hak akses.**
9. **Jangan mengubah nama method.** Tulis persis: `is_valid()`, `clean()`, `get(curriculum_course_id)`, `get(cpl_id)`, `get(id)`, `full_clean()`, `validate_unique()`, `save()`.
10. **Jangan memberi warna** dan jangan memberi judul besar di kanvas. Cukup dua pemisah langkah.

## 8. Cek sebelum menyerahkan

- [ ] 7 lifeline: 1 aktor, 3 boundary, 3 entity, urutan kiri ke kanan sesuai bagian 4.
- [ ] Tidak ada lifeline bersimbol control.
- [ ] Nama lifeline sama persis dengan robustness diagram UC-04.
- [ ] 18 pesan bernomor 1–18, urut dari atas ke bawah, semuanya garis utuh dengan kepala panah terisi.
- [ ] Pesan 2 dan 14 berupa pesan ke diri sendiri.
- [ ] 2 pemisah langkah dengan judul yang benar.
- [ ] 2 fragmen `alt`, masing-masing dua bagian dengan syaratnya.
- [ ] 2 catatan di kolom kanan.
- [ ] Teks use case di margin kiri, sejajar dengan pesannya.
- [ ] "CurriculumCourse" dan "CourseCplMap" terbaca utuh di dalam lingkarannya.
- [ ] PNG terbaca jelas saat diperbesar 100%.

## 9. Referensi (PlantUML)

Kalau kamu memakai PlantUML, mulai dari kode ini. Teks use case ditaruh sebagai catatan di kiri Kaprodi. Kalau kamu memakai alat gambar lain, pakai kode ini hanya untuk mengecek urutan pesan.

```plantuml
@startuml 04-sequence-UC04
' Sequence diagram -- ICONIX langkah 3
' Use case: UC-04 Petakan CPL-mata kuliah beserta bobot (K-05)
' Dari robustness diagram UC-04: setiap control menjadi pesan, bukan lifeline
skinparam shadowing false
skinparam monochrome true
hide footbox

actor "Kaprodi" as KP
boundary "Form Bobot\nCPL--Mata Kuliah\n(DomainForm)" as FB
boundary "Form Persetujuan\nBobot\n(DomainForm)" as FP
entity "CurriculumCourse" as CC
entity "Cpl" as CP
entity "CourseCplMap" as M
boundary "Daftar Bobot CPL\n(halaman daftar)" as D

== Langkah 1 — Usulkan bobot CPL pada mata kuliah ==

note left of KP
  **Alur utama**
  1. Kaprodi membuka Form Bobot CPL-Mata Kuliah,
  memilih mata kuliah kurikulum dan CPL, mengisi
  bobot, versi, status usulan, dan alasan,
  lalu menekan Simpan.
end note
KP -> FB : 1. isi mata kuliah kurikulum, CPL,\nbobot, versi, status, alasan; klik Simpan

note left of KP
  2. Sistem memvalidasi isian dan memastikan
  mata kuliah kurikulum dan CPL ada.
end note
FB -> FB : 2. is_valid(), clean():\nvalidasi isian
FB -> CC : 3. get(curriculum_course_id):\ncek mata kuliah kurikulum ada
FB -> CP : 4. get(cpl_id):\ncek CPL ada

note left of KP
  3. Sistem memeriksa bahwa bobot lebih dari 0
  dan pasangan mata kuliah-CPL belum ada
  di versi itu.
end note
FB -> M : 5. full_clean(), validate_unique():\ncek bobot > 0 dan pasangan belum ada di versi ini

alt isian valid
  note left of KP
    4. Sistem menyimpan usulan bobot dan
    menampilkan Daftar Bobot CPL.
  end note
  FB -> M : 6. save():\nsimpan usulan bobot
  note right of D
    Pesan 6: jika save() gagal, transaksi
    dibatalkan dan Django menampilkan halaman
    galat umum, bukan form dengan pesan galat.
  end note
  FB -> D : 7. buka daftar + pesan berhasil
  D -> KP : 8. tampilkan konfirmasi
else isian / mata kuliah / CPL tidak valid, bobot <= 0, atau pasangan sudah ada
  note left of KP
    **Alur alternatif**
    A1. Isian tidak lengkap, mata kuliah atau CPL
    tidak ada, bobot <= 0, atau pasangan sudah ada:
    sistem menampilkan ulang form dengan pesan galat.
  end note
  FB -> KP : 9. tampilkan ulang form\ndengan pesan galat
end

== Langkah 2 — Setujui bobot ==

note left of KP
  **Alur utama (lanjutan)**
  5. Kaprodi memilih bobot yang akan disetujui.
end note
KP -> FP : 10. pilih bobot

note left of KP
  6. Sistem memeriksa bahwa bobot
  belum Approved.
end note
FP -> M : 11. get(id):\nambil bobot, cek belum Approved

alt bobot belum Approved
  note left of KP
    7. Kaprodi mengubah status menjadi
    Approved, lalu menekan Simpan.
  end note
  FP -> KP : 12. tampilkan form ubah
  KP -> FP : 13. ubah status menjadi\nApproved; klik Simpan
  note left of KP
    8. Sistem menyimpan persetujuan dan
    menampilkan Daftar Bobot CPL.
  end note
  FP -> FP : 14. is_valid(), clean():\nvalidasi isian
  FP -> M : 15. save():\nstatus = Approved
  note right of D
    Pesan 15: jika save() gagal, transaksi
    dibatalkan dan Django menampilkan halaman
    galat umum, bukan form dengan pesan galat.
  end note
  FP -> D : 16. buka daftar + pesan berhasil
  D -> KP : 17. tampilkan konfirmasi
else bobot sudah Approved
  note left of KP
    **Alur alternatif**
    A2. Bobot sudah Approved: sistem menampilkan
    bobot dalam bentuk hanya-baca, sehingga
    tidak bisa diubah.
    A3. Penyimpanan gagal: lihat catatan pada
    pesan 6 dan 15.
  end note
  FP -> KP : 18. tampilkan bobot hanya-baca,\ntidak bisa diubah
end
@enduml
```

## 10. Dasar isi (sekadar info, jangan diubah)

- **Robustness diagram UC-04** (`../brief-robustness-UC04/README.md`):
  - Langkah 1: Form Bobot → Validasi isian bobot → Periksa aturan bobot → Simpan usulan bobot → Daftar Bobot CPL, dengan tiga alur gagal.
  - Langkah 2: Form Persetujuan Bobot → Periksa status bobot → Simpan persetujuan → Daftar Bobot CPL, dengan dua alur gagal.
- **Teks use case** (`02-spesifikasi-use-case.md`, UC-04):
  1. Kaprodi memilih pasangan CPL dan mata kuliah.
  2. Kaprodi mengisi bobot kontribusi dan alasannya.
  3. Sistem menyimpan pemetaan berstatus usulan.
  4. Kaprodi menyetujui pemetaan sehingga berstatus `Approved`.
- **Apa yang ada di balik lifeline form.** Di kode, kedua form adalah halaman Django Admin. Pemrosesannya dikerjakan dua kelas, dan di diagram keduanya disatukan ke lifeline form supaya tidak muncul lifeline yang terbaca seperti role:
  - `DomainForm` (`obe/admin.py:40`) menjalankan `is_valid()` dan `clean()`. `is_valid()` juga mencari kolom relasi ke tabelnya, lalu memanggil `full_clean()` dan `validate_unique()` milik model. Di Django 5.2, `full_clean()` ini juga memeriksa CheckConstraint, jadi bobot ≤ 0 ditolak dengan pesan galat di form.
  - `DomainAdmin` (`obe/admin.py:50`) mengambil baris yang dipilih (pesan 11). Ia juga memeriksa status lewat `frozen()` (`obe/admin.py:55`): `course_cpl_map` termasuk `VERSIONED` (`obe/admin.py:18`), jadi baris berstatus `Approved` dikunci. Penyimpanan dilakukan lewat `save_model()` (`obe/admin.py:73`), yang memanggil `full_clean()` lalu `save()`.
- **Aturan `CourseCplMap`** (`obe/models.py:202`):
  - Semua kolom wajib, termasuk `rationale`.
  - `contribution > 0`.
  - `curriculum_course` + `cpl` + `version` unik.
  - `status` berupa teks bebas.
- **Langkah 2 di kode:** tidak ada tombol "Setujui" tersendiri. Kaprodi membuka baris yang sama, mengubah `status` menjadi `Approved`, lalu menyimpan. Kalau baris sudah dikunci, semua kolom tampil hanya-baca tanpa tombol Simpan (`get_readonly_fields`, `has_change_permission` di `obe/admin.py:64–66`).
- **Sengaja tidak digambar:**
  - Cek hak akses superuser.
  - Penolakan 403 kalau form dikirim paksa untuk bobot yang sudah `Approved`.
  - `log_addition` dan `log_change`.
  - Pemanggilan `full_clean()` kedua di `save_model()`.
  - Alur galat validasi di langkah 2. Robustness diagram UC-04 tidak memuatnya, karena saat persetujuan isian lain tidak diubah.
