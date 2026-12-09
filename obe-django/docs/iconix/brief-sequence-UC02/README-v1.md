# Brief: gambar sequence diagram UC-02 — Kelola mata kuliah kurikulum

Tugasmu hanya **menggambar**. Isi diagram (objek, pesan, urutan, label) sudah final dan sudah diperiksa terhadap aturan ICONIX (Rosenberg) dan terhadap kode. **Jangan menambah, menghapus, atau mengganti nama apa pun.** Kalau ada yang tidak jelas, tanyakan, jangan menebak.

Ini sequence diagram kedua milik Kaprodi, kelanjutan dari robustness diagram 2. Bahan acuannya:
- `../brief-robustness-UC02/README.md`: daftar lengkap elemen robustness diagram 2. Nama objek di sequence harus sama persis dengan nama di sana.
- `referensi-robustness-2-langkah2.png` di folder ini: gambar robustness diagram 2, potongan Langkah 2.
- `../brief-sequence-UC01/README.md`: sequence diagram 1. **Pakai notasi dan gaya yang sama persis.** Sequence ini hanya lebih panjang karena punya dua langkah.

---

## 1. Hasil yang diminta

- Satu diagram, kanvas putih, kira-kira **2250 × 1680 px**.
- Ekspor **PNG** dengan nama `04-sequence-UC02.png`, dan simpan file sumbernya dengan nama yang sama (misalnya `.drawio`, `.pen`, atau `.puml`).
- Simpan di `obe-django/docs/iconix/`.

## 2. Cara membaca robustness menjadi sequence

Ini aturan ICONIX yang dipakai untuk menyusun isi diagram. Kamu tidak perlu menerapkannya sendiri, cukup gambar sesuai bagian 4 sampai 6.

| Di robustness diagram 2 | Menjadi apa di sequence |
|---|---|
| Aktor Kaprodi (digambar 2 kali) | **1** lifeline Kaprodi |
| Boundary Form Mata Kuliah, Form Penempatan Mata Kuliah, Daftar Mata Kuliah, Daftar Mata Kuliah Kurikulum | Lifeline |
| Entity Program, Course (digambar 2 kali), Curriculum, CurriculumCourse | Lifeline, Course cukup **1** |
| Control Validasi isian mata kuliah | **Pesan** 2 dan 3 |
| Control Periksa aturan mata kuliah | **Pesan** 4 |
| Control Simpan mata kuliah | **Pesan** 5 |
| Control Validasi isian penempatan | **Pesan** 10, 11, dan 12 |
| Control Periksa aturan penempatan | **Pesan** 13 |
| Control Simpan penempatan | **Pesan** 14 |

**Control tidak pernah menjadi lifeline.** Diagram ini hanya berisi aktor, boundary, dan entity. Satu-satunya orang di diagram adalah Kaprodi.

## 3. Notasi

Sama dengan sequence diagram 1, ditambah pemisah langkah:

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

## 4. Lifeline (9 objek, kiri ke kanan)

Urutannya mengikuti jenis, seperti robustness: aktor, form, entity, lalu halaman daftar.

| ID | Simbol | Nama | Baris kedua | x |
|---|---|---|---|---|
| L1 | Aktor | Kaprodi | — | 480 |
| L2 | Boundary | Form Mata Kuliah | (DomainForm) | 660 |
| L3 | Boundary | Form Penempatan ↵ Mata Kuliah | (DomainForm) | 840 |
| L4 | Entity | Program | — | 1020 |
| L5 | Entity | Course | — | 1200 |
| L6 | Entity | Curriculum | — | 1380 |
| L7 | Entity | CurriculumCourse | — | 1560 |
| L8 | Boundary | Daftar Mata Kuliah | (halaman daftar) | 1740 |
| L9 | Boundary | Daftar Mata Kuliah ↵ Kurikulum | (halaman daftar) | 1920 |

Kepala lifeline sejajar di y ≈ 110. Lifeline berakhir di y ≈ 1600. Lingkaran entity dibuat sekitar 110 × 80 px supaya "CurriculumCourse" muat di dalamnya dengan huruf 12 px.

