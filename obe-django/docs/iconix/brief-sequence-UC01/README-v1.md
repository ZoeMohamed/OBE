# Brief: gambar sequence diagram UC-01 — Tambah Kurikulum

Tugasmu hanya **menggambar**. Isi diagram (objek, pesan, urutan, label) sudah final dan sudah diperiksa terhadap aturan ICONIX (Rosenberg) dan terhadap kode. **Jangan menambah, menghapus, atau mengganti nama apa pun.** Kalau ada yang tidak jelas, tanyakan, jangan menebak.

Ini sequence diagram pertama milik Kaprodi. Sequence diagram ini adalah kelanjutan dari robustness diagram 1, yang ada di folder ini sebagai `referensi-robustness-1.png`. Nama objek harus sama persis dengan nama di robustness itu.

---

## 1. Hasil yang diminta

- Satu diagram, kanvas putih, kira-kira **1800 × 900 px** (landscape).
- Ekspor **PNG** dengan nama `04-sequence-UC01.png`, dan simpan file sumbernya dengan nama yang sama (misalnya `.drawio`, `.pen`, atau `.puml`).
- Simpan di `obe-django/docs/iconix/`.

## 2. Cara membaca robustness menjadi sequence

Ini aturan ICONIX yang dipakai untuk menyusun isi diagram. Kamu tidak perlu menerapkannya sendiri, cukup gambar sesuai bagian 4 sampai 6.

| Di robustness diagram 1 | Menjadi apa di sequence |
|---|---|
| Aktor Kaprodi (digambar 2 kali) | **1** lifeline Kaprodi |
| Boundary Form Tambah Kurikulum, Daftar Kurikulum | Lifeline |
| Entity Program, Curriculum | Lifeline |
| Control Validasi isian | **Pesan** 2 dan 3 |
| Control Periksa aturan model | **Pesan** 4 |
| Control Simpan | **Pesan** 5 |

**Control tidak pernah menjadi lifeline.** Diagram ini hanya berisi aktor, boundary, dan entity. Satu-satunya orang di diagram adalah Kaprodi.

## 3. Notasi

| Elemen | Bentuk |
|---|---|
| Kepala lifeline | Simbol robustness yang sama dengan diagram 1: aktor (stick figure), boundary (⊢○), entity (○ dengan garis di bawah). Nama di bawah simbol, 12 px tebal. Nama kelas di baris kedua dalam kurung, 11 px biasa. |
| Lifeline | Garis tegak putus-putus dari bawah kepala sampai bawah diagram |
| Pesan | Garis utuh, kepala panah segitiga **terisi** |
| Pesan ke diri sendiri | Garis utuh yang keluar ke kanan sekitar 40 px, turun sekitar 30 px, lalu kembali ke lifeline yang sama |
| Fragmen `alt` | Persegi panjang yang membingkai pesan 5 sampai 8. Label `alt` di kotak kecil bersudut terpotong di pojok kiri atas. Dua bagian dipisah garis putus-putus mendatar, masing-masing dengan syarat dalam kurung siku di pojok kiri atasnya. |
| Catatan | Persegi panjang dengan pojok kanan atas terlipat, dihubungkan ke pesannya dengan garis putus-putus tipis |

Gaya:
- Hitam putih, garis 1,5 px, tanpa isi warna, tanpa bayangan.
- Label pesan: Arial/Helvetica 11 px, **di atas** garis pesan, rata tengah, dengan latar putih. Nomor pesan ditulis di depan label (contoh: `3. get(program_id)`).
- Tidak perlu activation bar.

## 4. Lifeline (5 objek, kiri ke kanan)

| ID | Simbol | Nama | Baris kedua | x |
|---|---|---|---|---|
| L1 | Aktor | Kaprodi | — | 480 |
| L2 | Boundary | Form Tambah Kurikulum | (DomainForm) | 720 |
| L3 | Entity | Program | — | 960 |
| L4 | Entity | Curriculum | — | 1200 |
| L5 | Boundary | Daftar Kurikulum | (halaman daftar) | 1440 |

Kepala lifeline sejajar di y ≈ 110. Lifeline berakhir di y ≈ 840.

## 5. Teks use case di margin kiri

Ciri khas sequence diagram ICONIX: teks use case ditulis di margin kiri, sejajar dengan pesan yang menjalankannya. Tulis di kolom x = 30 sampai 400, Arial/Helvetica 11 px, rata kiri. Judul "Alur utama" dan "Alur alternatif" dicetak tebal.

