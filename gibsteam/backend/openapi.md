# Dokumentasi API Backend SPMI

## Gambaran Umum

API Backend SPMI menyediakan endpoint lengkap untuk mengelola data akademik termasuk mahasiswa, mata kuliah, capaian pembelajaran, dan informasi kurikulum.

**Base URL:** `https://api.obelisk.ifundip.org`

**Versi:** 1.0.0

## Autentikasi

Semua endpoint memerlukan autentikasi Bearer Token kecuali disebutkan sebaliknya.

```http

Authorization: Bearer <token-anda>
```


Untuk mendapatkan token, gunakan endpoint `/login` dengan kredensial yang valid.

---


## Endpoint Autentikasi

### Registrasi Pengguna

Membuat akun pengguna baru.


**Endpoint:** `POST /register`

**Autentikasi:** Tidak diperlukan

**Request Body:**

```json
{
  "nip": "123456789012345678",
  "nama": "John Doe",
  "password": "password-anda"
}

```

**Response:** `201 Created`

```json
{

  "id": 1,

  "nip": "123456789012345678",
  "nama": "John Doe"
}
```

---


### Login

Autentikasi pengguna dan menerima token akses.


**Endpoint:** `POST /login`

**Autentikasi:** Tidak diperlukan

**Request Body:**

```json
{
  "nip": "123456789012345678",
  "password": "password-anda"
}
```

**Response:** `200 OK`

---

## Endpoint Profile Pembelajaran (PL)


### Dapatkan Semua PL

Mengambil daftar semua profil pembelajaran.

**Endpoint:** `GET /list/pl`

**Response:** `200 OK`

```json

[
  {
    "id_pl": "PL-01",
    "deskripsi": "Mampu merancang dan mengimplementasikan sistem perangkat lunak"
  }
]

```

---

### Buat PL

Menambahkan profil pembelajaran baru.

**Endpoint:** `POST /add/pl`

**Request Body:**

```json
{
  "id_pl": "PL-01",
  "deskripsi": "Mampu merancang dan mengimplementasikan sistem perangkat lunak"
}
```

**Response:** `201 Created`

---


### Dapatkan PL Berdasarkan ID

Mengambil profil pembelajaran tertentu.

**Endpoint:** `GET /view/pl/{id_pl}`

**Parameter:**
- `id_pl` (path, wajib): Identifikasi profil pembelajaran

**Response:** `200 OK`


---

### Perbarui PL

Mengubah profil pembelajaran yang sudah ada.

**Endpoint:** `PUT /update/pl/{id_pl}`

**Parameter:**
- `id_pl` (path, wajib): Identifikasi profil pembelajaran

**Request Body:**


```json
{
  "id_pl": "PL-01",

  "deskripsi": "Deskripsi yang diperbarui"
}

```

**Response:** `200 OK`

---

### Hapus PL

Menghapus profil pembelajaran.


**Endpoint:** `DELETE /delete/pl/{id_pl}`

**Parameter:**

- `id_pl` (path, wajib): Identifikasi profil pembelajaran

**Response:** `200 OK`

---

## Endpoint Mahasiswa


### Dapatkan Semua Mahasiswa


Mengambil daftar semua mahasiswa.


**Endpoint:** `GET /list/mahasiswa`

**Response:** `200 OK`

---

### Buat Data Mahasiswa

Menambahkan data mahasiswa baru.

**Endpoint:** `POST /add/mahasiswa`

**Request Body:**

```json
{
  "nim": "24060121120001",
  "nama": "Budi"
}
```

**Response:** `201 Created`

---


### Dapatkan Mahasiswa Berdasarkan NIM


Mengambil data mahasiswa tertentu.

**Endpoint:** `GET /view/mahasiswa/{nim}`


**Parameter:**
- `nim` (path, wajib): Nomor Induk Mahasiswa

**Response:** `200 OK`

---

### Perbarui Data Mahasiswa

Mengubah data mahasiswa yang sudah ada.

