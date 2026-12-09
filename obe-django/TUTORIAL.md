# Tutorial instalasi dan penggunaan OBE Django

## 1. Isi proyek

| Lokasi | Fungsi |
|---|---|
| `requirements.txt` | Dependency Python yang sudah diuji |
| `requirements-postgres.txt` | Tambahan driver PostgreSQL |
| `setup.py` | Installer lokal lintas Windows/macOS/Linux; bukan paket setuptools |
| `run.py` | Menjalankan server lokal di port 8000 |
| `manage.py` | Perintah standar Django |
| `config/settings.py` | SQLite/PostgreSQL, login, bahasa, timezone, keamanan dasar |
| `obe/models.py` | 55 model domain + LoginProfile ke akun Django |
| `obe/migrations/0001_initial.py` | Migration database; tidak perlu makemigrations saat instalasi |
| `obe/services.py` | Transaksi verifikasi, rilis, perhitungan, penutupan CQI |
| `obe/admin.py` | Pengelolaan tabel dan aksi workflow |
| `obe/permissions.py` | Pembatasan scope data |
| `obe/views.py`, `templates/`, `static/` | Halaman portal; tanpa dependency frontend |
| `data/csv/`, `data/json/`, `data/evidence/` | Semua data dan bukti sintetis dari paket sebelumnya |
| `obe/tests.py` | Pengujian integrasi dan aturan domain |

## 2. Persiapan

