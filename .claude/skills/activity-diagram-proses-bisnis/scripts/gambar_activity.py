#!/usr/bin/env python3
"""Penggambar activity diagram swimlane satu lembar (SVG -> PDF).

Membaca berkas data Python (lihat contoh di
obe-django/docs/iconix/brief-activity-proses-bisnis/sumber/e2e_data.py),
lalu menulis <keluaran>.svg dan <keluaran>.html. Bila Google Chrome ada,
juga menulis <keluaran>.pdf (satu halaman) dan <keluaran>.png (pratinjau).

Pemakaian:
  python3 gambar_activity.py data.py keluaran_tanpa_ekstensi

Semua ukuran dalam milimeter. Hanya pustaka standar.
"""
import html
import math
import os
import runpy
import shutil
import subprocess
import sys

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


class Kanvas:
    def __init__(self, data):
        self.d = data
        p = data["PAGE"]
        self.W, self.H, self.m = p["w"], p["h"], p["margin"]
        self.title_h = p.get("title_h", 8)
        self.head_h = p.get("head_h", 9)
        self.phase_w = p.get("phase_w", 10)
        self.gap = p.get("gap", 10)
        self.font = p.get("font", 2.9)
        self.small = p.get("small", 2.5)
        self.lanes = data["LANES"]
        ncol = len(data["COLUMNS"])
        self.col_w = (self.W - 2 * self.m - (ncol - 1) * self.gap) / ncol
        self.lane_w = (self.col_w - self.phase_w) / len(self.lanes)
        self.top = self.m + self.title_h
        self.rows_top = self.top + self.head_h
        self.rows_h = self.H - self.m - self.rows_top
        self.row_h = []
        for c in data["COLUMNS"]:
            self.row_h.append(self.rows_h / c["rows"])
        self.out = []
        self.nodes = {}
        for n in data["NODES"]:
            self.nodes[n["id"]] = dict(n)

    # ---------- koordinat ----------
    def col_x0(self, col):
        return self.m + col * (self.col_w + self.gap)

    def lane_x0(self, col, lane):
        return self.col_x0(col) + self.phase_w + self.lanes.index(lane) * self.lane_w

    def lx(self, col, lane, xo=0.0):
        return self.lane_x0(col, lane) + (0.5 + xo) * self.lane_w

    def ry(self, col, row):
        return self.rows_top + (row + 0.5) * self.row_h[col]

    def xspec(self, col, spec):
        kind = spec[0]
        if kind == "lane":
            return self.lx(col, spec[1], spec[2])
        if kind == "edge":
            x0 = self.lane_x0(col, spec[1])
            return x0 + spec[3] if spec[2] == "L" else x0 + self.lane_w - spec[3]
        raise ValueError(spec)

    # ---------- teks ----------
    def wrap(self, text, width, size):
        maxc = max(4, int(width / (0.52 * size)))
        lines, cur = [], ""
        for w in text.split():
            if not cur:
                cur = w
            elif len(cur) + 1 + len(w) <= maxc:
                cur += " " + w
            else:
                lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
        return lines

    def text(self, x, y, s, size, anchor="middle", weight="normal", style="normal", rotate=None):
        tr = f' transform="rotate({rotate} {x:.2f} {y:.2f})"' if rotate is not None else ""
        self.out.append(
            f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size}" text-anchor="{anchor}" '
            f'font-weight="{weight}" font-style="{style}" dominant-baseline="middle"{tr}>{html.escape(s)}</text>')

    def multiline(self, cx, cy, lines, size, anchor="middle", style="normal"):
        lh = size * 1.22
        y0 = cy - (len(lines) - 1) * lh / 2
        for i, ln in enumerate(lines):
            self.text(cx, y0 + i * lh, ln, size, anchor, style=style)

    # ---------- geometri node ----------
    def geom(self, n):
        if "_g" in n:
            return n["_g"]
        col = n["col"]
        cx = self.lx(col, n["lane"], n.get("xo", 0.0))
        cy = self.ry(col, n["row"])
        j = n["type"]
        g = {"cx": cx, "cy": cy}
        if j in ("aksi", "aksi panggil"):
            w = n.get("w", 0.86) * self.lane_w
            lines = self.wrap(n["label"], w - 3.0, self.font)
            h = len(lines) * self.font * 1.22 + 2.6
            g.update(w=w, h=h, lines=lines)
        elif j in ("keputusan", "merge"):
            g.update(d=3.3)
        elif j in ("fork", "join"):
            a, b = n["span"]
            g.update(x1=self.lx(col, a[0], a[1]), x2=self.lx(col, b[0], b[1]), t=1.6)
        elif j == "awal":
            g.update(r=2.3)
        elif j == "akhir":
            g.update(r=2.8)
        elif j == "akhir alur":
            g.update(r=2.5)
        elif j == "konektor":
            g.update(r=3.0)
        n["_g"] = g
        return g

    def anchor(self, n, side, x_hint=None):
        g = self.geom(n)
        cx, cy, j = g["cx"], g["cy"], n["type"]
        if j in ("aksi", "aksi panggil"):
            dx, dy = g["w"] / 2, g["h"] / 2
        elif j in ("keputusan", "merge"):
            dx = dy = g["d"]
        elif j in ("fork", "join"):
            x = cx if x_hint is None else min(max(x_hint, g["x1"]), g["x2"])
            return (x, cy - g["t"] / 2) if side == "top" else (x, cy + g["t"] / 2)
        else:
            dx = dy = g["r"]
        return {"top": (cx, cy - dy), "bottom": (cx, cy + dy),
                "left": (cx - dx, cy), "right": (cx + dx, cy)}[side]

    # ---------- menggambar node ----------
    def draw_node(self, n):
        g = self.geom(n)
        cx, cy, j = g["cx"], g["cy"], n["type"]
        if j in ("aksi", "aksi panggil"):
            w, h = g["w"], g["h"]
            self.out.append(f'<rect x="{cx-w/2:.2f}" y="{cy-h/2:.2f}" width="{w:.2f}" height="{h:.2f}" '
                            f'rx="2.2" ry="2.2" fill="#fff" stroke="#000" stroke-width="0.4"/>')
            self.multiline(cx, cy, g["lines"], self.font)
            if j == "aksi panggil":
                x, y = cx + w / 2 - 3.2, cy + h / 2 - 1.2
                self.out.append(f'<path d="M{x:.2f},{y:.2f} v-2.2 M{x-1.2:.2f},{y:.2f} v-1.6 h2.4 v1.6" '
                                f'fill="none" stroke="#000" stroke-width="0.3"/>')
        elif j in ("keputusan", "merge"):
            d = g["d"]
            self.out.append(f'<path d="M{cx:.2f},{cy-d:.2f} L{cx+d:.2f},{cy:.2f} L{cx:.2f},{cy+d:.2f} '
                            f'L{cx-d:.2f},{cy:.2f} Z" fill="#fff" stroke="#000" stroke-width="0.4"/>')
            if j == "keputusan":
                # Pertanyaan dilipat ke lebar qw (mm) dan diletakkan di sisi yang kosong.
                pos = n.get("qpos", "left")
                q = self.wrap(n["label"], n.get("qw", 24), self.small)
                lh = self.small * 1.22
                if pos == "left":
                    self.multiline(cx - d - 1.2, cy, q, self.small, "end", "italic")
                elif pos == "right":
                    self.multiline(cx + d + 1.2, cy, q, self.small, "start", "italic")
                elif pos in ("above-left", "above-right"):
                    yb = cy - d - 1.6 - (len(q) - 1) * lh / 2
                    if pos == "above-left":
                        self.multiline(cx - 1.0, yb, q, self.small, "end", "italic")
                    else:
                        self.multiline(cx + 1.0, yb, q, self.small, "start", "italic")
        elif j in ("fork", "join"):
            self.out.append(f'<rect x="{g["x1"]:.2f}" y="{cy-g["t"]/2:.2f}" width="{g["x2"]-g["x1"]:.2f}" '
                            f'height="{g["t"]:.2f}" fill="#000"/>')
        elif j == "awal":
            self.out.append(f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{g["r"]}" fill="#000"/>')
        elif j == "akhir":
            self.out.append(f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{g["r"]}" fill="#fff" stroke="#000" stroke-width="0.4"/>'
                            f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{g["r"]-1.0}" fill="#000"/>')
        elif j == "akhir alur":
            r, k = g["r"], g["r"] * 0.7071
            self.out.append(f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r}" fill="#fff" stroke="#000" stroke-width="0.4"/>'
                            f'<path d="M{cx-k:.2f},{cy-k:.2f} L{cx+k:.2f},{cy+k:.2f} M{cx+k:.2f},{cy-k:.2f} '
                            f'L{cx-k:.2f},{cy+k:.2f}" stroke="#000" stroke-width="0.4"/>')
        elif j == "konektor":
            self.out.append(f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{g["r"]}" fill="#fff" stroke="#000" stroke-width="0.4"/>')
            self.text(cx, cy + 0.1, n["label"], self.font, weight="bold")

    # ---------- alur ----------
    def route(self, e):
        a, b = self.nodes[e["from"]], self.nodes[e["to"]]
        col = a["col"]
        if b["col"] != col:
            raise ValueError(f"alur {e['from']}->{e['to']} lintas kolom; pakai konektor")
        steps = e.get("route")
        ga, gb = self.geom(a), self.geom(b)
        if steps is None:
            bars = ("fork", "join")
            if a["type"] in bars:
                p0 = self.anchor(a, "bottom", gb["cx"])
                return [p0, self.anchor(b, "top")] if abs(p0[0] - gb["cx"]) < 0.3 else \
                    [p0, (p0[0], (p0[1] + self.anchor(b, "top")[1]) / 2), (gb["cx"], (p0[1] + self.anchor(b, "top")[1]) / 2), self.anchor(b, "top")]
            if b["type"] in bars:
                p0 = self.anchor(a, "bottom")
                inside = gb["x1"] <= p0[0] <= gb["x2"]
                p1 = self.anchor(b, "top", p0[0] if inside else gb["cx"])
                return [p0, p1] if abs(p0[0] - p1[0]) < 0.3 else [p0, (p0[0], p1[1] - 2.5), (p1[0], p1[1] - 2.5), p1]
            if abs(ga["cy"] - gb["cy"]) < 0.5:
                if gb["cx"] > ga["cx"]:
                    return [self.anchor(a, "right"), self.anchor(b, "left")]
                return [self.anchor(a, "left"), self.anchor(b, "right")]
            if gb["cy"] < ga["cy"]:
                raise ValueError(f"alur balik {e['from']}->{e['to']} butuh route")
            p0, p3 = self.anchor(a, "bottom"), self.anchor(b, "top")
            if abs(p0[0] - p3[0]) < 0.3:
                return [p0, (p0[0], p3[1])]
            ym = (p0[1] + p3[1]) / 2
            return [p0, (p0[0], ym), (p3[0], ym), p3]
        pts = []
        cur = None
        entry = "top"
        for st in steps:
            k = st[0]
            if k == "exit":
                cur = self.anchor(a, st[1])
                pts.append(cur)
            elif k == "x":
                cur = (self.xspec(col, st[1]), cur[1])
                pts.append(cur)
            elif k == "y":
                cur = (cur[0], self.ry(col, st[1]))
                pts.append(cur)
            elif k == "entry":
                entry = st[1]
        end = self.anchor(b, entry, cur[0])
        if abs(cur[0] - end[0]) > 0.2 and abs(cur[1] - end[1]) > 0.2:
            pts.append((end[0], cur[1]) if entry in ("top", "bottom") else (cur[0], end[1]))
        pts.append(end)
        return pts

    def draw_edge(self, e):
        pts = self.route(e)
        d = "M" + " L".join(f"{x:.2f},{y:.2f}" for x, y in pts)
        self.out.append(f'<path d="{d}" fill="none" stroke="#000" stroke-width="0.35"/>')
        (x1, y1), (x2, y2) = pts[-2], pts[-1]
        ang = math.atan2(y2 - y1, x2 - x1)
        L, s = 2.2, math.radians(24)
        a1 = (x2 - L * math.cos(ang - s), y2 - L * math.sin(ang - s))
        a2 = (x2 - L * math.cos(ang + s), y2 - L * math.sin(ang + s))
        self.out.append(f'<path d="M{a1[0]:.2f},{a1[1]:.2f} L{x2:.2f},{y2:.2f} L{a2[0]:.2f},{a2[1]:.2f}" '
                        f'fill="none" stroke="#000" stroke-width="0.35"/>')
        g = e.get("guard")
        if g:
            (sx, sy), (nx, ny) = pts[0], pts[1]
            if abs(ny - sy) > abs(nx - sx):
                if ny > sy:
                    self.text(sx + 1.0, sy + 3.0, g, self.small, "start")
                else:
                    self.text(sx + 1.0, sy - 2.2, g, self.small, "start")
            elif nx < sx:
                self.text(sx - 1.0, sy - 1.8, g, self.small, "end")
            else:
                self.text(sx + 1.0, sy - 1.8, g, self.small, "start")

    def draw_note(self, nt):
        tgt = self.nodes[nt["to"]]
        col = tgt["col"]
        cx = self.lx(col, nt["lane"], nt.get("xo", 0.0))
        cy = self.ry(col, nt["row"])
        w = nt.get("w", 0.8) * self.lane_w
        lines = self.wrap(nt["text"], w - 3, self.small)
        h = len(lines) * self.small * 1.22 + 2.4
        x0, y0, f = cx - w / 2, cy - h / 2, 2.0
        self.out.append(f'<path d="M{x0:.2f},{y0:.2f} h{w-f:.2f} l{f},{f} v{h-f:.2f} h{-w:.2f} Z '
                        f'M{x0+w-f:.2f},{y0:.2f} v{f} h{f}" fill="#fff" stroke="#000" stroke-width="0.3"/>')
        self.multiline(cx, cy, lines, self.small)
        gt = self.geom(tgt)
        side = nt.get("side", "right" if gt["cx"] > cx else "left")
        if side == "right":
            p, q = (x0 + w, cy), self.anchor(tgt, "left")
        else:
            p, q = (x0, cy), self.anchor(tgt, "right")
        self.out.append(f'<path d="M{p[0]:.2f},{p[1]:.2f} L{q[0]:.2f},{q[1]:.2f}" stroke="#000" '
                        f'stroke-width="0.3" stroke-dasharray="1.2,0.9" fill="none"/>')

    # ---------- bingkai ----------
    def draw_frame(self):
        d = self.d
        self.text(self.m, self.m + 3.2, d["TITLE"], 4.2, "start", weight="bold")
        if d.get("SUBTITLE"):
            self.text(self.W - self.m, self.m + 3.2, d["SUBTITLE"], self.small, "end")
        for ci, c in enumerate(d["COLUMNS"]):
            x0, y0 = self.col_x0(ci), self.top
            h = self.H - self.m - y0
            self.out.append(f'<rect x="{x0:.2f}" y="{y0:.2f}" width="{self.col_w:.2f}" height="{h:.2f}" '
                            f'fill="none" stroke="#000" stroke-width="0.5"/>')
            self.out.append(f'<line x1="{x0:.2f}" y1="{y0+self.head_h:.2f}" x2="{x0+self.col_w:.2f}" '
                            f'y2="{y0+self.head_h:.2f}" stroke="#000" stroke-width="0.5"/>')
            self.text(x0 + self.phase_w / 2, y0 + self.head_h / 2, "Tahap", self.small, weight="bold")
            for i, ln in enumerate(self.lanes):
                lx0 = x0 + self.phase_w + i * self.lane_w
                self.out.append(f'<line x1="{lx0:.2f}" y1="{y0:.2f}" x2="{lx0:.2f}" y2="{y0+h:.2f}" '
                                f'stroke="#000" stroke-width="0.4"/>')
                self.text(lx0 + self.lane_w / 2, y0 + self.head_h / 2, ln, 3.6, weight="bold")
            for k, (r0, r1, label) in enumerate(c["phases"]):
                ya = self.rows_top + r0 * self.row_h[ci]
                yb = self.rows_top + (r1 + 1) * self.row_h[ci]
                if k > 0:
                    self.out.append(f'<line x1="{x0:.2f}" y1="{ya:.2f}" x2="{x0+self.col_w:.2f}" y2="{ya:.2f}" '
                                    f'stroke="#000" stroke-width="0.3" stroke-dasharray="2.5,1.5"/>')
                self.text(x0 + self.phase_w / 2, (ya + yb) / 2, label, 3.1, weight="bold", rotate=-90)

    def render(self):
        self.draw_frame()
        for e in self.d["EDGES"]:
            self.draw_edge(e)
        for nt in self.d.get("NOTES", []):
            self.draw_note(nt)
        for n in self.nodes.values():
            self.draw_node(n)
        body = "\n".join(self.out)
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.W}mm" height="{self.H}mm" '
                f'viewBox="0 0 {self.W} {self.H}" font-family="Arial, Helvetica, sans-serif">\n'
                f'<rect width="{self.W}" height="{self.H}" fill="#fff"/>\n{body}\n</svg>\n')