## 5. Teks use case di margin kiri

Tulis di kolom x = 30 sampai 400, Arial/Helvetica 11 px, rata kiri, sejajar dengan pesan yang menjalankannya. Judul "Alur utama" dan "Alur alternatif" dicetak tebal.

| Teks (tulis persis) | Sejajar dengan pesan |
|---|---|
| **Alur utama** | di atas teks nomor 1 |
| 1. Kaprodi membuka Form Mata Kuliah, mengisi program, kode, nama, dan SKS, lalu menekan Simpan. | 1 |
| 2. Sistem memvalidasi isian dan memastikan program studi terdaftar. | 2–3 |
| 3. Sistem memeriksa bahwa kode mata kuliah belum dipakai di program studi itu. | 4 |
| 4. Sistem menyimpan mata kuliah baru dan menampilkan Daftar Mata Kuliah. | 5–7 |
| **Alur alternatif** | di atas teks A1 |
| A1. Isian tidak lengkap, program tidak terdaftar, atau kode sudah dipakai: sistem menampilkan ulang form dengan pesan galat. | 8 |
| **Alur utama (lanjutan)** | di atas teks nomor 5 |
| 5. Kaprodi membuka Form Penempatan Mata Kuliah, memilih kurikulum dan mata kuliah, mengisi semester, lalu menekan Simpan. | 9 |
| 6. Sistem memvalidasi isian dan memastikan kurikulum dan mata kuliah ada. | 10–12 |
| 7. Sistem memeriksa bahwa mata kuliah belum ada di kurikulum itu. | 13 |
| 8. Sistem menyimpan penempatan dan menampilkan Daftar Mata Kuliah Kurikulum. | 14–16 |
| **Alur alternatif** | di atas teks A2 |
| A2. Isian tidak lengkap, kurikulum atau mata kuliah tidak ada, atau mata kuliah sudah ada di kurikulum itu: sistem menampilkan ulang form dengan pesan galat. | 17 |
| A3. Penyimpanan gagal: lihat catatan pada pesan 5 dan 14. | di bawah A2 |

## 6. Pesan (17 pesan, urut dari atas ke bawah)

Tanda `↵` berarti pindah baris. Nilai y adalah perkiraan; jarak antarpesan boleh disesuaikan asal urutannya sama.

### Pemisah: "Langkah 1 — Daftarkan mata kuliah" di y ≈ 200

| # | Dari | Ke | Jenis | Label (tulis persis, dengan nomornya) | y |
|---|---|---|---|---|---|
| 1 | Kaprodi | Form Mata Kuliah | biasa | 1. isi program, kode, nama, ↵ SKS; klik Simpan | 250 |
| 2 | Form Mata Kuliah | Form Mata Kuliah | ke diri sendiri | 2. is_valid(), clean(): ↵ validasi isian | 320 |
| 3 | Form Mata Kuliah | Program | biasa | 3. get(program_id): ↵ cek prodi terdaftar | 390 |
| 4 | Form Mata Kuliah | Course | biasa | 4. full_clean(), validate_unique(): ↵ cek kode belum dipakai di prodi ini | 460 |
| 5 | Form Mata Kuliah | Course | biasa | 5. save(): ↵ simpan mata kuliah baru | 560 |
| 6 | Form Mata Kuliah | Daftar Mata Kuliah | biasa | 6. buka daftar + pesan berhasil | 630 |
| 7 | Daftar Mata Kuliah | Kaprodi | biasa | 7. tampilkan konfirmasi | 690 |
| 8 | Form Mata Kuliah | Kaprodi | biasa | 8. tampilkan ulang form ↵ dengan pesan galat | 780 |

**Fragmen `alt` pertama**
- Bingkai dari y ≈ 510 sampai y ≈ 820, lebar dari x ≈ 440 sampai x ≈ 1970.
- Bagian atas (pesan 5–7), syarat: `[isian valid]`
- Garis pemisah putus-putus di y ≈ 730.
- Bagian bawah (pesan 8), syarat: `[isian / program tidak valid, atau kode sudah dipakai]`

