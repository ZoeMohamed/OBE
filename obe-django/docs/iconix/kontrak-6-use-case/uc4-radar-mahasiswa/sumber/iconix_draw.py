"""Penggambar diagram ICONIX hitam putih (domain model, robustness, sequence) tanpa PlantUML.

Satu spesifikasi Python menghasilkan DUA keluaran yang isinya sama:
  1. teks PlantUML (.puml) — sumber resmi, bisa dirender PlantUML bila kelak tersedia;
  2. gambar SVG → PNG lewat Chrome headless (karena PlantUML/Graphviz tidak terpasang).
Tidak ada data yang dikirim ke server mana pun.
"""
import html
import math
import subprocess
from pathlib import Path

CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
FONT = 'Arial, Helvetica, sans-serif'
INK = '#111'

# Lebar karakter Arial (satuan em) untuk memperkirakan panjang teks.
_NARROW = set("iljI.,:;|!'`()[]{}/\\ft ")
_WIDE = set('mwMW@%')
_CAPS = set('ABCDEFGHKNOPQRSUVXYZ&')


def tw(text, size, bold=False):
    w = 0.0
    for ch in str(text):
        if ch in _NARROW:
            w += 0.30
        elif ch in _WIDE:
            w += 0.86
        elif ch in _CAPS:
            w += 0.69
        elif ch in 'Jr':
            w += 0.40
        elif ch.isdigit():
            w += 0.56
        elif ch in '«»':
            w += 0.56
        else:
            w += 0.54
    return w * size * (1.07 if bold else 1.0)


def wrap(text, size, maxw, bold=False):
    out = []
    for para in str(text).split('\n'):
        words, line = para.split(' '), ''
        for word in words:
            trial = (line + ' ' + word).strip()
            if line and tw(trial, size, bold) > maxw:
                out.append(line)
                line = word
            else:
                line = trial
        out.append(line)
    return out


def esc(s):
    return html.escape(str(s), quote=True)


class SVG:
    def __init__(self, w, h):
        self.w, self.h, self.items = w, h, []

    def add(self, s):
        self.items.append(s)

    def line(self, x1, y1, x2, y2, dash=None, width=1.4, marker=None):
        d = f' stroke-dasharray="{dash}"' if dash else ''
        m = f' marker-end="url(#{marker})"' if marker else ''
        self.add(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{INK}" '
                 f'stroke-width="{width}"{d}{m}/>')

    def poly(self, pts, dash=None, width=1.4, marker=None, fill='none', close=False):
        d = 'M' + ' L'.join(f'{x:.1f},{y:.1f}' for x, y in pts) + (' Z' if close else '')
        da = f' stroke-dasharray="{dash}"' if dash else ''
        m = f' marker-end="url(#{marker})"' if marker else ''
        self.add(f'<path d="{d}" fill="{fill}" stroke="{INK}" stroke-width="{width}"{da}{m}/>')

    def rect(self, x, y, w, h, fill='#fff', width=1.4, dash=None, stroke=INK):
        da = f' stroke-dasharray="{dash}"' if dash else ''
        self.add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{fill}" '
                 f'stroke="{stroke}" stroke-width="{width}"{da}/>')

    def circle(self, cx, cy, r, fill='#fff', width=1.5):
        self.add(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r}" fill="{fill}" stroke="{INK}" stroke-width="{width}"/>')

    def text(self, x, y, s, size=12, anchor='start', bold=False, italic=False, bg=False, pad=2):
        if bg:
            w = tw(s, size, bold)
            x0 = x - (w / 2 if anchor == 'middle' else w if anchor == 'end' else 0)
            self.add(f'<rect x="{x0 - pad:.1f}" y="{y - size + 1:.1f}" width="{w + 2 * pad:.1f}" '
                     f'height="{size + 3:.1f}" fill="#fff"/>')
        st = (' font-weight="bold"' if bold else '') + (' font-style="italic"' if italic else '')
        self.add(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}"{st}>{esc(s)}</text>')

    def rich(self, x, y, parts, size=12, bg=False):
        """parts: [(teks, tebal)] dalam satu baris, rata kiri."""
        if bg:
            w = sum(tw(t, size, b) for t, b in parts)
            self.add(f'<rect x="{x - 2:.1f}" y="{y - size + 1:.1f}" width="{w + 4:.1f}" height="{size + 3:.1f}" fill="#fff"/>')
        spans = ''.join(('<tspan font-weight="bold">' if b else '<tspan>') + esc(t) + '</tspan>' for t, b in parts)
        self.add(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" xml:space="preserve">{spans}</text>')

    def render(self):
        defs = ('<defs>'
                '<marker id="fill" viewBox="0 0 10 10" refX="10" refY="5" markerWidth="9" markerHeight="9" '
                'orient="auto-start-reverse" markerUnits="userSpaceOnUse"><path d="M0,0 L10,5 L0,10 Z" fill="#111"/></marker>'
                '<marker id="open" viewBox="0 0 10 10" refX="10" refY="5" markerWidth="10" markerHeight="10" '
                'orient="auto-start-reverse" markerUnits="userSpaceOnUse"><path d="M0,0 L10,5 L0,10" fill="none" '
                'stroke="#111" stroke-width="1.4"/></marker>'
                '</defs>')
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
                f'viewBox="0 0 {self.w} {self.h}" font-family="{FONT}" fill="{INK}">'
                f'<rect width="100%" height="100%" fill="#fff"/>{defs}' + '\n'.join(self.items) + '</svg>')


