# Arsitektur dan batas implementasi

## Stack sederhana

| Bagian | Implementasi |
|---|---|
| Backend dan rendering | Django 5.2 LTS, Django Templates |
| UI administrasi | Django Admin |
| Login dan session nyata | Django auth + django_session |
| Domain akademik | 55 model terpisah dengan FK dan migration |
| Penghubung login/domain | LoginProfile: auth.User → AppUser |
| Database lokal | SQLite |
| Database opsional | PostgreSQL via psycopg |
| JSON | JSONField; menjadi JSONB di PostgreSQL |
| Evidence | File lokal di data/evidence, download terotorisasi + hash |
| Perhitungan | Layanan sinkron transaksi, satu kelas per run |
| AI | Data dummy provenance/keputusan; provider belum dihubungkan |

Tidak memerlukan Node, Fastify, Better Auth, React, BullMQ atau Redis untuk menjalankan prototipe ini. Tabel domain `Session` hanya mempertahankan contoh metadata sesi dummy dari CSV. Login aplikasi memakai tabel session Django sendiri, bukan token dummy tersebut.

## Penamaan ORM

Nama kolom database sumber tetap dipertahankan. Dua nama field ORM disesuaikan:

- `class_id` pada CSV menjadi ForeignKey `class_ref` dengan attname `class_ref_id`, karena `class` adalah keyword Python.
- `achievement.target_id` menjadi FK `target_ref`, sedangkan `achievement.target` tetap angka target snapshot. Dengan demikian relasi dan angka tidak bertabrakan.

Kolom tanpa suffix `_id`, misalnya `verified_by` dan `graded_by`, adalah FK Django dengan nama field tersebut; Django memakai atribut Python `verified_by_id`, tetapi db_column tetap `verified_by`. Importer memetakan nama kolom CSV ke attname Django secara eksplisit.

## Apa yang sudah berjalan

Instalasi, migration, impor CSV/JSON atomik, portal baca dengan scope lima peran, CRUD admin terbatas, download bukti, ekspor CSV, verifikasi RPS, rilis nilai, perhitungan berbobot dengan snapshot/provenance baru, finding CQI otomatis untuk gap agregat, dan penutupan CQI dengan evidence serta verifikasi.

## Batas yang perlu diketahui

- Ini fondasi aplikasi, belum seluruh use case enterprise/OBELIKS. UI pengeditan khusus dosen/GPM, pengajuan-revisi RPS dengan komentar mendetail, aktivasi kurikulum temporal, dan perubahan dependensi Need Review otomatis belum lengkap.
- Admin merupakan operator tepercaya. Master data dapat dibuat melalui Admin; validasi lintas-kurikulum dan aturan domain harus diperluas sesuai kebijakan kampus. Tidak semua aturan pada rancangan SQL lama ditransliterasi menjadi constraint database Django; aturan kritis tersedia pada layanan dan tes.
- Service transaksi tidak menggantikan pengendalian akun superuser. SQL langsung atau ORM shell tetap dapat melewati guard Admin. Batasi akses tersebut dalam produksi.
- Perhitungan hanya lingkup kelas dengan formula WEIGHTED-ATTAINMENT. Multi-MK/program, beberapa kelas paralel digabung, pembobotan cohort berbeda dan formula lain belum didukung. Record tanpa mahasiswa valid menolak run; tidak menghasilkan 0% palsu.
- Latest attempt yang masih Draft mengecualikan student-outcome. Ini pilihan eksplisit konservatif; dataset awal hanya punya satu attempt.
- Skor Released dan hasil lama tidak diedit lewat Admin; pembuatan attempt/run baru digunakan untuk perubahan. Decimal coefficient disimpan 8 desimal; validator menggunakan toleransi 0.00001.
- Evidence dummy berupa file teks. Upload browser, object storage S3, antivirus upload dan versioning binary belum diimplementasikan.
- AI live/OpenRouter belum terhubung. Tidak ada API key, permintaan model, chatbot atau auto-apply output akademik. JSONField menyimpan usulan simulasi.
- Perhitungan sinkron sesuai contoh 101 mahasiswa. Queue/worker untuk data besar merupakan tahap lanjut.
- PostgreSQL disediakan sebagai konfigurasi opsional; pengujian runtime menggunakan SQLite. Belum ada load test atau penilaian kesiapan produksi.

## Sumber

Model mengikuti tiga file unggahan: `01_OBE_Domain_Architecture(1).pdf`, `02_OBE_Application_Architecture_Tech_AI(1).pdf`, `03_OBE_Data_Architecture_Traceability(1).pdf`. Pemetaan sumber per bagian tersedia dalam `data/docs/model_notes.md`.

Dokumentasi implementasi rujukan: [Django 5.2](https://docs.djangoproject.com/en/5.2/), [Model field reference](https://docs.djangoproject.com/en/5.2/ref/models/fields/), [Django Admin](https://docs.djangoproject.com/en/5.2/ref/contrib/admin/).
