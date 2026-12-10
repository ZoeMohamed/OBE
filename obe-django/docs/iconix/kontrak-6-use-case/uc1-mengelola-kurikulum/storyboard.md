# GUI Storyboard UC1 — Mengelola Kurikulum

GUI storyboard menunjukkan urutan layar yang dilalui Kaprodi. Di ICONIX, storyboard dibuat sebelum teks use case (AR-11) dan menjadi dasar boundary di robustness diagram.

- **Sumber gambar:** tangkapan layar aplikasi asli (`obe-django`), dijalankan pada **basis data contoh terpisah** (`/tmp/storyboard/storyboard.sqlite3`, hasil `migrate` + `seed_demo`). `db.sqlite3` tidak disentuh. Semua nama di layar adalah data demo (mis. "Kaprodi Demo"), bukan data nyata.
- **Berkas yang diunggah:** isinya sama persis dengan `uat/template-contoh/A-kerangka-kurikulum.xlsx` (kurikulum KUR-UAT, angkatan 2028).
- **Tanda merah** pada gambar = tombol atau isian yang ditekan/diisi. Angka di tanda merah = nomor kalimat di `teks-use-case.md`.
- **Pita hitam** di bawah gambar = nomor layar dan keterangan singkat.
- Di layar 4, kolom berkas tampak "Tidak ada file yang dipilih" karena tangkapan layar tidak bisa merekam pilihan berkas. Di layar 6a dan 6b, isian (72, alasan, 2029) ditulis ke gambar agar tampak apa yang diketik Kaprodi.

## Ringkasan alur

![Ringkasan alur storyboard UC1](storyboard-00-alur.png)