| Teks (tulis persis) | Sejajar dengan pesan |
|---|---|
| **Alur utama** | di atas teks nomor 1 |
| 1. Kaprodi membuka Form Tambah Kurikulum, mengisi program, kode, versi, anggaran poin, dan status, lalu menekan Simpan. | 1 |
| 2. Sistem memvalidasi isian dan memastikan program studi terdaftar. | 2–3 |
| 3. Sistem memeriksa bahwa kombinasi program, kode, dan versi belum dipakai. | 4 |
| 4. Sistem menyimpan kurikulum baru. | 5 |
| 5. Sistem menampilkan Daftar Kurikulum beserta konfirmasi. | 6–7 |
| **Alur alternatif** | di atas teks A1 |
| A1. Isian tidak lengkap atau program tidak terdaftar: sistem menampilkan ulang form dengan pesan galat. | 8 |
| A2. Program, kode, dan versi sudah dipakai: sistem menampilkan ulang form dengan pesan galat. | 8, di bawah A1 |
| A3. Penyimpanan gagal: lihat catatan pada pesan 5. | di bawah A2 |

## 6. Pesan (8 pesan, urut dari atas ke bawah)

Tanda `↵` berarti pindah baris. Nilai y adalah perkiraan; jarak antarpesan boleh disesuaikan asal urutannya sama.

| # | Dari | Ke | Jenis | Label (tulis persis, dengan nomornya) | y |
|---|---|---|---|---|---|
| 1 | Kaprodi | Form Tambah Kurikulum | biasa | 1. isi program, kode, versi, ↵ anggaran poin, status; klik Simpan | 220 |
| 2 | Form Tambah Kurikulum | Form Tambah Kurikulum | ke diri sendiri | 2. is_valid(), clean(): ↵ validasi isian | 290 |
| 3 | Form Tambah Kurikulum | Program | biasa | 3. get(program_id): ↵ cek prodi terdaftar | 360 |
| 4 | Form Tambah Kurikulum | Curriculum | biasa | 4. full_clean(), validate_unique(): ↵ cek program + kode + versi belum dipakai | 440 |
| 5 | Form Tambah Kurikulum | Curriculum | biasa | 5. save(): ↵ simpan kurikulum baru | 540 |
| 6 | Form Tambah Kurikulum | Daftar Kurikulum | biasa | 6. buka daftar + pesan berhasil | 610 |
| 7 | Daftar Kurikulum | Kaprodi | biasa | 7. tampilkan konfirmasi | 670 |
| 8 | Form Tambah Kurikulum | Kaprodi | biasa | 8. tampilkan ulang form ↵ dengan pesan galat | 760 |

Pesan 7 berjalan dari kanan ke kiri, melintasi lifeline lain. Itu benar; jangan dibelokkan.

### Fragmen `alt`

- Bingkai dari y ≈ 490 sampai y ≈ 800, lebar dari x ≈ 440 sampai x ≈ 1490 (mencakup semua lifeline).
- Bagian atas (pesan 5–7), syarat: `[isian valid]`
- Garis pemisah putus-putus di y ≈ 710.
- Bagian bawah (pesan 8), syarat: `[isian / program tidak valid, atau program + kode + versi sudah dipakai]`

### Catatan (1)

Di sebelah kanan lifeline Daftar Kurikulum, sekitar x 1500–1780, y 500–600. Hubungkan dengan garis putus-putus tipis ke ujung pesan 5. Isinya (tulis persis):

> Jika save() gagal, transaksi dibatalkan dan Django menampilkan halaman galat umum. Pesan khusus "Kurikulum gagal disimpan" belum ada di kode.

## 7. Larangan

1. **Jangan menambah lifeline selain 5 lifeline di bagian 4.** Tidak ada lifeline "Admin", "Controller", "Sistem", "Database", "Server", atau "Validator".
2. **Jangan menjadikan Validasi isian, Periksa aturan model, atau Simpan sebagai lifeline.** Di sequence, ketiganya menjadi pesan (bagian 2).
3. **Kaprodi hanya bertukar pesan dengan boundary.** Pesan dari atau ke Kaprodi hanya 1, 7, dan 8.
4. **Jangan menambah langkah login atau cek hak akses.** Itu bukan bagian robustness diagram 1.
5. **Jangan mengarang pesan galat**, misalnya "Kurikulum gagal disimpan" sebagai pesan ke Kaprodi. Kalimat itu hanya muncul di dalam catatan.
6. **Jangan mengubah nama method.** Tulis persis: `is_valid()`, `clean()`, `get(program_id)`, `full_clean()`, `validate_unique()`, `save()`.
7. **Jangan memberi warna** dan jangan memberi judul besar di kanvas.

## 8. Cek sebelum menyerahkan