**Endpoint:** `PUT /update/mahasiswa/{nim}`


**Parameter:**
- `nim` (path, wajib): Nomor Induk Mahasiswa

**Request Body:**

```json
{
  "nim": "24060121120001",
  "nama": "Budi Diperbarui"
}

```

**Response:** `200 OK`

---

### Hapus Data Mahasiswa

Menghapus data mahasiswa.

**Endpoint:** `DELETE /delete/mahasiswa/{nim}`

**Parameter:**
- `nim` (path, wajib): Nomor Induk Mahasiswa


**Response:** `200 OK`

---


## Endpoint Mata Kuliah

### Dapatkan Semua Mata Kuliah

Mengambil daftar semua mata kuliah.

**Endpoint:** `GET /list/mata-kuliah`

**Response:** `200 OK`

---


### Buat Mata Kuliah


Menambahkan mata kuliah baru.

**Endpoint:** `POST /add/mata-kuliah`

**Request Body:**

```json
{
  "kode_mk": "IF101",
  "nama_mk": "Pemrograman Dasar",
  "deskripsi": "Mata kuliah dasar pemrograman"
}
```

**Response:** `201 Created`

---


### Dapatkan Mata Kuliah Berdasarkan ID

Mengambil data mata kuliah tertentu.

**Endpoint:** `GET /view/mata-kuliah/{id}`

**Parameter:**
- `id` (path, wajib): Identifikasi mata kuliah


**Response:** `200 OK`

---


### Perbarui Mata Kuliah

Mengubah data mata kuliah yang sudah ada.

**Endpoint:** `PUT /update/mata-kuliah/{id}`

**Parameter:**

- `id` (path, wajib): Identifikasi mata kuliah


**Request Body:**

```json

{
  "kode_mk": "IF101",
  "nama_mk": "Nama Mata Kuliah Diperbarui",
  "deskripsi": "Deskripsi yang diperbarui"

}
```

**Response:** `200 OK`

---


### Hapus Mata Kuliah

Menghapus mata kuliah.

**Endpoint:** `DELETE /delete/mata-kuliah/{id}`

**Parameter:**
- `id` (path, wajib): Identifikasi mata kuliah


**Response:** `200 OK`

---


## Endpoint CPL (Capaian Pembelajaran Lulusan)

### Dapatkan Semua CPL


Mengambil daftar semua capaian pembelajaran lulusan.

**Endpoint:** `GET /list/cpl`

**Response:** `200 OK`

---

### Buat CPL


Menambahkan capaian pembelajaran lulusan baru.

**Endpoint:** `POST /add/cpl`

**Request Body:**


```json
{
  "id_cpl": "CPL-01",

  "deskripsi": "Mampu menerapkan prinsip rekayasa perangkat lunak",
  "id_pl": "PL-01"
}
```

**Response:** `201 Created`

---


### Dapatkan CPL Berdasarkan ID

Mengambil capaian pembelajaran lulusan tertentu.

**Endpoint:** `GET /view/cpl/{id_cpl}`

**Parameter:**
- `id_cpl` (path, wajib): Identifikasi CPL

**Response:** `200 OK`

---

### Perbarui CPL

Mengubah capaian pembelajaran lulusan yang sudah ada.


**Endpoint:** `PUT /update/cpl/{id_cpl}`

**Parameter:**
- `id_cpl` (path, wajib): Identifikasi CPL

**Request Body:**

```json
{
  "id_cpl": "CPL-01",
  "deskripsi": "Deskripsi yang diperbarui",
  "id_pl": "PL-01"
}

```

**Response:** `200 OK`

---

### Hapus CPL


Menghapus capaian pembelajaran lulusan.

**Endpoint:** `DELETE /delete/cpl/{id_cpl}`

**Parameter:**
- `id_cpl` (path, wajib): Identifikasi CPL

**Response:** `200 OK`

---

## Endpoint CPMK (Capaian Pembelajaran Mata Kuliah)