| Layar | Nama layar (boundary) | Alamat / aksi | Tombol yang ditekan (kalimat) | Layar berikutnya | Gambar |
|---|---|---|---|---|---|
| 1 | Halaman Beranda | `GET /` | **Kurikulum** (1.1) | 2 | [storyboard-01-beranda.png](storyboard-01-beranda.png) |
| 2 | Halaman Daftar Kurikulum | `GET /kurikulum/` | **Unduh template** (2.1) | 3 | [storyboard-02-daftar-kurikulum.png](storyboard-02-daftar-kurikulum.png) |
| 3 | Berkas Template Kurikulum ("layar berkas") | `GET /kurikulum/template/kerangka/` → unduh `.xlsx` | — (berkas diisi di luar sistem, 3.1) | 3b | [storyboard-03-berkas-template.png](storyboard-03-berkas-template.png) |
| 3b | Berkas Template Kurikulum yang sudah diisi | di luar sistem | — | 4 | [storyboard-03b-berkas-terisi.png](storyboard-03b-berkas-terisi.png) |
| 4 | Form Unggah Kurikulum (di Halaman Daftar Kurikulum) | `POST /kurikulum/impor/`, `aksi=periksa` | pilih program + berkas, **Periksa** (3.2) | 5, atau 4a / 4b / 4c | [storyboard-04-form-unggah.png](storyboard-04-form-unggah.png) |
| 5 | Pesan Hasil Periksa/Impor: "Periksa lolos" | redirect ke `/kurikulum/` | pilih berkas yang sama, **Impor** (5.1) → `POST /kurikulum/impor/`, `aksi=impor` | 6 | [storyboard-05-periksa-lolos.png](storyboard-05-periksa-lolos.png) |
| 6 | Halaman Detail Kurikulum + pesan "Impor berhasil" | redirect ke `/kurikulum/<id>/` | — (akhir alur utama) | 6a atau 6b | [storyboard-06-detail-kurikulum.png](storyboard-06-detail-kurikulum.png) |
| 4a | Pesan galat isi berkas | `aksi=periksa` atau `impor`, ditolak | perbaiki berkas (4a.3) | kembali ke 4 | [storyboard-04a-galat-isi.png](storyboard-04a-galat-isi.png) |
| 4a2 | Pesan galat: angkatan sudah punya riwayat akademik | idem | perbaiki kolom angkatan (4a.3) | kembali ke 4 | [storyboard-04a2-galat-angkatan.png](storyboard-04a2-galat-angkatan.png) |
| 4b | Pesan galat: kode dan versi sudah dipakai | `aksi=impor` kedua kali | naikkan versi (4b.3) | kembali ke 4 | [storyboard-04b-versi-ganda.png](storyboard-04b-versi-ganda.png) |
| 4c | Pesan peringatan: CPL tanpa pemetaan | `aksi=periksa` | — (tetap lolos) | 5 | [storyboard-04c-peringatan.png](storyboard-04c-peringatan.png) |
| 6a1 | Halaman Detail Kurikulum | `GET /kurikulum/<id>/` | **Edit target** (6a.1) | 6a2 | [storyboard-06a1-detail-tombol-edit-target.png](storyboard-06a1-detail-tombol-edit-target.png) |
| 6a2 | Form Edit Target | `GET /kurikulum/<id>/target/edit/` | ubah nilai, isi alasan, **Simpan perubahan** (6a.3) | 6a4, atau 6a3 | [storyboard-06a2-form-edit-target.png](storyboard-06a2-form-edit-target.png) |
| 6a3 | Form Edit Target + pesan galat | `POST …/target/edit/` (alasan kosong) | perbaiki isian (6a.7) | 6a2 | [storyboard-06a3-galat-alasan.png](storyboard-06a3-galat-alasan.png) |
| 6a4 | Halaman Detail Kurikulum + "1 target CPL diperbarui" | redirect ke `/kurikulum/<id>/` | — | 6 | [storyboard-06a4-target-diperbarui.png](storyboard-06a4-target-diperbarui.png) |
| 6b1 | Form Tautkan Angkatan (di Halaman Detail Kurikulum) | `POST /kurikulum/<id>/angkatan/` | isi tahun, **Tautkan angkatan** (6b.1) | 6b2, atau 6b3 | [storyboard-06b1-form-tautkan-angkatan.png](storyboard-06b1-form-tautkan-angkatan.png) |
| 6b2 | Halaman Detail Kurikulum + pesan berhasil | redirect ke `/kurikulum/<id>/` | — | 6 | [storyboard-06b2-angkatan-tertaut.png](storyboard-06b2-angkatan-tertaut.png) |
| 6b3 | Halaman Detail Kurikulum + pesan galat | redirect ke `/kurikulum/<id>/` | — | 6 | [storyboard-06b3-galat-angkatan.png](storyboard-06b3-galat-angkatan.png) |

## Alur utama

### Layar 1 — Halaman Beranda (`/`)
Kaprodi menekan kartu **Kurikulum** (1.1). Beranda Kaprodi hanya berisi tombol fitur (AR-17). → Layar 2.

![Layar 1](storyboard-01-beranda.png)

### Layar 2 — Halaman Daftar Kurikulum (`/kurikulum/`)
Sistem menampilkan daftar kurikulum beserta jumlah mata kuliah, CPL, dan bobot (1.2). Kaprodi menekan **Unduh template** (2.1). → Layar 3.

![Layar 2](storyboard-02-daftar-kurikulum.png)

### Layar 3 — Berkas Template Kurikulum ("layar berkas")
Berkas yang diunduh: 7 sheet. Sheet Kurikulum punya kolom opsional `angkatan` (AR-27). Daftar pilihan (dropdown) dan batas angka tercantum di bawah setiap sheet, termasuk kontribusi 0–1 (AR-21) (2.2, 2.3). → Kaprodi mengisinya di luar sistem (Layar 3b).

![Layar 3](storyboard-03-berkas-template.png)

### Layar 3b — Berkas yang sudah diisi Kaprodi
Isi sama dengan `uat/template-contoh/A-kerangka-kurikulum.xlsx`: KUR-UAT versi 1, 3 mata kuliah, 2 CPL, 4 pemetaan, 2 target, angkatan 2028 (3.1). → Layar 4.