### Pemisah: "Langkah 2 — Tempatkan mata kuliah pada kurikulum" di y ≈ 880

| # | Dari | Ke | Jenis | Label (tulis persis, dengan nomornya) | y |
|---|---|---|---|---|---|
| 9 | Kaprodi | Form Penempatan Mata Kuliah | biasa | 9. isi kurikulum, mata kuliah, ↵ semester; klik Simpan | 930 |
| 10 | Form Penempatan Mata Kuliah | Form Penempatan Mata Kuliah | ke diri sendiri | 10. is_valid(), clean(): ↵ validasi isian | 1000 |
| 11 | Form Penempatan Mata Kuliah | Curriculum | biasa | 11. get(curriculum_id): ↵ cek kurikulum ada | 1070 |
| 12 | Form Penempatan Mata Kuliah | Course | biasa | 12. get(course_id): ↵ cek mata kuliah ada | 1130 |
| 13 | Form Penempatan Mata Kuliah | CurriculumCourse | biasa | 13. full_clean(), validate_unique(): ↵ cek mata kuliah belum ada di kurikulum ini | 1200 |
| 14 | Form Penempatan Mata Kuliah | CurriculumCourse | biasa | 14. save(): ↵ simpan penempatan | 1300 |
| 15 | Form Penempatan Mata Kuliah | Daftar Mata Kuliah Kurikulum | biasa | 15. buka daftar + pesan berhasil | 1370 |
| 16 | Daftar Mata Kuliah Kurikulum | Kaprodi | biasa | 16. tampilkan konfirmasi | 1430 |
| 17 | Form Penempatan Mata Kuliah | Kaprodi | biasa | 17. tampilkan ulang form ↵ dengan pesan galat | 1520 |

**Fragmen `alt` kedua**
- Bingkai dari y ≈ 1250 sampai y ≈ 1560, lebar dari x ≈ 440 sampai x ≈ 1970.
- Bagian atas (pesan 14–16), syarat: `[isian valid]`
- Garis pemisah putus-putus di y ≈ 1470.
- Bagian bawah (pesan 17), syarat: `[isian / kurikulum / mata kuliah tidak valid, atau mata kuliah sudah ada di kurikulum ini]`

Pesan 7, 8, 16, dan 17 berjalan dari kanan ke kiri, melintasi lifeline lain. Itu benar; jangan dibelokkan.

### Catatan (2)

Di kolom kanan, sekitar x 2000–2230, tanpa garis penghubung (lifeline yang dilintasi terlalu banyak). Kalimat pertama menyebut nomor pesannya.

- Catatan 1, sejajar pesan 5 (y ≈ 520–620):
  > Pesan 5: jika save() gagal, transaksi dibatalkan dan Django menampilkan halaman galat umum, bukan form dengan pesan galat.
- Catatan 2, sejajar pesan 14 (y ≈ 1260–1360):
  > Pesan 14: jika save() gagal, transaksi dibatalkan dan Django menampilkan halaman galat umum, bukan form dengan pesan galat.

## 7. Larangan

1. **Jangan menambah lifeline selain 9 lifeline di bagian 4.** Tidak ada lifeline "Admin", "Controller", "Sistem", "Database", "Server", atau "Validator".
2. **Jangan menjadikan control robustness sebagai lifeline.** Validasi isian, Periksa aturan, dan Simpan (mata kuliah maupun penempatan) menjadi pesan.
3. **Jangan menggambar Kaprodi atau Course dua kali.** Di sequence, satu objek cukup satu lifeline.
4. **Kaprodi hanya bertukar pesan dengan boundary.** Pesan dari atau ke Kaprodi hanya 1, 7, 8, 9, 16, dan 17.
5. **Jangan menambah pesan dari Daftar Mata Kuliah ke Form Penempatan.** Langkah 2 dimulai oleh Kaprodi (pesan 9).
6. **Jangan menambah aturan** seperti "SKS > 0" atau "semester 1–8". Aturan itu tidak ada di kode.
7. **Jangan menambah langkah login atau cek hak akses.**
8. **Jangan mengubah nama method.** Tulis persis: `is_valid()`, `clean()`, `get(program_id)`, `get(curriculum_id)`, `get(course_id)`, `full_clean()`, `validate_unique()`, `save()`.
9. **Jangan memberi warna** dan jangan memberi judul besar di kanvas. Cukup dua pemisah langkah.