### Dapatkan Semua CPMK

Mengambil daftar semua capaian pembelajaran mata kuliah.

**Endpoint:** `GET /list/cpmk`

**Response:** `200 OK`

---

### Buat CPMK

Menambahkan capaian pembelajaran mata kuliah baru.


**Endpoint:** `POST /add/cpmk`

**Request Body:**

```json
{
  "id_cpmk": "CPMK-01",
  "deskripsi": "Mahasiswa mampu memahami konsep dasar pemrograman",
  "id_cpl": "CPL-01"
}
```

**Response:** `201 Created`

---

### Dapatkan CPMK Berdasarkan ID

Mengambil capaian pembelajaran mata kuliah tertentu.

**Endpoint:** `GET /view/cpmk/{id_cpmk}`


**Parameter:**
- `id_cpmk` (path, wajib): Identifikasi CPMK

**Response:** `200 OK`

---

### Perbarui CPMK

Mengubah capaian pembelajaran mata kuliah yang sudah ada.

**Endpoint:** `PUT /update/cpmk/{id_cpmk}`

**Parameter:**
- `id_cpmk` (path, wajib): Identifikasi CPMK

**Request Body:**

```json
{
  "id_cpmk": "CPMK-01",

  "deskripsi": "Deskripsi yang diperbarui",
  "id_cpl": "CPL-01"
}
```

**Response:** `200 OK`

---

### Hapus CPMK


Menghapus capaian pembelajaran mata kuliah.

**Endpoint:** `DELETE /delete/cpmk/{id_cpmk}`

**Parameter:**
- `id_cpmk` (path, wajib): Identifikasi CPMK

**Response:** `200 OK`

---

## Endpoint Bahan Kajian (BK)

### Dapatkan Semua BK

Mengambil daftar semua bahan kajian.

**Endpoint:** `GET /list/bk`

**Response:** `200 OK`

---

### Buat BK

Menambahkan bahan kajian baru.


**Endpoint:** `POST /add/bk`

**Request Body:**

```json
{
  "id_bk": "BK-01",
  "nama": "Pemrograman Berorientasi Objek",

  "deskripsi": "Konsep dan implementasi OOP"

}
```

**Response:** `201 Created`

---

### Dapatkan BK Berdasarkan ID

Mengambil bahan kajian tertentu.


**Endpoint:** `GET /view/bk/{id_bk}`

**Parameter:**

- `id_bk` (path, wajib): Identifikasi BK

**Response:** `200 OK`

---

### Perbarui BK

Mengubah bahan kajian yang sudah ada.

**Endpoint:** `PUT /update/bk/{id_bk}`

**Parameter:**

- `id_bk` (path, wajib): Identifikasi BK

**Request Body:**


```json
{
  "id_bk": "BK-01",

  "nama": "Nama Diperbarui",
  "deskripsi": "Deskripsi yang diperbarui"
}
```

**Response:** `200 OK`


---

### Hapus BK

Menghapus bahan kajian.

**Endpoint:** `DELETE /delete/bk/{id_bk}`


**Parameter:**
- `id_bk` (path, wajib): Identifikasi BK

**Response:** `200 OK`


---

## Endpoint Kurikulum


### Dapatkan Semua Kurikulum


Mengambil daftar semua kurikulum.


**Endpoint:** `GET /list/kurikulum`

**Response:** `200 OK`

---

### Buat Kurikulum

Menambahkan kurikulum baru.

**Endpoint:** `POST /add/kurikulum`

**Request Body:**

```json
{
  "id_kurikulum": "K-2024",
  "nama_kurikulum": "Kurikulum 2024",
  "tahun_mulai": 2024,
  "jumlah_sks_minimal": 144
}
```


**Response:** `201 Created`


---

### Dapatkan Kurikulum Berdasarkan ID

Mengambil kurikulum tertentu.


**Endpoint:** `GET /view/kurikulum/{id_kurikulum}`

