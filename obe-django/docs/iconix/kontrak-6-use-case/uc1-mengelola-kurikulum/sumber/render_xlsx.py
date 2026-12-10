"""Render isi workbook .xlsx menjadi gambar "layar berkas" (grid mirip Excel) lewat HTML → Chrome headless.

Pakai: python render_xlsx.py <berkas.xlsx> <keluaran.png> "<judul>"
"""
import html
import subprocess
import sys
from pathlib import Path

from openpyxl import load_workbook
from openpyxl.utils import get_column_letter

CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
src, out, title = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), sys.argv[3]
wb = load_workbook(src)


def cell(v):
    if v is None:
        return ''
    if isinstance(v, float):
        return f'{v:g}'.replace('.', ',')
    return html.escape(str(v))


KIND = {'whole': 'bilangan bulat', 'decimal': 'angka'}


def dropdowns(ws):
    notes = []
    for dv in ws.data_validations.dataValidation:
        col = str(dv.sqref).split(':')[0].rstrip('0123456789')
        if dv.type == 'list':
            notes.append(f'kolom {col}: daftar pilihan dari <code>{html.escape(dv.formula1.lstrip("="))}</code>')
        else:
            notes.append(f'kolom {col}: dibatasi {KIND.get(dv.type, dv.type)} {dv.formula1}–{dv.formula2}')
    return notes


def grid(ws, max_rows=12):
    rows = list(ws.iter_rows(values_only=True))[:max_rows]
    width = max((len(r) for r in rows), default=1)
    head = ''.join(f'<th>{get_column_letter(i + 1)}</th>' for i in range(width))
    body = ''
    for n, r in enumerate(rows, start=1):
        cls = ' class="hdr"' if n == 1 and ws.title != 'Petunjuk' else ''
        tds = ''.join(f'<td>{cell(v)}</td>' for v in list(r) + [None] * (width - len(r)))
        body += f'<tr{cls}><th>{n}</th>{tds}</tr>'
    more = ws.max_row - len(rows)
    if more > 0:
        body += f'<tr><th>…</th><td colspan="{width}" class="more">… {more} baris lagi</td></tr>'
    return f'<table><tr><th></th>{head}</tr>{body}</table>'


panels = []
for ws in wb.worksheets:
    notes = dropdowns(ws)
    note = ('<ul>' + ''.join(f'<li>{n}</li>' for n in notes) + '</ul>') if notes else ''
    wide = ' wide' if ws.title == 'Petunjuk' else ''
    panels.append(f'<section class="panel{wide}"><div class="tab">Sheet <b>{ws.title}</b></div>'
                  f'{grid(ws, 20 if ws.title == "Petunjuk" else 12)}{note}</section>')
tabs = ''.join(f'<span>{ws.title}</span>' for ws in wb.worksheets)
page = f"""<!doctype html><html><head><meta charset="utf-8"><style>
body{{margin:0;padding:22px;font:13px Arial,Helvetica,sans-serif;background:#fff;color:#111;width:1556px}}
h1{{font-size:20px;margin:0 0 4px}} p.sub{{margin:0 0 12px;color:#333}}
.tabs span{{display:inline-block;border:1px solid #999;border-bottom:none;padding:4px 10px;margin-right:3px;background:#eee;font-size:12px}}
.grid{{display:flex;flex-wrap:wrap;gap:16px;border-top:2px solid #444;padding-top:14px}}
.panel{{border:1px solid #888;padding:8px;width:740px;box-sizing:border-box}} .panel.wide{{width:100%}}
.tab{{font-size:13px;margin-bottom:6px}}
table{{border-collapse:collapse;font-size:12px}} th,td{{border:1px solid #bbb;padding:3px 7px;white-space:nowrap}}
th{{background:#e8e8e8;font-weight:normal;color:#444}} tr.hdr td{{font-weight:bold;background:#f3f3f3}}
td.more{{color:#666;font-style:italic}} ul{{margin:6px 0 0 16px;padding:0;font-size:12px}} code{{font-size:12px}}
</style></head><body><h1>{html.escape(title)}</h1>
<p class="sub">Berkas: <code>{html.escape(src.name)}</code> · {len(wb.worksheets)} sheet · baris 1 = judul kolom (huruf kecil, jangan diubah)</p>
<div class="tabs">{tabs}</div><div class="grid">{''.join(panels)}</div></body></html>"""
page_path = out.with_suffix('.html')
page_path.write_text(page, encoding='utf-8')
subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--no-first-run',
                '--no-default-browser-check', '--disable-extensions', '--user-data-dir=/tmp/storyboard/chrome-prof',
                f'--screenshot={out}', '--window-size=1600,1360', page_path.as_uri()],
               check=True, capture_output=True, timeout=90)
print(out)