## 8. Cek sebelum menyerahkan

- [ ] 9 lifeline: 1 aktor, 4 boundary, 4 entity, urutan kiri ke kanan sesuai bagian 4.
- [ ] Tidak ada lifeline bersimbol control.
- [ ] Nama lifeline sama persis dengan robustness diagram 2.
- [ ] 17 pesan bernomor 1–17, urut dari atas ke bawah, semuanya garis utuh dengan kepala panah terisi.
- [ ] Pesan 2 dan 10 berupa pesan ke diri sendiri.
- [ ] 2 pemisah langkah dengan judul yang benar.
- [ ] 2 fragmen `alt`, masing-masing dua bagian dengan syaratnya.
- [ ] 2 catatan di kolom kanan.
- [ ] Teks use case di margin kiri, sejajar dengan pesannya.
- [ ] "CurriculumCourse" terbaca utuh di dalam lingkarannya.
- [ ] PNG terbaca jelas saat diperbesar 100%.

## 9. Referensi (PlantUML)

Kalau kamu memakai PlantUML, mulai dari kode ini. Teks use case ditaruh sebagai catatan di kiri Kaprodi. Kalau kamu memakai alat gambar lain, pakai kode ini hanya untuk mengecek urutan pesan.

```plantuml
@startuml 04-sequence-UC02
' Sequence diagram -- ICONIX langkah 3
' Use case: UC-02 Kelola mata kuliah kurikulum (K-02 + K-03)
' Dari robustness diagram 2: setiap control menjadi pesan, bukan lifeline
skinparam shadowing false
skinparam monochrome true
hide footbox

actor "Kaprodi" as KP
boundary "Form Mata Kuliah\n(DomainForm)" as FM
boundary "Form Penempatan\nMata Kuliah\n(DomainForm)" as FP
entity "Program" as P
entity "Course" as CO
entity "Curriculum" as CU
entity "CurriculumCourse" as CC
boundary "Daftar Mata Kuliah\n(halaman daftar)" as DM
boundary "Daftar Mata Kuliah\nKurikulum\n(halaman daftar)" as DK

== Langkah 1 — Daftarkan mata kuliah ==

note left of KP
  **Alur utama**
  1. Kaprodi membuka Form Mata Kuliah,
  mengisi program, kode, nama, dan SKS,
  lalu menekan Simpan.
end note
KP -> FM : 1. isi program, kode, nama,\nSKS; klik Simpan

note left of KP
  2. Sistem memvalidasi isian dan
  memastikan program studi terdaftar.
end note
FM -> FM : 2. is_valid(), clean():\nvalidasi isian
FM -> P : 3. get(program_id):\ncek prodi terdaftar

note left of KP
  3. Sistem memeriksa bahwa kode mata kuliah
  belum dipakai di program studi itu.
end note
FM -> CO : 4. full_clean(), validate_unique():\ncek kode belum dipakai di prodi ini

alt isian valid
  note left of KP
    4. Sistem menyimpan mata kuliah baru dan
    menampilkan Daftar Mata Kuliah.
  end note
  FM -> CO : 5. save():\nsimpan mata kuliah baru
  note right of DK
    Pesan 5: jika save() gagal, transaksi
    dibatalkan dan Django menampilkan halaman
    galat umum, bukan form dengan pesan galat.
  end note
  FM -> DM : 6. buka daftar + pesan berhasil
  DM -> KP : 7. tampilkan konfirmasi
else isian / program tidak valid, atau kode sudah dipakai
  note left of KP
    **Alur alternatif**
    A1. Isian tidak lengkap, program tidak
    terdaftar, atau kode sudah dipakai: sistem
    menampilkan ulang form dengan pesan galat.
  end note
  FM -> KP : 8. tampilkan ulang form\ndengan pesan galat
end

== Langkah 2 — Tempatkan mata kuliah pada kurikulum ==

note left of KP
  **Alur utama (lanjutan)**
  5. Kaprodi membuka Form Penempatan Mata Kuliah,
  memilih kurikulum dan mata kuliah, mengisi
  semester, lalu menekan Simpan.
end note
KP -> FP : 9. isi kurikulum, mata kuliah,\nsemester; klik Simpan

note left of KP
  6. Sistem memvalidasi isian dan memastikan
  kurikulum dan mata kuliah ada.
end note
FP -> FP : 10. is_valid(), clean():\nvalidasi isian
FP -> CU : 11. get(curriculum_id):\ncek kurikulum ada
FP -> CO : 12. get(course_id):\ncek mata kuliah ada

note left of KP
  7. Sistem memeriksa bahwa mata kuliah
  belum ada di kurikulum itu.
end note
FP -> CC : 13. full_clean(), validate_unique():\ncek mata kuliah belum ada di kurikulum ini

alt isian valid
  note left of KP
    8. Sistem menyimpan penempatan dan
    menampilkan Daftar Mata Kuliah Kurikulum.
  end note
  FP -> CC : 14. save():\nsimpan penempatan
  note right of DK
    Pesan 14: jika save() gagal, transaksi
    dibatalkan dan Django menampilkan halaman
    galat umum, bukan form dengan pesan galat.
  end note
  FP -> DK : 15. buka daftar + pesan berhasil
  DK -> KP : 16. tampilkan konfirmasi
else isian / kurikulum / mata kuliah tidak valid, atau mata kuliah sudah ada di kurikulum ini
  note left of KP
    **Alur alternatif**
    A2. Isian tidak lengkap, kurikulum atau mata
    kuliah tidak ada, atau mata kuliah sudah ada di
    kurikulum itu: sistem menampilkan ulang form
    dengan pesan galat.
    A3. Penyimpanan gagal: lihat catatan pada
    pesan 5 dan 14.
  end note
  FP -> KP : 17. tampilkan ulang form\ndengan pesan galat
end
@enduml
```