**Parameter:**
- `id_kurikulum` (path, wajib): Identifikasi kurikulum

**Response:** `200 OK`


---

### Perbarui Kurikulum

Mengubah kurikulum yang sudah ada.


**Endpoint:** `PUT /update/kurikulum/{id_kurikulum}`

**Parameter:**

- `id_kurikulum` (path, wajib): Identifikasi kurikulum

**Request Body:**

```json
{
  "id_kurikulum": "K-2024",
  "nama_kurikulum": "Nama Kurikulum Diperbarui",
  "tahun_mulai": 2024,
  "jumlah_sks_minimal": 144
}
```

**Response:** `200 OK`

---

### Hapus Kurikulum


Menghapus kurikulum.


**Endpoint:** `DELETE /delete/kurikulum/{id_kurikulum}`

**Parameter:**
- `id_kurikulum` (path, wajib): Identifikasi kurikulum

**Response:** `200 OK`


---

## Endpoint CPL SNDIKTI

### Dapatkan Semua CPL SNDIKTI

Mengambil daftar semua capaian pembelajaran standar nasional.

**Endpoint:** `GET /list/cpl-sndikti`

**Response:** `200 OK`

---

### Buat CPL SNDIKTI

Menambahkan capaian pembelajaran standar nasional baru.

**Endpoint:** `POST /add/cpl-sndikti`

**Request Body:**

```json
{
  "id_sn": "SN-01",
  "aspek": "Sikap",

  "deskripsi": "Bertakwa kepada Tuhan Yang Maha Esa",
  "id_cpl": "CPL-01"
}
```


**Response:** `201 Created`


---

### Dapatkan CPL SNDIKTI Berdasarkan ID

Mengambil capaian pembelajaran standar nasional tertentu.

**Endpoint:** `GET /view/cpl-sndikti/{id_sn}`

**Parameter:**
- `id_sn` (path, wajib): Identifikasi SNDIKTI

**Response:** `200 OK`


---

### Perbarui CPL SNDIKTI

Mengubah capaian pembelajaran standar nasional yang sudah ada.

**Endpoint:** `PUT /update/cpl-sndikti/{id_sn}`


**Parameter:**
- `id_sn` (path, wajib): Identifikasi SNDIKTI

**Request Body:**

```json
{
  "id_sn": "SN-01",
  "aspek": "Sikap",

  "deskripsi": "Deskripsi yang diperbarui",
  "id_cpl": "CPL-01"
}
```

**Response:** `200 OK`

---

### Hapus CPL SNDIKTI


Menghapus capaian pembelajaran standar nasional.

**Endpoint:** `DELETE /delete/cpl-sndikti/{id_sn}`

**Parameter:**
- `id_sn` (path, wajib): Identifikasi SNDIKTI

**Response:** `200 OK`


---

## Endpoint Asosiasi

### Asosiasi BK-MK (Bahan Kajian - Mata Kuliah)

#### Dapatkan Semua Asosiasi BK-MK

**Endpoint:** `GET /list/bk-mk`


**Response:** `200 OK`

#### Buat Asosiasi BK-MK

**Endpoint:** `POST /add/bk-mk`

**Request Body:**

```json
{
  "id_bk": "BK-01",
  "id_mk": "IF101"
}
```

**Response:** `201 Created`

#### Hapus Asosiasi BK-MK

**Endpoint:** `DELETE /delete/bk-mk/{id_bk}/{id_mk}`

**Parameter:**

- `id_bk` (path, wajib): Identifikasi BK
- `id_mk` (path, wajib): Identifikasi mata kuliah

**Response:** `200 OK`

---


### Asosiasi CPMK-MK (Capaian Pembelajaran MK - Mata Kuliah)

#### Dapatkan Semua Asosiasi CPMK-MK

**Endpoint:** `GET /list/cpmk-mk`

**Response:** `200 OK`

#### Buat Asosiasi CPMK-MK

**Endpoint:** `POST /add/cpmk-mk`