def main():
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(2)
    data = runpy.run_path(sys.argv[1])
    k = Kanvas(data)
    svg = k.render()
    base = sys.argv[2]
    with open(base + ".svg", "w", encoding="utf-8") as f:
        f.write(svg)
    page = (f"@page {{ size: {k.W}mm {k.H}mm; margin: 0 }} "
            f"html,body {{ margin:0; padding:0; width:{k.W}mm; height:{k.H}mm; overflow:hidden }} "
            "svg { display:block }")
    with open(base + ".html", "w", encoding="utf-8") as f:
        f.write(f"<!doctype html><html><head><meta charset='utf-8'><style>{page}</style></head>"
                f"<body>{svg}</body></html>")
    print("SVG :", base + ".svg")
    if os.path.exists(CHROME):
        url = "file://" + os.path.abspath(base + ".html")
        common = [CHROME, "--headless=new", "--disable-gpu", "--no-first-run",
                  "--no-default-browser-check", "--hide-scrollbars"]
        subprocess.run(common + ["--no-pdf-header-footer", f"--print-to-pdf={os.path.abspath(base)}.pdf", url],
                       check=True, capture_output=True)
        px_w, px_h = int(k.W / 25.4 * 96), int(k.H / 25.4 * 96)
        subprocess.run(common + [f"--window-size={px_w},{px_h}", "--force-device-scale-factor=1",
                                 f"--screenshot={os.path.abspath(base)}.png", url],
                       check=True, capture_output=True)
        raw = open(base + ".pdf", "rb").read()
        pages = raw.count(b"/Type /Page") - raw.count(b"/Type /Pages")
        print("PDF :", base + ".pdf", f"({pages} halaman)")
        print("PNG :", base + ".png")
    else:
        print("Chrome tidak ditemukan; buka .html di browser lalu cetak ke PDF.")


if __name__ == "__main__":
    main()
