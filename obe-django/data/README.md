# Data dummy OBE

55 CSV domain dengan PK/FK, payload JSON terpisah, SQL PostgreSQL, metadata dan bukti lokal. Lihat docs/table_manifest.csv untuk jumlah setiap tabel, docs/relationships.csv untuk FK, docs/model_notes.md untuk asumsi.

Regenerasi deterministik: `python data/generate_dummy.py` dari root proyek. Generator juga memvalidasi CSV hasil ekspor. Django: ikuti TUTORIAL.md pada root proyek. PostgreSQL alternatif: jalankan import_csv.psql dari direktori data pada database kosong (schema obe_dummy).