**Request Body:**

```json
{
  "id_cpmk": "CPMK-01",

  "id_mk": "IF101"
}
```


**Response:** `201 Created`


#### Hapus Asosiasi CPMK-MK


**Endpoint:** `DELETE /delete/cpmk-mk/{id_cpmk}/{id_mk}`


**Parameter:**
- `id_cpmk` (path, wajib): Identifikasi CPMK
- `id_mk` (path, wajib): Identifikasi mata kuliah


**Response:** `200 OK`

---


### Asosiasi CPL-BK (Capaian Pembelajaran Lulusan - Bahan Kajian)

#### Dapatkan Semua Asosiasi CPL-BK

**Endpoint:** `GET /list/cpl-bk`


**Response:** `200 OK`

#### Buat Asosiasi CPL-BK

**Endpoint:** `POST /add/cpl-bk`

**Request Body:**

```json
{
  "id_cpl": "CPL-01",
  "id_bk": "BK-01"
}
```

**Response:** `201 Created`

#### Hapus Asosiasi CPL-BK

**Endpoint:** `DELETE /delete/cpl-bk/{id_cpl}/{id_bk}`


**Parameter:**
- `id_cpl` (path, wajib): Identifikasi CPL
- `id_bk` (path, wajib): Identifikasi BK

**Response:** `200 OK`


---

## Endpoint Nilai MK

### Dapatkan Semua Nilai Mata Kuliah


Mengambil daftar semua nilai mata kuliah.


**Endpoint:** `GET /list/nilai-mk`

**Response:** `200 OK`


---

### Buat Nilai Mata Kuliah


Menambahkan data nilai mata kuliah baru.

**Endpoint:** `POST /add/nilai-mk`

**Request Body:**

```json
{
  "id_periode": "2024-1",

  "kode_mk": "IF101",

  "nim": "24060121120001",
  "nilai_akhir": 85.5
}
```

**Response:** `201 Created`

---

### Dapatkan Nilai Mata Kuliah Berdasarkan ID

Mengambil data nilai mata kuliah tertentu.


**Endpoint:** `GET /view/nilai-mk/{id_periode}/{kode_mk}/{nim}`

**Parameter:**

- `id_periode` (path, wajib): Identifikasi periode akademik
- `kode_mk` (path, wajib): Kode mata kuliah
- `nim` (path, wajib): Nomor Induk Mahasiswa

**Response:** `200 OK`

---


### Perbarui Nilai Mata Kuliah

Mengubah data nilai mata kuliah yang sudah ada.

**Endpoint:** `PUT /update/nilai-mk/{id_periode}/{kode_mk}/{nim}`

**Parameter:**
- `id_periode` (path, wajib): Identifikasi periode akademik
- `kode_mk` (path, wajib): Kode mata kuliah
- `nim` (path, wajib): Nomor Induk Mahasiswa

**Request Body:**

```json
{
  "id_periode": "2024-1",

  "kode_mk": "IF101",

  "nim": "24060121120001",
  "nilai_akhir": 90.0
}
```

**Response:** `200 OK`


---

### Hapus Nilai Mata Kuliah

Menghapus data nilai mata kuliah.

**Endpoint:** `DELETE /delete/nilai-mk/{id_periode}/{kode_mk}/{nim}`

**Parameter:**
- `id_periode` (path, wajib): Identifikasi periode akademik
- `kode_mk` (path, wajib): Kode mata kuliah
- `nim` (path, wajib): Nomor Induk Mahasiswa

**Response:** `200 OK`


---

## Response Error

API menggunakan kode status HTTP standar:


- `200` - Berhasil
- `201` - Dibuat
- `400` - Permintaan Tidak Valid
- `401` - Tidak Terautentikasi
- `403` - Terlarang
- `404` - Tidak Ditemukan
- `500` - Kesalahan Server Internal

Response error mengikuti format berikut:

```json
{
  "error": "Deskripsi pesan error",
  "status": 400
}
```

---
