"""Isi capaian untuk bimbingan Dosen Wali (angkatan 2026) pada SALINAN UAT.

Menjalankan alur resmi lewat halaman web untuk kelas K66–K70: unggah RPS (template kelas),
ajukan, GPM verifikasi, unggah nilai, rilis, hitung. Tidak pernah menulis ke db.sqlite3 acuan.
Pakai: DJANGO_SQLITE_PATH=uat/db-uat.sqlite3 .venv/bin/python uat/seed_wali.py
"""
import io, os, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT)); os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
db = Path(os.environ.get('DJANGO_SQLITE_PATH', ROOT / 'db.sqlite3')).resolve()
if db == (ROOT / 'db.sqlite3').resolve():
    sys.exit('Tolak: jalankan pada salinan UAT (DJANGO_SQLITE_PATH=uat/db-uat.sqlite3).')
import django; django.setup()
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client
from django.test.utils import setup_test_environment
from openpyxl import load_workbook
from obe.models import Rps
setup_test_environment()
SCORES = {'2026IF001': (94, 92, 90), '2026IF002': (80, 78, 85), '2026IF003': (75, 71, 68), '2026IF004': (88, 84, 60),
          '2026IF005': (75, 70, 72), '2026IF006': (90, 95, 88), '2026IF007': (55, 62, 58), '2026IF008': (70, 74, 79),
          '2026IF009': (82, 86, 91), '2026IF010': (60, 64, 52)}
c = Client()
def as_(u): c.force_login(get_user_model().objects.get(username=u))
def up(pk, aksi, wb):
    buf = io.BytesIO(); wb.save(buf)
    r = c.post(f'/classes/{pk}/aksi/', {'aksi': aksi, 'berkas': SimpleUploadedFile('x.xlsx', buf.getvalue())}, follow=True)
    return [str(m) for m in r.context['messages']]
def press(pk, aksi):
    return [str(m) for m in c.post(f'/classes/{pk}/aksi/', {'aksi': aksi}, follow=True).context['messages']]
for pk in ('K66', 'K67', 'K68', 'K69', 'K70'):
    if Rps.objects.filter(class_ref_id=pk, status='Verified').exists():
        print(pk, 'sudah Verified, dilewati'); continue
    as_('dosen'); up(pk, 'impor_rps', load_workbook(io.BytesIO(c.get(f'/classes/{pk}/template/rps/').content)))
    press(pk, 'ajukan_rps'); as_('gpm'); press(pk, 'verifikasi_rps'); as_('dosen')
    wb = load_workbook(io.BytesIO(c.get(f'/classes/{pk}/template/nilai/').content)); ws = wb['Nilai']
    shift = int(pk[1:]) - 66
    for row in range(2, ws.max_row + 1):
        vals = SCORES.get(ws.cell(row=row, column=1).value, (70, 70, 70))
        for col in range(3, ws.max_column + 1):
            ws.cell(row=row, column=col, value=max(0, min(100, vals[(col - 3) % 3] + shift * 2 - 4)))
    up(pk, 'impor_nilai', wb); press(pk, 'rilis_nilai'); print(pk, press(pk, 'hitung')[:1])
