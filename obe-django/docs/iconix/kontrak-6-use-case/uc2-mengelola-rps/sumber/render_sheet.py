"""Render satu sheet .xlsx menjadi gambar "layar berkas": warna sel (kuning = isian), sel terkunci, dan dropdown.

Pakai: python render_sheet.py <berkas.xlsx> <keluaran.png> "<judul>" [--sheet NAMA] [--split "[CPMK]"] [--max 120]
       [--mark "BARIS:KOLOM=teks"]...   (tanda merah pada sel yang diubah aktor, mis. "8:A=4.1")
--split membagi sheet menjadi dua panel kiri-kanan mulai baris yang kolom A-nya sama dengan penanda itu.
"""
import argparse
import html
import subprocess
from pathlib import Path

from openpyxl import load_workbook
from openpyxl.utils import get_column_letter

CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
ap = argparse.ArgumentParser()
ap.add_argument('src'), ap.add_argument('out'), ap.add_argument('title')
ap.add_argument('--sheet'), ap.add_argument('--split'), ap.add_argument('--max', type=int, default=120)
ap.add_argument('--mark', action='append', default=[])
ap.add_argument('--width', type=int, default=1900)
args = ap.parse_args()
src, out = Path(args.src).resolve(), Path(args.out).resolve()
wb = load_workbook(src)
ws = wb[args.sheet] if args.sheet else wb.worksheets[0]
marks = {}
for m in args.mark:
    pos, text = m.split('=', 1)
    r, c = pos.split(':')
    marks[(int(r), c.upper())] = text


def show(v):
    if v is None:
        return ''
    if isinstance(v, float):
        return f'{v:g}'.replace('.', ',')
    if hasattr(v, 'strftime'):
        return v.strftime('%Y-%m-%d %H:%M')
    return html.escape(str(v))


def fill_of(cell):
    f = cell.fill
    if f is not None and f.fill_type == 'solid':
        rgb = str(f.fgColor.rgb or '')
        if len(rgb) == 8 and rgb not in ('00000000',):
            return '#' + rgb[2:]
    return ''


width = min(ws.max_column, 8)


def grid(first, last):
    head = ''.join(f'<th>{get_column_letter(i)}</th>' for i in range(1, width + 1))
    body = ''
    for r in range(first, last + 1):
        tds = ''
        for c in range(1, width + 1):
            cell = ws.cell(row=r, column=c)
            bg = fill_of(cell)
            style = f' style="background:{bg}"' if bg else ''
            cls = [] if cell.protection.locked else ['open']
            if (r, get_column_letter(c)) in marks:
                cls.append('mk')
            cl = f' class="{" ".join(cls)}"' if cls else ''
            badge = f'<span class="badge">{html.escape(marks[(r, get_column_letter(c))])}</span>' \
                if (r, get_column_letter(c)) in marks else ''
            tds += f'<td{cl}{style}>{show(cell.value)}{badge}</td>'
        body += f'<tr><th>{r}</th>{tds}</tr>'
    return f'<table><tr><th></th>{head}</tr>{body}</table>'


last = min(ws.max_row, args.max)
split = None
if args.split:
    for r in range(1, last + 1):
        if ws.cell(row=r, column=1).value == args.split:
            split = r
            break
panels = [grid(1, split - 1), grid(split, last)] if split else [grid(1, last)]
more = ws.max_row - last
notes = []
for dv in ws.data_validations.dataValidation:
    rng = str(dv.sqref)
    if dv.type == 'list':
        kind = 'wajib' if (dv.errorStyle or 'stop') == 'stop' else 'saran'
        notes.append(f'<b>{rng}</b>: dropdown {kind}, pilihan dari <code>{html.escape(dv.formula1.lstrip("="))}</code>')
    else:
        notes.append(f'<b>{rng}</b>: {"bilangan bulat" if dv.type == "whole" else "angka"} '
                     f'{html.escape(str(dv.formula1))} sampai {html.escape(str(dv.formula2))}')
prot = 'terkunci (protect sheet aktif, tanpa password)' if ws.protection.sheet else 'tidak dikunci'
page = f"""<!doctype html><html><head><meta charset="utf-8"><style>
body{{margin:0;padding:20px;font:12px Arial,Helvetica,sans-serif;background:#fff;color:#111;width:{args.width - 40}px}}
h1{{font-size:20px;margin:0 0 4px}} p.sub{{margin:0 0 10px;color:#333;font-size:13px}}
.tabs span{{display:inline-block;border:1px solid #999;border-bottom:none;padding:4px 10px;margin-right:3px;background:#eee;font-size:12px}}
.tabs span.on{{background:#fff;font-weight:bold}}
.wrap{{display:flex;gap:14px;border-top:2px solid #444;padding-top:10px;align-items:flex-start}}
table{{border-collapse:collapse;font-size:11.5px;table-layout:auto}}
th,td{{border:1px solid #c4c4c4;padding:2px 6px;white-space:nowrap;max-width:240px;overflow:hidden;text-overflow:ellipsis}}
th{{background:#ececec;font-weight:normal;color:#555}}
td.open{{box-shadow:inset 0 0 0 1px #c9a227}}
td.mk{{outline:3px solid #e4002b;outline-offset:-2px;position:relative;overflow:visible}}
.badge{{position:absolute;top:-10px;right:-6px;background:#e4002b;color:#fff;border-radius:10px;padding:0 6px;font:700 11px/18px Arial}}
.legend{{margin:10px 0 0;font-size:12.5px}} .legend span{{display:inline-block;width:14px;height:12px;vertical-align:-2px;border:1px solid #999;margin:0 4px 0 12px}}
ul{{margin:6px 0 0 18px;padding:0;font-size:12px;columns:2}} code{{font-size:11.5px}}
.more{{color:#666;font-style:italic;margin-top:4px}}
</style></head><body><h1>{html.escape(args.title)}</h1>
<p class="sub">Berkas: <code>{html.escape(src.name)}</code> · {len(wb.worksheets)} sheet · sheet <b>{html.escape(ws.title)}</b> {prot}</p>
<div class="tabs">{''.join(f'<span class="{"on" if w.title == ws.title else ""}">{html.escape(w.title)}</span>' for w in wb.worksheets)}</div>
<div class="wrap">{''.join(f'<div>{p}</div>' for p in panels)}</div>
{f'<p class="more">… {more} baris lagi tidak ditampilkan</p>' if more > 0 else ''}
<p class="legend"><span style="background:#FFF2CC"></span>sel isian (tidak terkunci)
<span style="background:#D9E1F2"></span>penanda bagian <span style="background:#E7E6E6"></span>judul kolom (terkunci)
<span style="background:#fff"></span>sel lain terkunci</p>
<p class="legend" style="margin-top:4px"><b>Daftar pilihan dan batas angka:</b></p><ul>{''.join(f'<li>{n}</li>' for n in notes)}</ul>
</body></html>"""
page_path = out.with_suffix('.html')
page_path.write_text(page, encoding='utf-8')
rows_shown = max((split - 1, last - split + 1) if split else (last,))
height = 190 + int(rows_shown * 17.5) + (len(notes) + 1) // 2 * 17 + 30
subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--no-first-run',
                '--no-default-browser-check', '--disable-extensions', '--user-data-dir=/tmp/storyboard/chrome-prof',
                f'--screenshot={out}', f'--window-size={args.width},{height}', page_path.as_uri()],
               check=True, capture_output=True, timeout=90)
print(out, height)
