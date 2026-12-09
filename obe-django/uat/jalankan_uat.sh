#!/bin/sh
# Menjalankan OBELIKS untuk UAT alur Dosen Pengampu memakai SALINAN basis data.
# Basis data acuan (db.sqlite3) hanya dibaca, tidak pernah diubah.
#   sh uat/jalankan_uat.sh          lanjutkan salinan yang ada
#   sh uat/jalankan_uat.sh --reset  buat salinan baru (UAT dari awal)
set -e
cd "$(dirname "$0")/.."
SALINAN="$PWD/uat/db-uat.sqlite3"
if [ "$1" = "--reset" ] || [ ! -f "$SALINAN" ]; then
  rm -f "$SALINAN"
  sqlite3 -readonly db.sqlite3 ".backup '$SALINAN'"
  echo "Salinan baru dibuat: $SALINAN"
fi
echo "Buka http://127.0.0.1:8001/classes/K66/  (Ctrl+C untuk berhenti)"
DJANGO_SQLITE_PATH="$SALINAN" exec .venv/bin/python manage.py runserver 127.0.0.1:8001