def to_png(svg, png, scale=1.5, workdir=Path('/tmp/storyboard/render')):
    workdir.mkdir(parents=True, exist_ok=True)
    png = Path(png).resolve()
    page = workdir / (png.stem + '.html')
    page.write_text(f'<!doctype html><html><head><meta charset="utf-8"><style>html,body{{margin:0;'
                    f'width:{svg.w}px;height:{svg.h}px}}svg{{display:block}}</style></head><body>'
                    f'{svg.render()}</body></html>', encoding='utf-8')
    (workdir / (png.stem + '.svg')).write_text(svg.render(), encoding='utf-8')
    subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--no-first-run',
                    '--no-default-browser-check', '--disable-extensions', '--user-data-dir=/tmp/storyboard/chrome-prof',
                    f'--force-device-scale-factor={scale}', f'--screenshot={png}',
                    f'--window-size={int(svg.w)},{int(svg.h)}', page.as_uri()],
                   check=True, capture_output=True, timeout=120)
    return png


# ------------------------------------------------------------------ ikon ICONIX

def icon_actor(s, cx, top):
    s.circle(cx, top + 8, 8)
    s.line(cx, top + 16, cx, top + 34)
    s.line(cx - 13, top + 23, cx + 13, top + 23)
    s.line(cx, top + 34, cx - 11, top + 49)
    s.line(cx, top + 34, cx + 11, top + 49)


def icon_boundary(s, cx, cy, r=15):
    s.line(cx - r - 10, cy - r, cx - r - 10, cy + r, width=1.6)
    s.line(cx - r - 10, cy, cx - r, cy, width=1.6)
    s.circle(cx, cy, r)


def icon_control(s, cx, cy, r=15):
    s.circle(cx, cy, r)
    s.poly([(cx + 5, cy - r - 5), (cx - 2, cy - r), (cx + 5, cy - r + 5)], width=1.6)


def icon_entity(s, cx, cy, r=15):
    s.circle(cx, cy, r)
    s.line(cx - r, cy + r, cx + r, cy + r, width=1.6)


