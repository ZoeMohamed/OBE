"""Alat bersama tangkapan layar storyboard (room 2: UC2 dan UC3) pada basis data CONTOH.

Hanya boleh berjalan bila DJANGO_SQLITE_PATH menunjuk berkas .sqlite3 di /tmp/room2. db.sqlite3 tidak pernah disentuh.
Akun demo dibuat tanpa password dan masuk lewat force_login (hanya di basis data contoh).
"""
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path('/Users/zoemohamed/project/research-system/obe-django')
BASE = Path('/tmp/room2').resolve()
HTML, XLSX, SHOTS = BASE / 'html', BASE / 'xlsx', BASE / 'shots'
for d in (HTML, XLSX, SHOTS):
    d.mkdir(parents=True, exist_ok=True)

DB = Path(os.environ.get('DJANGO_SQLITE_PATH', '')).resolve()
if not (str(DB).startswith(str(BASE) + '/') and DB.suffix == '.sqlite3'):
    sys.exit(f'Tolak: DJANGO_SQLITE_PATH harus berkas .sqlite3 di {BASE}, sekarang "{DB}".')

sys.path.insert(0, str(ROOT))
os.chdir(ROOT)
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
import django  # noqa: E402
django.setup()
from django.conf import settings  # noqa: E402
assert Path(settings.DATABASES['default']['NAME']).resolve() == DB, 'basis data bukan basis data contoh'

from django.contrib.auth import get_user_model  # noqa: E402
from django.test import Client  # noqa: E402
from django.test.utils import setup_test_environment  # noqa: E402

from obe.models import LoginProfile  # noqa: E402

setup_test_environment()
CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
EXTRA_CSS = """
.sb-hit{position:relative;outline:4px solid #e4002b !important;outline-offset:4px;border-radius:8px}
.sb-hit::after{content:attr(data-sb);position:absolute;top:-17px;right:-17px;z-index:9;background:#e4002b;color:#fff;
 border-radius:15px;min-width:16px;height:30px;padding:0 8px;font:700 15px/30px Arial,Helvetica,sans-serif;text-align:center;
 white-space:nowrap;outline:none}
.sb-hit.sb-in::after{top:10px;right:12px}
.sb-hit.sb-bl::after{top:auto;bottom:-17px;right:auto;left:-17px}
.sb-caption{position:fixed;left:0;right:0;bottom:0;z-index:99;background:#111;color:#fff;
 font:600 15px/1.35 Arial,Helvetica,sans-serif;padding:9px 18px}
"""

ACCOUNTS = {'dosen': 'U02', 'kaprodi': 'U01'}
for username, domain in ACCOUNTS.items():
    account, _ = get_user_model().objects.get_or_create(username=username)
    LoginProfile.objects.get_or_create(user=account, defaults={'domain_user_id': domain})


def client_for(username):
    c = Client()
    c.force_login(get_user_model().objects.get(username=username))
    return c


log = []


def _inline_css(match):
    name = match.group(1)
    return f'<style>{(ROOT / "static" / "obe" / name).read_text(encoding="utf-8")}</style>'


def standalone(html, caption, hits, fills=(), scroll_to=None):
    """HTML halaman → berkas mandiri: CSS inline, tanpa font luar, dengan penanda tombol yang ditekan."""
    html = re.sub(r'<link[^>]+(fonts\.googleapis|fonts\.gstatic)[^>]*>', '', html)
    html = re.sub(r'<link rel="stylesheet" href="/static/obe/([\w.]+\.css)[^"]*">', _inline_css, html)
    html = html.replace('</head>', f'<style>{EXTRA_CSS}</style></head>', 1)
    for hit in hits:
        needle, badge = hit[0], hit[1]
        extra = hit[2] if len(hit) > 2 else ''
        if needle not in html:
            raise SystemExit(f'Penanda tidak ditemukan: {needle!r}')
        start = html.index(needle)
        tag_end = html.index('>', start)
        opening = html[start:tag_end]
        if 'class="' in opening:
            marked = opening.replace('class="', f'data-sb="{badge}" class="sb-hit {extra} ', 1)
        else:
            marked = opening + f' data-sb="{badge}" class="sb-hit {extra}"'
        html = html[:start] + marked + html[tag_end:]
    for old, new in fills:  # isian yang diketik aktor (hanya tampilan storyboard)
        if old not in html:
            raise SystemExit(f'Isian tidak ditemukan: {old!r}')
        html = html.replace(old, new, 1)
    if caption:
        html = html.replace('</body>', f'<div class="sb-caption">{caption}</div></body>')
    if scroll_to:  # ukur posisi elemen (dibaca lewat --dump-dom) untuk memotong halaman panjang
        html = html.replace('</body>', '<script>const e=document.querySelector(' + repr(scroll_to) + ');'
                            'document.title="SBPOS:"+Math.round(e.getBoundingClientRect().top+scrollY)+":"'
                            '+document.documentElement.scrollHeight;</script></body>')
    return html


def shoot(name, response, caption='', hits=(), height=900, fills=(), scroll_to=None):
    assert response.status_code == 200, (name, response.status_code)
    raw = response.content.decode('utf-8')
    (HTML / f'{name}.raw.html').write_text(raw, encoding='utf-8')
    page = HTML / f'{name}.html'
    page.write_text(standalone(raw, caption, hits, fills, scroll_to), encoding='utf-8')
    png = SHOTS / f'{name}.png'
    flags = [CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--no-first-run',
             '--no-default-browser-check', '--disable-extensions', f'--user-data-dir={BASE / "chrome-prof"}']
    if scroll_to:
        dom = subprocess.run(flags + ['--window-size=1400,900', '--dump-dom', page.as_uri()],
                             check=True, capture_output=True, timeout=90, text=True).stdout
        top, full = map(int, re.search(r'SBPOS:(\d+):(\d+)', dom).groups())
        subprocess.run(flags + [f'--screenshot={png}', f'--window-size=1400,{full}', page.as_uri()],
                       check=True, capture_output=True, timeout=90)
        offset = max(0, min(top - height // 2, full - height))
        crop = HTML / f'{name}.crop.html'  # potong lewat Chrome (sips mengabaikan offset)
        crop.write_text(f'<html><body style="margin:0;width:1400px;height:{height}px;background:url({png.as_uri()}) '
                        f'0 -{offset}px no-repeat"></body></html>', encoding='utf-8')
        subprocess.run(flags + ['--allow-file-access-from-files', f'--screenshot={png}', f'--window-size=1400,{height}',
                                crop.as_uri()], check=True, capture_output=True, timeout=90)
    else:
        subprocess.run(flags + [f'--screenshot={png}', f'--window-size=1400,{height}', page.as_uri()],
                       check=True, capture_output=True, timeout=90)
    messages = [str(m) for m in response.context['messages']] if response.context and 'messages' in response.context else []
    log.append({'layar': name, 'url': response.request.get('PATH_INFO'), 'pesan': messages})
    return response


def sections(ws):
    """Nomor baris isian setiap bagian [Nama] pada sheet RPS_Kelas: {nama: [baris, ...]}."""
    out, current, header = {}, None, False
    for r in range(1, ws.max_row + 1):
        first = ws.cell(row=r, column=1).value
        if isinstance(first, str) and re.fullmatch(r'\[\w+\]', first):
            current, header = first[1:-1], True
            out[current] = []
            continue
        if current and header:
            header = False
            continue
        if current and any(ws.cell(row=r, column=c).value not in (None, '') for c in range(1, 7)) or (
                current and ws.cell(row=r, column=2).protection.locked is False):
            out[current].append(r)
    return out
