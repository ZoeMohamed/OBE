# OBE Django — aplikasi siap dicoba

Proyek Django dari tiga dokumen OBE dan paket relasional sebelumnya. **61 model domain**, dataset demo serta impor historis terisolasi, login, dashboard, RPS 16 pertemuan, traceability nilai, CQI, dan pengelolaan data melalui Django Admin.

## Instalasi singkat

Persyaratan: **Python 3.10–3.14** (disarankan 3.12/3.13), pip/venv, dan internet saat instalasi dependency. SQLite sudah bawaan Python; tidak perlu memasang PostgreSQL, Node.js, Redis atau Docker untuk mencoba.

Ekstrak ZIP, masuk ke folder `OBE_Django`, lalu:

```sh
python setup.py
python run.py
```

Pada macOS/Linux gunakan `python3` jika `python` tidak tersedia. Installer membuat virtual environment, memasang requirements, membuat secret lokal, menjalankan migration, mengimpor dummy dan memeriksa capaian. Di akhir, Anda dapat membuat username/password administrator sendiri.

Buka **http://127.0.0.1:8000**. Masuk dengan akun administrator yang baru dibuat. Pengelolaan tabel berada di **http://127.0.0.1:8000/admin/**.

**Tutorial lengkap: [TUTORIAL.md](TUTORIAL.md)**. Panduan arsitektur dan batas fitur: [ARCHITECTURE.md](ARCHITECTURE.md). Rencana serta arti metrik radar: [RADAR_MVP.md](RADAR_MVP.md). Hasil pengujian: [TEST_REPORT.md](TEST_REPORT.md).

Spesifikasi kebutuhan dan paket pengujian penerimaan: [SRS_OBE_CPL.md](SRS_OBE_CPL.md) dan [USE_CASE_UAT_OBE.md](USE_CASE_UAT_OBE.md).

## Dataset radar multi-MK

Seed bawaan mempertahankan skenario historis kecil untuk pengujian CQI. Untuk
mengisi layar radar mahasiswa dengan relasi yang lebih realistis, jalankan:

```bash
python manage.py seed_demo
python manage.py seed_radar --reset --students 40 --username shakilaAdmin
```

Seeder kedua menambahkan kurikulum sintetis KUR-2026 berisi 8 CPL, 10 MK,
30 RC/CPMK, 40 mahasiswa, 400 enrollment, 1.600 nilai assessment, dan snapshot
perhitungan resmi. Data memakai prefix `R26-`; opsi `--reset` hanya membangun
ulang baris demo ber-prefix tersebut dan tidak menghapus akun Django. CPL-01
sengaja memiliki bobot mentah dua MK sebesar `70 + 70 = 140`, sehingga faktor
kedua MK adalah `50% + 50%` dan nilai CPL tetap dihitung dengan penjumlahan
kontribusi berbobot, bukan dibagi lagi dengan jumlah MK.

## Workbook asesmen historis

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py import_cpl_workbook /path/Asesmen_CPL_Anonim.xlsx       # dry-run
python manage.py import_cpl_workbook /path/Asesmen_CPL_Anonim.xlsx --apply
python manage.py rebuild_cpl_import                                     # bila rumus materialisasi berubah
python manage.py verify_cpl_import --path /path/Asesmen_CPL_Anonim.xlsx
```

Dashboard otomatis memakai satu dataset impor berstatus `Active`; pengguna
tidak memilih sumber secara manual. Tabel mempertahankan POIN mentah workbook,
sedangkan radar menampilkan `POIN / PAKET yang diambil × 100`. MK yang tidak
diambil tidak dianggap bernilai nol. Penjelasan rumus, lineage, dan anomali
sumber ada di [WORKBOOK_IMPORT.md](WORKBOOK_IMPORT.md).

## Yang tersedia

- Model Django eksplisit dan migration; semua relasi CSV diimpor dengan FK, bukan CSV yang hanya ditampilkan di halaman.
- Django authentication, akun opsional Kaprodi/Dosen/GPM/Wali/Mahasiswa, dan scope baca berdasarkan prodi, kelas, bimbingan atau diri sendiri.
- Dashboard radar CPL bergaya OBELIKS dengan filter kurikulum, periode, dan angkatan, serta penelusuran sampai nilai sumber; hanya hasil terbaru per kelas muncul, histori tetap disimpan.
- Radar level prodi mengagregasi satu hasil per `mahasiswa × CPL`; mahasiswa tidak dihitung berulang hanya karena CPL yang sama diukur oleh beberapa MK. Nilai, cakupan bobot, dan persentase mahasiswa yang mencapai ambang ditampilkan sebagai metrik yang berbeda.
- RPS, dua kelas/periode, 32 pertemuan, CPMK dan assessment.
- CQI, aksi, bukti download terotorisasi dengan checksum, dan verifikasi.
- Daftar hasil AI dummy serta keputusan manusia. **Belum ada panggilan langsung OpenRouter**.
- Admin CRUD untuk master/record yang boleh diedit; hasil resmi dan histori tertentu read-only. Penghapusan domain lewat Admin dinonaktifkan.
- Aksi admin: verifikasi RPS Submitted, rilis score Draft, hitung ulang capaian kelas, tutup CQI. Keputusan resmi tidak diubah melalui field status secara langsung.
- Ekspor CSV oleh superuser. JSON tetap disimpan melalui Django JSONField (JSONB saat memakai PostgreSQL).

Ini adalah **fondasi aplikasi/prototipe lokal yang berjalan**, bukan klaim seluruh workflow kampus dan kebutuhan produksi sudah selesai. Admin adalah antarmuka penulisan utama; akun peran biasa saat ini memakai portal baca dan scope masing-masing. Lihat batas fitur di ARCHITECTURE.md.

## Versi

Diuji dengan Python 3.12 dan Django 5.2.17. Dependency utama dipin dalam `requirements.txt` agar instalasi dapat direproduksi. Django 5.2 adalah seri LTS; pilihan seri merujuk [halaman unduhan resmi Django](https://www.djangoproject.com/download/) dan [release notes Django 5.2](https://docs.djangoproject.com/en/5.2/releases/5.2/). Periksa patch keamanan sebelum deployment publik.