def icon_usecase(s, cx, cy, r=15):
    s.add(f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="34" ry="17" fill="#fff" stroke="{INK}" stroke-width="1.5"/>')


ICON = {'boundary': icon_boundary, 'control': icon_control, 'entity': icon_entity, 'usecase': icon_usecase}


# ------------------------------------------------------------------ robustness

def robustness(spec, png, puml):
    nodes, edges = spec['nodes'], spec['edges']
    s = SVG(spec['w'], spec['h'])
    s.text(20, 28, spec['title'], 16, bold=True)
    if spec.get('subtitle'):
        s.text(20, 47, spec['subtitle'], 12)

    def radius(n, dx):
        if n['kind'] == 'actor':
            return 32
        if n['kind'] == 'boundary' and dx < 0:
            return 29
        if n['kind'] == 'usecase':
            return 34 if abs(dx) > 20 else 18
        return 20

    label_boxes = []
    for e in edges:
        a, b = nodes[e['a']], nodes[e['b']]
        pts = [(a['x'], a['y'])] + list(e.get('via', [])) + [(b['x'], b['y'])]
        (x1, y1), (x2, y2) = pts[0], pts[-1]
        nx1, ny1 = pts[1]
        nx2, ny2 = pts[-2]
        d1 = math.hypot(nx1 - x1, ny1 - y1) or 1
        d2 = math.hypot(x2 - nx2, y2 - ny2) or 1
        r1, r2 = radius(a, nx1 - x1), radius(b, nx2 - x2)
        pts[0] = (x1 + (nx1 - x1) / d1 * r1, y1 + (ny1 - y1) / d1 * r1)
        pts[-1] = (x2 - (x2 - nx2) / d2 * (r2 + 2), y2 - (y2 - ny2) / d2 * (r2 + 2))
        off = e.get('off', 0)
        if off:
            dx, dy = pts[-1][0] - pts[0][0], pts[-1][1] - pts[0][1]
            L = math.hypot(dx, dy) or 1
            ox, oy = -dy / L * off, dx / L * off
            pts = [(x + ox, y + oy) for x, y in pts]
        arrow = e.get('arrow', a['kind'] != 'actor' and b['kind'] != 'actor')
        s.poly(pts, marker='fill' if arrow else None)
        if e.get('label'):
            t = e.get('t', 0.5)
            seg = pts[-2:] if len(pts) > 2 and e.get('label_last') else pts[:2] if len(pts) > 2 else pts
            lx = seg[0][0] + (seg[1][0] - seg[0][0]) * t + e.get('lx', 0)
            ly = seg[0][1] + (seg[1][1] - seg[0][1]) * t + 4 + e.get('ly', 0)
            label_boxes.append((lx, ly, e['label']))
    for lx, ly, text in label_boxes:
        s.text(lx, ly, text, 11, anchor='middle', italic=True, bg=True)
    for key, n in nodes.items():
        x, y = n['x'], n['y']
        if n['kind'] == 'actor':
            icon_actor(s, x, y - 26)
            s.text(x, y + 40, n['label'], 13, anchor='middle', bold=True, bg=True)
            continue
        ICON[n['kind']](s, x, y)
        lines = n['label'].split('\n')
        pos = n.get('lab', 'below')
        size = 12
        refs = n.get('refs', '')
        if pos == 'right':
            s.text(x + 24, y + (0 if refs else 4), lines[0], size, bold=n['kind'] != 'control', bg=True)
            if refs:
                s.text(x + 24, y + 14, refs, 9.5, bg=True)
            continue
        block = len(lines) * 14 + (12 if refs else 0)
        if pos == 'below':
            ty = y + 33
        elif pos == 'above':
            ty = y - 22 - block + 10
        for i, line in enumerate(lines):
            s.text(x, ty + i * 14, line, size, anchor='middle', bold=n['kind'] != 'control', bg=True)
        if refs:
            s.text(x, ty + len(lines) * 14 - 1, refs, 9.5, anchor='middle', bg=True)
    if spec.get('legend'):
        lx, ly = spec['legend_xy']
        for i, line in enumerate(spec['legend']):
            s.text(lx, ly + i * 15, line, 11.5)
    to_png(s, png)

    # --- PlantUML
    out = [f'@startuml {Path(puml).stem}', "' Dibuat dari spesifikasi Python yang sama dengan PNG (lihat README).",
           'skinparam monochrome true', 'skinparam shadowing false', 'skinparam defaultFontName Arial',
           'skinparam defaultTextAlignment center', 'left to right direction', '',
           f'title {spec["title"]}', '']
    kw = {'actor': 'actor', 'boundary': 'boundary', 'control': 'control', 'entity': 'entity', 'usecase': 'usecase'}
    for key, n in nodes.items():
        label = n['label'].replace('\n', '\\n')
        if n.get('refs'):
            label += f'\\n<size:9>{n["refs"]}</size>'
        out.append(f'{kw[n["kind"]]} "{label}" as {key}')
    out.append('')
    for e in edges:
        a, b = nodes[e['a']], nodes[e['b']]
        arrow = e.get('arrow', a['kind'] != 'actor' and b['kind'] != 'actor')
        lab = f' : {e["label"]}' if e.get('label') else ''
        out.append(f'{e["a"]} {"-->" if arrow else "--"} {e["b"]}{lab}')
    if spec.get('legend'):
        out += ['', 'legend left'] + spec['legend'] + ['endlegend']
    out.append('@enduml')
    Path(puml).write_text('\n'.join(out) + '\n', encoding='utf-8')


def check_robustness(spec, min_icon=26):
    """Laporkan garis yang menembus ikon atau label node lain (bukan ujungnya sendiri)."""
    nodes, problems = spec['nodes'], []

    def seg_dist(px, py, x1, y1, x2, y2):
        dx, dy = x2 - x1, y2 - y1
        L2 = dx * dx + dy * dy or 1
        t = max(0, min(1, ((px - x1) * dx + (py - y1) * dy) / L2))
        return math.hypot(px - (x1 + t * dx), py - (y1 + t * dy))

    def seg_hits_rect(x1, y1, x2, y2, rx0, ry0, rx1, ry1):
        for i in range(41):
            t = i / 40
            x, y = x1 + (x2 - x1) * t, y1 + (y2 - y1) * t
            if rx0 <= x <= rx1 and ry0 <= y <= ry1:
                return True
        return False

    boxes = {}
    for k, n in nodes.items():
        if n['kind'] == 'actor':
            continue
        lines = n['label'].split('\n') + ([n['refs']] if n.get('refs') else [])
        w = max(tw(l, 12, True) for l in lines) + 4
        if n.get('lab') == 'right':
            boxes[k] = (n['x'] + 22, n['y'] - 12, n['x'] + 22 + w, n['y'] + 18)
            continue
        if n.get('lab') == 'above':
            block = len(n['label'].split('\n')) * 14 + (12 if n.get('refs') else 0)
            ty = n['y'] - 22 - block + 10
            boxes[k] = (n['x'] - w / 2, ty - 12, n['x'] + w / 2, ty - 12 + block)
            continue
        top = n['y'] + 21
        boxes[k] = (n['x'] - w / 2, top, n['x'] + w / 2, top + len(lines) * 14)
    for e in spec['edges']:
        pts = [(nodes[e['a']]['x'], nodes[e['a']]['y'])] + list(e.get('via', [])) + [(nodes[e['b']]['x'], nodes[e['b']]['y'])]
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            for k, n in nodes.items():
                if k in (e['a'], e['b']):
                    continue
                d = seg_dist(n['x'], n['y'], x1, y1, x2, y2)
                if d < min_icon:
                    problems.append(f"{e['a']}->{e['b']} menembus ikon {k} (jarak {d:.0f})")
                if k in boxes and seg_hits_rect(x1, y1, x2, y2, *boxes[k]):
                    problems.append(f"{e['a']}->{e['b']} menembus label {k}")
    return problems


ALLOWED = {('actor', 'boundary'), ('boundary', 'actor'), ('boundary', 'control'), ('control', 'boundary'),
           ('control', 'entity'), ('entity', 'control'), ('control', 'control'), ('control', 'usecase')}


def check_rules(spec, sentence_ids=()):
    """Aturan Rosenberg: sambungan yang diizinkan + setiap kalimat muncul di refs elemen."""
    import re
    nodes, out = spec['nodes'], []
    for e in spec['edges']:
        pair = (nodes[e['a']]['kind'], nodes[e['b']]['kind'])
        if pair not in ALLOWED:
            out.append(f"sambungan terlarang {e['a']}({pair[0]}) -> {e['b']}({pair[1]})")
    seen = set()
    for n in nodes.values():
        for part in n.get('refs', '').replace(' ', '').split('·'):
            m = re.match(r'(\d+[a-z]?)\.(\d+)–\1\.(\d+)$', part)
            if m:
                seen |= {f'{m.group(1)}.{i}' for i in range(int(m.group(2)), int(m.group(3)) + 1)}
            elif part:
                seen.add(part)
    missing = [sid for sid in sentence_ids if sid not in seen]
    if missing:
        out.append('kalimat tidak muncul: ' + ', '.join(missing))
    return out


# ------------------------------------------------------------------ sequence

def sequence(spec, png, puml):
    lifelines = spec['lifelines']  # [(id, kind, label)]
    steps = spec['steps']
    M = spec.get('margin', 420)
    gaps = spec.get('gaps', {})
    xs, x = {}, M + 70
    for i, (lid, kind, label) in enumerate(lifelines):
        if i:
            x += gaps.get(lid, spec.get('gap', 128))
        xs[lid] = x
    width = x + spec.get('right', 200)
    LAB_W = spec.get('label_w', 118)
    head_lines = {lid: wrap(label, 12, LAB_W, True) for lid, kind, label in lifelines}
    TOP = spec.get('top', 44)
    head_bottom = TOP + 92 + max(len(v) for v in head_lines.values()) * 14

    # --- pohon fragmen untuk menentukan lebar bingkai
    def build(i, depth):
        node = {'children': [], 'lls': set(), 'depth': depth}
        while i < len(steps):
            st = steps[i]
            t = st['t']
            if t == 'frag':
                child, i = build(i + 1, depth + 1)
                child['step'] = st
                node['children'].append(child)
                node['lls'] |= child['lls']
                continue
            if t == 'end':
                return node, i + 1
            if t in ('msg', 'ret'):
                node['lls'] |= {st['a'], st['b']}
            elif t == 'self':
                node['lls'].add(st['a'])
                node['xhi'] = max(node.get('xhi', 0), xs[st['a']] + 44 + tw('99 ' + st['label'], 11.5))
            elif t == 'note':
                node['lls'] |= set(st['over'])
            i += 1
        return node, i

    root, _ = build(0, 0)
    extents = {}

    def measure(node):
        lo = min((xs[l] for l in node['lls']), default=M + 70)
        hi = max((xs[l] for l in node['lls']), default=M + 70)
        hi = max(hi, node.get('xhi', 0) - 30)
        for ch in node['children']:
            clo, chi = measure(ch)
            lo, hi = min(lo, clo - 12), max(hi, chi + 12)
        if 'step' in node:
            st = node['step']
            lo, hi = lo - 22, hi + st.get('extra_right', 30)
            if 'span' in st:
                lo, hi = xs[st['span'][0]] - 22 - st.get('pad', 0), xs[st['span'][1]] + st.get('extra_right', 30)
            extents[id(st)] = (lo, hi)
        return lo, hi

    measure(root)

    # --- tata letak vertikal
    s_items = []  # disimpan dulu, karena tinggi kanvas baru diketahui di akhir
    y = head_bottom + 24
    margin_bottom = 0
    pending = []
    frag_stack = []
    numbered = 0
    MARGIN_SIZE, MARGIN_LH = 11.5, 14.5

    def place_margin(at_y):
        nonlocal margin_bottom
        top = at_y - 11
        for ref, text in pending:
            lines = wrap(text, MARGIN_SIZE, M - 58 - tw(ref, MARGIN_SIZE, True))
            s_items.append(('margin', top + 10, ref, lines))
            top += len(lines) * MARGIN_LH + 4
        margin_bottom = top
        pending.clear()

    def row(need):
        nonlocal y
        if pending:
            y = max(y, margin_bottom + 16)
        here = y
        if pending:
            place_margin(here)
        y += need
        return here

    for st in steps:
        t = st['t']
        if t == 'uc':
            pending.append((st['id'], st['text']))
        elif t == 'frag':
            if pending:
                y = max(y, margin_bottom + 8)
            frag_stack.append((st, y))
            y += 30
        elif t == 'else':
            if pending:
                y = max(y, margin_bottom + 8)
            s_items.append(('else', y, frag_stack[-1][0], st['guard']))
            y += 28
        elif t == 'div':
            if pending:
                y = max(y, margin_bottom + 8)
            y += 8
            s_items.append(('div', y, st['text']))
            y += 34
        elif t == 'ref':
            here = row(52)
            s_items.append(('ref', here, st))
        elif t == 'end':
            fst, ytop = frag_stack.pop()
            y += 6
            s_items.append(('frag', ytop, y, fst))
            y += 14
        elif t in ('msg', 'ret'):
            here = row(34)
            if t == 'msg':
                numbered += 1
                st['num'] = numbered
            s_items.append((t, here + 12, st))
        elif t == 'self':
            here = row(44)
            numbered += 1
            st['num'] = numbered
            s_items.append(('self', here + 8, st))
        elif t == 'note':
            lines = wrap(st['text'], 11, st.get('w', 260) - 16)
            h = len(lines) * 14 + 10
            here = row(h + 14)
            s_items.append(('note', here, st, lines, h))
    if pending:
        y = max(y, margin_bottom + 8)
        place_margin(y)
        y = margin_bottom
    height = max(y, margin_bottom) + 30

    s = SVG(width, height)
    s.text(20, 28, spec['title'], 16, bold=True)
    if spec.get('subtitle'):
        s.text(20, 47, spec['subtitle'], 12)
    s.text(20, head_bottom - 4, 'Teks use case (KV-7)', 12, bold=True)
    s.line(M - 18, TOP + 30, M - 18, height - 16, width=1)
    for lid, kind, label in lifelines:
        cx = xs[lid]
        if kind == 'actor':
            icon_actor(s, cx, TOP + 26)
        else:
            ICON[kind](s, cx, TOP + 50, 16)
        for i, line in enumerate(head_lines[lid]):
            s.text(cx, TOP + 90 + i * 14, line, 12, anchor='middle', bold=True)
        s.line(cx, head_bottom - 6, cx, height - 16, dash='5 4', width=1)
    # bingkai fragmen digambar lebih dulu agar pesan berada di atasnya
    for item in s_items:
        if item[0] == 'frag':
            _, ytop, ybot, fst = item
            lo, hi = extents[id(fst)]
            s.rect(lo, ytop, hi - lo, ybot - ytop, fill='none', width=1.2)
            kind = fst['kind']
            tag_w = tw(kind, 12, True) + 18
            s.poly([(lo, ytop + 20), (lo + tag_w - 8, ytop + 20), (lo + tag_w, ytop + 12), (lo + tag_w, ytop), (lo, ytop)],
                   fill='#fff', width=1.2, close=True)
            s.text(lo + 6, ytop + 15, kind, 12, bold=True)
            s.text(lo + tag_w + 8, ytop + 15, f'[{fst["guard"]}]', 11.5, bg=True)
        elif item[0] == 'else':
            _, yy, fst, guard = item
            lo, hi = extents[id(fst)]
            s.line(lo, yy + 2, hi, yy + 2, dash='6 4', width=1.2)
            s.text(lo + 8, yy + 17, f'[{guard}]', 11.5, bg=True)
    for item in s_items:
        kind = item[0]
        if kind == 'div':
            _, yy, text = item
            s.line(M - 18, yy + 10, width - 20, yy + 10, width=1.2)
            s.line(M - 18, yy + 14, width - 20, yy + 14, width=1.2)
            w = tw(text, 12.5, True) + 24
            cx = (M + width) / 2
            s.rect(cx - w / 2, yy, w, 24, width=1.2)
            s.text(cx, yy + 17, text, 12.5, anchor='middle', bold=True)
        elif kind == 'ref':
            _, yy, st = item
            lo, hi = xs[st['over'][0]] - 30, xs[st['over'][-1]] + 30
            s.rect(lo, yy, hi - lo, 40, width=1.3)
            s.poly([(lo, yy + 20), (lo + 32, yy + 20), (lo + 40, yy + 12), (lo + 40, yy), (lo, yy)], fill='#fff', width=1.2, close=True)
            s.text(lo + 8, yy + 15, 'ref', 12, bold=True)
            s.text((lo + hi) / 2, yy + 26, st['text'], 12.5, anchor='middle', bold=True)
        elif kind == 'margin':
            _, yy, ref, lines = item
            rw = tw(ref, MARGIN_SIZE, True) + 6
            s.text(22, yy, ref, MARGIN_SIZE, bold=True)
            for i, line in enumerate(lines):
                s.text(22 + rw, yy + i * MARGIN_LH, line, MARGIN_SIZE)
        elif kind in ('msg', 'ret'):
            _, yy, st = item
            x1, x2 = xs[st['a']], xs[st['b']]
            dirn = 1 if x2 > x1 else -1
            if kind == 'msg':
                s.line(x1, yy, x2 - dirn * 1, yy, marker='fill')
                parts = [(f'{st["num"]} ', True), (st['label'], False)]
            else:
                s.line(x1, yy, x2, yy, dash='6 4', marker='open')
                parts = [(st['label'], False)]
            w = sum(tw(p, 11.5, b) for p, b in parts)
            lx = min(x1, x2) + 8 if dirn > 0 else max(x1, x2) - 8 - w
            if st.get('label_at') == 'right':
                lx = max(x1, x2) - 8 - w
            s.rich(lx, yy - 6, parts, 11.5, bg=True)
        elif kind == 'self':
            _, yy, st = item
            x0 = xs[st['a']]
            s.poly([(x0, yy), (x0 + 30, yy), (x0 + 30, yy + 18), (x0 + 2, yy + 18)], marker='fill')
            s.rich(x0 + 36, yy + 13, [(f'{st["num"]} ', True), (st['label'], False)], 11.5, bg=True)
        elif kind == 'note':
            _, yy, st, lines, h = item
            over = st['over']
            w = st.get('w', 260)
            cx = (xs[over[0]] + xs[over[-1]]) / 2 if len(over) > 1 else xs[over[0]]
            nx = cx - w / 2 + st.get('dx', 0)
            s.poly([(nx, yy), (nx + w - 10, yy), (nx + w, yy + 10), (nx + w, yy + h), (nx, yy + h)],
                   fill='#fff', width=1.1, close=True)
            s.poly([(nx + w - 10, yy), (nx + w - 10, yy + 10), (nx + w, yy + 10)], width=1.1)
            for i, line in enumerate(lines):
                s.text(nx + 8, yy + 16 + i * 14, line, 11, italic=st.get('italic', False))
    to_png(s, png, scale=spec.get('scale', 1.5))

    # --- PlantUML
    alias = {lid: f'L{i}' for i, (lid, _, _) in enumerate(lifelines)}
    out = [f'@startuml {Path(puml).stem}', "' Dibuat dari spesifikasi Python yang sama dengan PNG (lihat README).",
           'skinparam monochrome true', 'skinparam shadowing false', 'skinparam defaultFontName Arial',
           'skinparam sequenceMessageAlign left', 'skinparam noteBackgroundColor white', 'hide footbox', '',
           f'title {spec["title"]}', '']
    for lid, kind, label in lifelines:
        out.append(f'{kind} "{label}" as {alias[lid]}')
    out.append('')
    first = alias[lifelines[0][0]]
    pend = []
    for st in steps:
        t = st['t']
        if t == 'uc':
            import textwrap
            pend.append('\n'.join(textwrap.wrap(f'**{st["id"]}** {st["text"]}', 62)))
            continue
        if t == 'frag':
            out.append(f'{st["kind"]} {st["guard"]}')
        elif t == 'else':
            out.append(f'else {st["guard"]}')
        elif t == 'end':
            out.append('end')
        elif t == 'div':
            out.append(f'== {st["text"]} ==')
        elif t == 'ref':
            out.append(f'ref over {", ".join(alias[o] for o in st["over"])} : {st["text"]}')
        elif t == 'msg':
            out.append(f'{alias[st["a"]]} -> {alias[st["b"]]} : **{st["num"]}** {st["label"]}')
        elif t == 'ret':
            out.append(f'{alias[st["a"]]} --> {alias[st["b"]]} : {st["label"]}')
        elif t == 'self':
            out.append(f'{alias[st["a"]]} -> {alias[st["a"]]} : **{st["num"]}** {st["label"]}')
        elif t == 'note':
            over = ', '.join(alias[o] for o in st['over'])
            out.append(f'note over {over} : {st["text"]}')
        if pend and t in ('msg', 'ret', 'self', 'note', 'ref'):
            out.append(f'note left of {first}\n' + '\n'.join(pend) + '\nend note')
            pend = []
    if pend:
        out.append(f'note left of {first}\n' + '\n'.join(pend) + '\nend note')
    out.append('@enduml')
    Path(puml).write_text('\n'.join(out) + '\n', encoding='utf-8')
    return {st['label']: st.get('num') for st in steps if st['t'] in ('msg', 'self')}


# ------------------------------------------------------------------ domain model (class tanpa operasi)

def class_diagram(spec, png, puml):
    classes, assocs = spec['classes'], spec['assocs']
    BW = spec.get('box_w', 200)
    HEAD, LH = 26, 15
    box = {}
    for name, c in classes.items():
        h = HEAD + max(1, len(c['attrs'])) * LH + 8
        box[name] = (c['x'], c['y'], c.get('w', BW), h)
    s = SVG(spec['w'], spec['h'])
    s.text(20, 30, spec['title'], 17, bold=True)
    if spec.get('subtitle'):
        s.text(20, 50, spec['subtitle'], 12)
    for p in spec['packages']:
        x, y, w, h = p['rect']
        s.rect(x, y, w, h, fill='none', width=1.2, dash=p.get('dash'))

    def tabs():
        for p in spec['packages']:
            x, y, w, h = p['rect']
            tab = tw(p['name'], 12.5, True) + 20
            s.poly([(x, y), (x, y - 22), (x + tab, y - 22), (x + tab + 10, y)], fill='#fff', width=1.2, close=False)
            s.text(x + 10, y - 6, p['name'], 12.5, bold=True)

    def anchor(name, toward, side=None):
        x, y, w, h = box[name]
        cx, cy = x + w / 2, y + h / 2
        if side:
            sd, f = side
            return {'top': (x + w * f, y), 'bottom': (x + w * f, y + h),
                    'left': (x, y + h * f), 'right': (x + w, y + h * f)}[sd]
        tx, ty = toward
        dx, dy = tx - cx, ty - cy
        if dx == 0 and dy == 0:
            return cx, cy
        sx = (w / 2) / abs(dx) if dx else float('inf')
        sy = (h / 2) / abs(dy) if dy else float('inf')
        k = min(sx, sy)
        return cx + dx * k, cy + dy * k

    def center(name):
        x, y, w, h = box[name]
        return x + w / 2, y + h / 2

    labels = []
    for a in assocs:
        child, parent = a['child'], a['parent']
        via = a.get('via', [])
        p1 = anchor(child, via[0] if via else center(parent), a.get('cs'))
        p2 = anchor(parent, via[-1] if via else center(child), a.get('ps'))
        pts = [p1] + list(via) + [p2]
        s.poly(pts, width=1.3)

        def mult(pa, pb, text, flip):
            dx, dy = pb[0] - pa[0], pb[1] - pa[1]
            L = math.hypot(dx, dy) or 1
            ux, uy = dx / L, dy / L
            px, py = -uy * flip, ux * flip
            mx, my = pa[0] + ux * 13 + px * 10, pa[1] + uy * 13 + py * 10 + 4
            labels.append((mx, my, text))
        mult(pts[0], pts[1], a.get('cm', '*'), a.get('cflip', 1))
        mult(pts[-1], pts[-2], a.get('pm', '1'), a.get('pflip', -1))
        if a.get('role'):
            r = a['role']
            seg = (pts[0], pts[1]) if a.get('role_seg', 0) == 0 else (pts[-2], pts[-1])
            labels.append(((seg[0][0] + seg[1][0]) / 2 + a.get('rx', 0), (seg[0][1] + seg[1][1]) / 2 + a.get('ry', 0), r))
    for name, c in classes.items():
        x, y, w, h = box[name]
        s.rect(x, y, w, h, width=1.4)
        s.line(x, y + HEAD, x + w, y + HEAD, width=1.2)
        s.text(x + w / 2, y + 18, name, 13, anchor='middle', bold=True)
        for i, at in enumerate(c['attrs']):
            s.text(x + 8, y + HEAD + 13 + i * LH, at, 11.5)
    for mx, my, text in labels:
        s.text(mx, my, text, 11.5, anchor='middle', bg=True, pad=1)
    tabs()
    if spec.get('legend'):
        lx, ly = spec['legend_xy']
        for i, line in enumerate(spec['legend']):
            s.text(lx, ly + i * 15, line, 11.5)
    to_png(s, png, scale=spec.get('scale', 1.5))

    out = [f'@startuml {Path(puml).stem}', "' Dibuat dari spesifikasi Python yang sama dengan PNG (lihat README).",
           'skinparam monochrome true', 'skinparam shadowing false', 'skinparam defaultFontName Arial',
           'skinparam classAttributeIconSize 0', 'skinparam packageStyle frame', 'hide methods', 'hide circle',
           'hide stereotype', '', f'title {spec["title"]}', '']
    for p in spec['packages']:
        out.append(f'package "{p["name"]}" {{')
        for name in p['members']:
            out.append(f'  class {name} {{')
            for at in classes[name]['attrs']:
                out.append(f'    {at}')
            out.append('  }')
        out.append('}')
    out.append('')
    for a in assocs:
        role = f' : {a["role"]}' if a.get('role') else ''
        out.append(f'{a["child"]} "{a.get("cm", "*")}" -- "{a.get("pm", "1")}" {a["parent"]}{role}')
    if spec.get('legend'):
        out += ['', 'legend left'] + spec['legend'] + ['endlegend']
    out.append('@enduml')
    Path(puml).write_text('\n'.join(out) + '\n', encoding='utf-8')