![Layar 3b](storyboard-03b-berkas-terisi.png)

### Layar 4 — Form Unggah Kurikulum
Kaprodi memilih program studi dan berkas, lalu menekan **Periksa** (3.2). → Layar 5 bila lolos; Layar 4a, 4b, atau 4c bila ada masalah.

![Layar 4](storyboard-04-form-unggah.png)

### Layar 5 — Pesan Hasil Periksa/Impor: "Periksa lolos"
Pesan hijau: "Periksa lolos. Belum ada yang disimpan. Berkas ini akan menyimpan … angkatan 2028 ditautkan." (4.7, 4.8). Kaprodi memilih berkas yang sama lagi lalu menekan **Impor** (5.1). → Layar 6.

![Layar 5](storyboard-05-periksa-lolos.png)

### Layar 6 — Halaman Detail Kurikulum
Pesan "Impor berhasil … Status: Approved" (5.2). Halaman menampilkan kurikulum, angkatan tertaut (2028), mata kuliah, CPL, matriks bobot dan alasannya, serta ambang dan target (6.1).

![Layar 6](storyboard-06-detail-kurikulum.png)

## Alternatif 4a, 4b, 4c

### 4a — Isian salah
Seluruh berkas ditolak. Pesan menyebut sheet dan baris: angkatan bukan tahun, semester 9, kontribusi 1,5 (> 1), alasan kosong, kode CPL tidak dikenal (4a.1, 4a.2). Kaprodi memperbaiki berkas dan kembali ke Layar 4 (4a.3).

![4a](storyboard-04a-galat-isi.png)

### 4a (angkatan) — Angkatan sudah punya riwayat akademik
Kolom angkatan berisi 2020, padahal angkatan 2020 sudah punya mahasiswa dan kelas di kurikulum lain. Seluruh berkas ditolak (4a.1, 4a.2).

![4a angkatan](storyboard-04a2-galat-angkatan.png)

### 4b — Kode dan versi sudah ada
Impor kedua dengan KUR-UAT versi 1 ditolak: "versi 1 sudah dipakai. Perubahan dilakukan dengan versi baru." (4b.1, 4b.2). Kaprodi menaikkan versi dan kembali ke Layar 4 (4b.3).

![4b](storyboard-04b-versi-ganda.png)

### 4c — CPL tanpa pemetaan
CPL-03 tidak punya baris Pemetaan_CPL. Periksa tetap lolos, dengan peringatan kuning (4c.1, 4c.2). → Layar 5.

![4c](storyboard-04c-peringatan.png)

## Alternatif 6a — Edit target

### 6a1 — Tekan Edit target (6a.1)
![6a1](storyboard-06a1-detail-tombol-edit-target.png)

### 6a2 — Form Edit Target (6a.2, 6a.3)
Ambang CPL-01 diubah dari 70 menjadi 72, alasan diisi, lalu **Simpan perubahan**.

![6a2](storyboard-06a2-form-edit-target.png)

### 6a3 — Galat: alasan kosong (6a.4, 6a.7)
![6a3](storyboard-06a3-galat-alasan.png)

### 6a4 — Target tersimpan (6a.5, 6a.6)
Pesan "1 target CPL diperbarui. Nilai lama tercatat di log audit." Tabel Ambang dan target CPL menunjukkan 72.

![6a4](storyboard-06a4-target-diperbarui.png)

## Alternatif 6b — Menambah angkatan setelah impor

### 6b1 — Form Tautkan Angkatan (6b.1)
Angkatan 2028 sudah tertaut saat Impor. Kaprodi menambah angkatan 2029.

![6b1](storyboard-06b1-form-tautkan-angkatan.png)

### 6b2 — Angkatan tertaut (6b.2–6b.5)
![6b2](storyboard-06b2-angkatan-tertaut.png)

### 6b3 — Galat: angkatan sudah punya riwayat akademik (6b.4, 6b.5)
![6b3](storyboard-06b3-galat-angkatan.png)