- [ ] 5 lifeline: 1 aktor, 2 boundary, 2 entity, urutan kiri ke kanan sesuai bagian 4.
- [ ] Tidak ada lifeline bersimbol control.
- [ ] Nama lifeline sama persis dengan robustness diagram 1.
- [ ] 8 pesan bernomor 1–8, urut dari atas ke bawah, semuanya garis utuh dengan kepala panah terisi.
- [ ] Pesan 2 berupa pesan ke diri sendiri.
- [ ] Satu fragmen `alt` dengan dua bagian dan dua syarat.
- [ ] Satu catatan, terhubung ke pesan 5.
- [ ] Teks use case di margin kiri, sejajar dengan pesannya.
- [ ] PNG terbaca jelas saat diperbesar 100%.

## 9. Referensi (PlantUML)

Kalau kamu memakai PlantUML, mulai dari kode ini. Teks use case ditaruh sebagai catatan di kiri Kaprodi. Kalau kamu memakai alat gambar lain, pakai kode ini hanya untuk mengecek urutan pesan.

```plantuml
@startuml 04-sequence-UC01
' Sequence diagram -- ICONIX langkah 3
' Use case: UC-01 Tambah Kurikulum (K-01)
' Dari robustness diagram 1: setiap control menjadi pesan, bukan lifeline
skinparam shadowing false
skinparam monochrome true
hide footbox

actor "Kaprodi" as KP
boundary "Form Tambah Kurikulum\n(DomainForm)" as F
entity "Program" as P
entity "Curriculum" as C
boundary "Daftar Kurikulum\n(halaman daftar)" as D

note left of KP
  **Alur utama**
  1. Kaprodi membuka Form Tambah Kurikulum,
  mengisi program, kode, versi, anggaran poin,
  dan status, lalu menekan Simpan.
end note
KP -> F : 1. isi program, kode, versi,\nanggaran poin, status; klik Simpan

note left of KP
  2. Sistem memvalidasi isian dan
  memastikan program studi terdaftar.
end note
F -> F : 2. is_valid(), clean():\nvalidasi isian
F -> P : 3. get(program_id):\ncek prodi terdaftar

note left of KP
  3. Sistem memeriksa bahwa kombinasi
  program, kode, dan versi belum dipakai.
end note
F -> C : 4. full_clean(), validate_unique():\ncek program + kode + versi belum dipakai

alt isian valid
  note left of KP
    4. Sistem menyimpan kurikulum baru.
    5. Sistem menampilkan Daftar Kurikulum
    beserta konfirmasi.
  end note
  F -> C : 5. save():\nsimpan kurikulum baru
  note right of C
    Jika save() gagal, transaksi dibatalkan
    dan Django menampilkan halaman galat umum.
    Pesan khusus "Kurikulum gagal disimpan"
    belum ada di kode.
  end note
  F -> D : 6. buka daftar + pesan berhasil
  D -> KP : 7. tampilkan konfirmasi
else isian / program tidak valid, atau program + kode + versi sudah dipakai
  note left of KP
    **Alur alternatif**
    A1. Isian tidak lengkap atau program tidak
    terdaftar: sistem menampilkan ulang form
    dengan pesan galat.
    A2. Program, kode, dan versi sudah dipakai:
    sistem menampilkan ulang form dengan pesan galat.
    A3. Penyimpanan gagal: lihat catatan pada pesan 5.
  end note
  F -> KP : 8. tampilkan ulang form\ndengan pesan galat
end
@enduml
```

## 10. Dasar isi (sekadar info, jangan diubah)

- **Robustness diagram 1** (`referensi-robustness-1.png`): Kaprodi → Form Tambah Kurikulum → Validasi isian → Program → Periksa aturan model → Curriculum → Simpan → Curriculum → Daftar Kurikulum → Kaprodi, dengan tiga alur gagal.
- **Apa yang ada di balik lifeline Form Tambah Kurikulum.** Di kode, form ini adalah halaman Django Admin. Pemrosesannya dikerjakan dua kelas, dan di diagram keduanya disatukan ke lifeline form supaya tidak muncul lifeline yang terbaca seperti role:
  - `DomainForm` (`obe/admin.py:40`) menjalankan `is_valid()` dan `clean()`. `is_valid()` juga mencari kolom `program` ke tabel `Program`, lalu memanggil `Curriculum.full_clean()` dan `validate_unique()`. Keduanya memeriksa kombinasi `program` + `code` + `version` unik (`obe/models.py:84`).
  - `DomainAdmin.save_model()` (`obe/admin.py:73`) memanggil `full_clean()` sekali lagi, lalu `save()`. Setelah itu Django mengarahkan ke halaman daftar dengan pesan berhasil.
  - Seluruh proses dibungkus `transaction.atomic` (Django 5.2, `changeform_view`).
- **Sengaja tidak digambar:**
  - Cek `has_add_permission`. Saat ini hanya superuser yang lolos, bukan Kaprodi; batasan ini sudah dicatat di spesifikasi sebagai tanda (A).
  - `log_addition`, catatan riwayat bawaan Django admin.
  - Pemanggilan `full_clean()` kedua di `save_model()`.