Pasang Python melalui [python.org](https://www.python.org/downloads/). Di Windows pilih **Add Python to PATH** saat instalasi. Cek:

```sh
python --version
```

Pada Windows boleh memakai `py`; pada macOS/Linux biasanya `python3`. Contoh selanjutnya menggunakan `python`.

Ekstrak ZIP ke lokasi yang mudah ditemukan. Buka terminal **di folder OBE_Django yang berisi manage.py**. Tidak perlu menginstal database server untuk mode SQLite.

## 3. Instalasi otomatis — disarankan

```sh
python setup.py
```

Installer mengerjakan:

1. Membuat `.venv` jika belum ada.
2. Menginstal dependency dari requirements.
3. Membuat `.env` dengan secret acak lokal jika belum tersedia.
4. Menjalankan `migrate`.
5. Menjalankan `seed_demo`: impor 55 tabel dan payload JSON dalam satu transaksi.
6. Menjalankan `check_demo`: menghitung ulang 1.010 capaian dari sumber nilai.
7. Menawarkan pembuatan akun administrator. Isi username, email opsional, dan password pilihan Anda. Password tidak tampil saat diketik; ini normal.

Tidak ada password default dalam ZIP. Installer boleh dijalankan lagi: dependency/migration dicek, seed yang sudah ada dilewati tanpa menimpa data. Jika tabel sudah berisi data parsial, seed juga dilewati; gunakan database kosong terpisah untuk mencoba ulang. Tidak ada reset atau penghapusan otomatis.

Jalankan:

```sh
python run.py
```

Buka **http://127.0.0.1:8000**. Biarkan terminal tetap berjalan. Hentikan server dengan **Ctrl+C**. Hari berikutnya cukup `python run.py`.

## 4. Alternatif instalasi manual

```sh
python -m venv .venv
```

Aktifkan virtual environment:

| Sistem | Perintah |
|---|---|
| Windows PowerShell | `.venv\Scripts\Activate.ps1` |
| Windows Command Prompt | `.venv\Scripts\activate.bat` |
| macOS/Linux | `source .venv/bin/activate` |

Lalu:

```sh
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py check_demo
python manage.py createsuperuser
python manage.py runserver 127.0.0.1:8000
```

Untuk manual, salin `.env.example` menjadi `.env` dan ganti `DJANGO_SECRET_KEY` dengan string acak panjang. Secret acak dapat dibuat dengan:

```sh
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

Mode lokal tetap dapat berjalan tanpa `.env`, tetapi gunakan secret acak milik instalasi sendiri sebelum menyimpan data di luar demo.

## 5. Menjelajahi data

1. **Dashboard:** radar otomatis membuka periode terbaru. Gunakan filter kurikulum, periode, dan angkatan; lihat CPL-03 pada 2025-GANJIL = 68%, lalu 2025-GENAP = 80%. Target cohort 75%. Skor ambang mahasiswa adalah 70; jangan menyamakannya dengan target cohort.
2. Klik **Telusuri** untuk melihat mahasiswa, CPMK, assessment, skor, dan koefisien pembentuk capaian.
3. **Kelas & RPS:** buka RPL untuk melihat CPMK, tiga assessment dan rencana 16 pertemuan.
4. **CQI:** lihat gap, akar masalah, studio desain, verifikasi Effective dan unduh evidence dummy.
5. **AI:** superuser dapat melihat enam fitur AI dan keputusan Pending/Accepted/Edited/Rejected. Semua contoh ini bersifat simulasi; tidak menggunakan token atau biaya sungguhan.
6. **Data:** daftar 55 tabel, jumlah record, akses Admin, serta ekspor CSV per tabel.

Mahasiswa 001–100 memiliki nilai Released. Mahasiswa 101 memiliki enam nilai Draft; tidak masuk capaian resmi. Kelas periode kedua merupakan pengukuran ulang studio untuk mahasiswa yang sama.

## 6. Akun lima peran

Aktifkan virtual environment, lalu:

```sh
python manage.py create_demo_accounts
```

Tentukan password demo sendiri. Command membuat akun berikut jika belum ada; password akun lama tidak ditimpa:

| Username | Identitas domain | Scope portal |
|---|---|---|
| `kaprodi` | U01 | Prodi dan kelas di prodi tersebut |
| `dosen` | U02 | Kelas yang diampu |
| `gpm` | U03 | Prodi dan CQI yang dapat diakses |
| `wali` | U04 | Capaian mahasiswa bimbingan aktif |
| `mahasiswa` | US001 | Capaian dirinya sendiri |

Akun ini bukan superuser/staff dan tidak dapat membuka seluruh tabel Admin atau mengunduh ekspor bebas. UI pengeditan khusus per peran belum disediakan; penulisan melalui admin terotorisasi dan layanan domain.

Untuk menghubungkan administrator ke identitas akademik agar dapat menjalankan aksi workflow, ganti `admin` dengan username Anda:

```sh
python manage.py link_account admin U01
```

LoginProfile hanya pemetaan identitas, tidak menaikkan hak akses Django. Superuser tetap memiliki otoritas administratif lintas peran, tetapi pembuat dan verifier domain harus berbeda pada RPS/CQI. Jangan memakai satu akun bersama untuk operasional nyata.

## 7. Pengelolaan dan workflow

### Mengubah master

Buka `/admin/`, pilih model dan gunakan Add/Change. FK menggunakan kotak ID dan tombol pencarian. Record dengan status Approved/Active/Verified/Published tertentu dilindungi; buat versi baru untuk perubahan. Field dan relasi mengikuti kamus data dalam `data/docs/`.

### Verifikasi RPS

Siapkan RPS berstatus Submitted, lengkap dengan 16 pertemuan, CPMK, mapping CPL, assessment Published berbobot total 1, dan rubrik. Pada daftar RPS, centang record, pilih **Verifikasi RPS Submitted**. Layanan memeriksa kelengkapan dan melarang pembuat memverifikasi RPS sendiri. RPS dummy awal sudah Verified, sehingga aksi ini menolak verifikasi ulang.

### Rilis nilai

Pada model Score, pilih nilai Draft. Pastikan semua rubric_score lengkap, totalnya sama dengan raw_score, dan assessment/enrollment berasal dari kelas yang sama. Pilih **Rilis nilai Draft**. Nilai Released tidak dapat diubah langsung lewat Admin. Gunakan attempt baru untuk koreksi/pengukuran berikutnya, lalu buat snapshot perhitungan baru.

### Hitung ulang capaian

Pada ClassSection, pilih kelas dan gunakan **Hitung capaian kelas**. Alternatif:

```sh
python manage.py calculate_class K1 --username admin
python manage.py check_demo
```

Akun harus ditautkan dengan `link_account`. Mesin menghitung skor outcome per mahasiswa dari assessment dan mapping, mengecualikan yang belum lengkap/Released, menghitung persentase cohort, menyimpan provenance dan run baru. Hasil lama tetap ada. Gap agregat membuat CQI Open. Dashboard memilih run Completed terbaru per kelas. Saat demo lengkap, K1 tetap 68% sebelum Anda merilis/mengubah sumber baru.

Mesin implementasi ini mendukung formula `WEIGHTED-ATTAINMENT`, lingkup kelas, satu kebijakan formula per run. Parameter threshold dan target dibaca dari record target. Kebijakan formula lain ditolak, bukan diam-diam dihitung dengan formula bawaan.

### Penutupan CQI

Selesaikan semua CqiAction, lengkapi Evidence, lalu CqiVerification Effective oleh verifier berbeda dari owner dengan capaian outcome yang sama pada periode berikutnya. Pilih **Tutup CQI**. CQI dummy awal sudah Closed; gunakan finding baru dari perhitungan untuk mencoba alur baru. Upload binary melalui browser belum tersedia: untuk prototipe, tempatkan bukti pada `data/evidence/` dan isi metadata SHA-256 yang sesuai. Download selalu memeriksa scope dan checksum.

## 8. PostgreSQL opsional

SQLite sudah cukup untuk demo. Untuk database bersama, buat database dan user PostgreSQL melalui alat administrasi yang biasa digunakan. Driver tambahan:

```sh
python -m pip install -r requirements-postgres.txt
```

Isi `.env` dengan nilai Anda:

```dotenv
DB_ENGINE=postgresql
DB_NAME=obe
DB_USER=obe
DB_PASSWORD=isi-password-sendiri
DB_HOST=127.0.0.1
DB_PORT=5432
```

Lalu:

```sh
python manage.py migrate
python manage.py seed_demo
python manage.py createsuperuser
python manage.py check_demo
```

Ini membuat seed baru di database PostgreSQL, **tidak memindahkan perubahan SQLite secara otomatis**. Tabel Django memakai prefix `obe_`. Jangan menjalankan `data/import_csv.psql` atau `data/sql/schema.sql` pada database Django; gunakan migration dan `seed_demo`. File SQL lama dipertahankan hanya sebagai referensi rancangan sebelumnya.

Driver/settings PostgreSQL disediakan, tetapi pengujian paket dilakukan dengan SQLite, bukan server PostgreSQL.

## 9. Backup dan pengembangan

Untuk SQLite lokal, hentikan server lalu salin `db.sqlite3`, folder `data/evidence/`, dan `.env` ke tempat backup privat. Jangan membagikan `.env` atau database berisi akun nyata. Untuk PostgreSQL gunakan backup database seperti `pg_dump` melalui prosedur operasional Anda.

Ekspor CSV pada portal ditujukan untuk inspeksi, dengan perlindungan formula spreadsheet dan tanpa isi body JSON. Untuk backup logis lengkap termasuk JSON:

```sh
python manage.py dumpdata obe --indent 2 --output obe_backup.json
```

File tersebut mencakup LoginProfile yang merujuk akun Django; pemulihan lengkap memerlukan akun/auth database yang sesuai. Database backup lebih tepat untuk pemulihan seluruh aplikasi.

Setelah mengubah models:

```sh
python manage.py makemigrations obe
python manage.py migrate
python manage.py test obe
```

Untuk deployment publik masih perlu HTTPS/reverse proxy, server WSGI, backup, rate limiting login, observability, peninjauan otorisasi dan workflow kampus. Set `DJANGO_DEBUG=0`, secret kuat, host eksplisit; jangan mengekspos development server. `python run.py` sengaja hanya mendengarkan localhost.

## 10. Kendala umum

| Gejala | Penyelesaian |
|---|---|
| `python` tidak ditemukan | Gunakan `py` di Windows atau `python3` di macOS/Linux; periksa PATH |
| venv tidak tersedia pada Linux | Instal paket venv yang sesuai distribusi/Python Anda, lalu ulangi setup |
| Aktivasi PowerShell diblokir | Gunakan Command Prompt atau jalankan `.venv\Scripts\python.exe manage.py ...` langsung |
| `No module named django` | Gunakan Python di `.venv`; ulangi `python setup.py` |
| Port 8000 terpakai | Aktifkan venv lalu `python manage.py runserver 127.0.0.1:8001` |
| Dashboard belum ada data | Jalankan migrate dan seed_demo pada database yang aktif |
| Aksi ditolak karena akun belum ditautkan | `python manage.py link_account USERNAME U01`, sesuaikan identitas yang benar |
| Halaman 403/404 pada akun peran | Periksa LoginProfile, UserRole dan scope pengampu/bimbingan; jangan memberikan superuser hanya untuk melewati batas akses |
| Lupa password | `python manage.py changepassword USERNAME` |
| Evidence 404 | Periksa lokasi file, storage_key dan SHA-256; jangan mengubah hash hanya untuk meloloskan file yang salah |
| Seed dilewati | Data domain sudah ada; command sengaja tidak menimpa perubahan |
