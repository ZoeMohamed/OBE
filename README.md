# OBELIKS — Sistem Informasi Pengukuran CPL Berbasis OBE

Aplikasi web untuk mengukur ketercapaian **Capaian Pembelajaran Lulusan (CPL)** dengan pendekatan **Outcome-Based Education (OBE)**. Sistem ini menelusuri nilai asesmen mahasiswa sampai ke CPMK dan CPL, menampilkan radar capaian, dan mendukung siklus perbaikan berkelanjutan (CQI).

Repositori ini berisi kode aplikasi dan artefak perancangan untuk skripsi *Pengembangan Sistem Informasi Pengukuran CPL Berbasis OBE dengan ICONIX Process*.

## Fitur utama

| Peran | Kemampuan |
|---|---|
| **Kaprodi** | Mengelola kurikulum, mengimpor kerangka kurikulum dan target CPL dari Excel, menautkan angkatan, memantau matriks CPL |
| **Dosen Pengampu** | Mengelola RPS kelas, mengunggah dan memvalidasi nilai asesmen, melihat penelusuran nilai ke CPMK/CPL |
| **Dosen Wali** | Memantau capaian CPL mahasiswa bimbingan |
| **Mahasiswa** | Melihat radar capaian CPL pribadi beserta jejak nilai sumbernya |
| **GPM / Admin** | Verifikasi RPS, rilis nilai, perhitungan ulang capaian, dan penutupan CQI melalui Django Admin |

Fitur pendukung:

- Perhitungan capaian berbobot (*weighted attainment*) dengan snapshot dan provenance setiap hasil
- Template Excel dengan sheet petunjuk untuk impor kurikulum, RPS, dan nilai
- Impor workbook asesmen historis dengan mode *dry-run*
- Hak akses berdasarkan peran: prodi, kelas, bimbingan, atau diri sendiri

## Teknologi

- Python 3.12, Django 5.2 LTS (Django Templates, Django Admin, Django Auth)
- SQLite untuk lokal; PostgreSQL opsional (`requirements-postgres.txt`)
- openpyxl untuk impor dan ekspor Excel
- PlantUML dan draw.io untuk diagram ICONIX

## Struktur repositori

```
.
├── obe-django/              Aplikasi Django
│   ├── config/              Pengaturan proyek dan routing
│   ├── obe/                 Aplikasi utama: model, view, impor, layanan, tes
│   ├── templates/           Template HTML
│   ├── static/              Aset statis
│   ├── data/                Dataset demo (CSV, JSON, SQL)
│   ├── uat/                 Skenario dan berkas User Acceptance Test
│   └── docs/                Dokumentasi perancangan
│       ├── iconix/          Artefak ICONIX: use case, robustness, sequence, domain model
│       ├── walkthrough/     Panduan penggunaan per aktor
│       └── implementation/  Catatan implementasi per modul
└── architecture/            Diagram arsitektur dan rekomendasi tech stack
```

## Menjalankan secara lokal

Persyaratan: Python 3.10–3.14 (disarankan 3.12).

```bash
cd obe-django
python setup.py   # membuat virtualenv, memasang dependency, migrasi, dan data demo
python run.py     # menjalankan server di http://127.0.0.1:8000
```

Di akhir `setup.py`, kamu diminta membuat akun administrator. Panel admin tersedia di `http://127.0.0.1:8000/admin/`.

Cara manual:

```bash
cd obe-django
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python manage.py migrate
python manage.py seed_demo
python manage.py createsuperuser
python manage.py runserver
```

## Pengujian

```bash
cd obe-django
python manage.py test obe
```

## Dokumentasi

| Dokumen | Isi |
|---|---|
| [SRS_OBE_CPL.md](obe-django/SRS_OBE_CPL.md) | Spesifikasi kebutuhan perangkat lunak |
| [USE_CASE_UAT_OBE.md](obe-django/USE_CASE_UAT_OBE.md) | Use case dan skenario uji penerimaan |
| [ARCHITECTURE.md](obe-django/ARCHITECTURE.md) | Arsitektur dan batas implementasi |
| [TUTORIAL.md](obe-django/TUTORIAL.md) | Tutorial penggunaan lengkap |
| [WORKBOOK_IMPORT.md](obe-django/WORKBOOK_IMPORT.md) | Rumus dan alur impor workbook asesmen |
| [RADAR_MVP.md](obe-django/RADAR_MVP.md) | Arti metrik pada radar CPL |
| [docs/iconix](obe-django/docs/iconix) | Artefak perancangan ICONIX Process |

## Penulis

Dikembangkan oleh [@ZoeMohamed](https://github.com/ZoeMohamed) sebagai bagian dari skripsi.
