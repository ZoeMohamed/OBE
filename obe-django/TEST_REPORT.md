# Hasil pengujian

Lingkungan aktual: Linux, Python 3.12, Django 5.2.17, SQLite. Pengujian Windows/macOS dan server PostgreSQL belum dijalankan.

| Pemeriksaan | Hasil |
|---|---|
| Installer `python setup.py` pada salinan tanpa .venv/database/.env | LULUS: dependency terpasang, secret baru dibuat, migration dan seed selesai |
| Impor dataset | LULUS: 55 tabel domain, 7.566 baris |
| Validasi 1.010 capaian terhadap skor sumber | LULUS |
| Django system check | 0 isu, 0 disembunyikan |
| Konsistensi model dan migration | No changes detected |
| Tes integrasi Django | 12/12 lulus |

Tes integrasi meliputi: seed tidak menimpa perubahan; redirect tamu dan halaman login; seluruh halaman utama dan semua daftar model Admin dapat dibuka; mahasiswa hanya dapat membuka capaian diri sendiri dan bukti kelas yang diizinkan; penolakan akses agregat/internal/ekspor bebas; perhitungan ulang 68% dengan 100 mahasiswa valid dan histori tetap; rilis nilai menghasilkan audit; rilis ulang ditolak; rubrik tidak lengkap/tidak cocok membatalkan rilis; mahasiswa tidak dapat menghitung ulang; pemisahan pembuat/verifier RPS; verifikasi RPS lengkap; penolakan penutupan CQI tanpa verifier yang sesuai; penutupan CQI dengan verifikasi efektif.

Pembuatan akun administrator pada uji installer dilewati secara interaktif; pembuatan akun dan autentikasi diuji melalui test database. Tidak ada akun/password login siap pakai dalam distribusi. Browser visual, load test dan deployment publik tidak diuji; halaman dirender menggunakan Django test client.

Jalankan kembali:

```sh
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test obe
python manage.py check_demo
```