## 10. Dasar isi (sekadar info, jangan diubah)

- **Robustness diagram 2** (`../brief-robustness-UC02/README.md`): dua langkah, masing-masing Form → Validasi isian → Periksa aturan → Simpan → Daftar, dengan tiga alur gagal per langkah.
- **Teks use case** (`02-spesifikasi-use-case.md`, UC-02):
  1. Kaprodi mendaftarkan mata kuliah (kode, nama, SKS).
  2. Kaprodi menempatkan mata kuliah itu pada kurikulum dan semester tertentu.
- **Apa yang ada di balik lifeline form.** Di kode, kedua form adalah halaman Django Admin. Pemrosesannya dikerjakan dua kelas, dan di diagram keduanya disatukan ke lifeline form supaya tidak muncul lifeline yang terbaca seperti role:
  - `DomainForm` (`obe/admin.py:40`) menjalankan `is_valid()` dan `clean()`. `is_valid()` juga mencari setiap kolom relasi ke tabelnya (`program` ke `Program`, `curriculum` ke `Curriculum`, `course` ke `Course`), lalu memanggil `full_clean()` dan `validate_unique()` milik model.
  - `DomainAdmin.save_model()` (`obe/admin.py:73`) memanggil `full_clean()` sekali lagi, lalu `save()`. Setelah itu Django mengarahkan ke halaman daftar dengan pesan berhasil. Seluruh proses dibungkus `transaction.atomic`.
- **Aturan yang benar-benar ada di kode** (`obe/models.py`):
  - `Course` (baris 166): `program` + `code` unik.
  - `CurriculumCourse` (baris 179): `curriculum` + `course` unik. Kolom `semester` wajib diisi, tanpa batas nilai.
- **Sengaja tidak digambar:**
  - Cek `has_add_permission`. Saat ini hanya superuser yang lolos.
  - `log_addition`.
  - Pemanggilan `full_clean()` kedua di `save_model()`.
