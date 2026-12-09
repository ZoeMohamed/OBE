#!/usr/bin/env python3
"""Mencetak tabel Markdown brief dari berkas data activity diagram.

Konektor (A, B, ...) tidak dihitung sebagai node: alur X -> konektor keluar
dan konektor masuk -> Y digabung menjadi satu alur logis X -> Y.

Pemakaian:
  python3 tabel_dari_data.py data.py node     # tabel node (format cek_brief.py)
  python3 tabel_dari_data.py data.py alur     # tabel alur logis
  python3 tabel_dari_data.py data.py letak    # tabel posisi untuk ilustrator
  python3 tabel_dari_data.py data.py balik    # jalur khusus (garis balik, keluar samping)
  python3 tabel_dari_data.py data.py hitung   # ringkasan jumlah
"""
import runpy
import sys
from collections import Counter

SISI = {"top": "atas", "bottom": "bawah", "left": "kiri", "right": "kanan"}


def logis(d):
    nodes = {n["id"]: n for n in d["NODES"]}
    keluar, masuk, hasil = {}, {}, []
    for e in d["EDGES"]:
        a, b = nodes[e["from"]], nodes[e["to"]]
        if b["type"] == "konektor" and b.get("dir") == "keluar":
            keluar[b["label"]] = e
        elif a["type"] == "konektor" and a.get("dir") == "masuk":
            masuk[a["label"]] = e
        else:
            hasil.append((e["from"], e["to"], e.get("guard") or "—", ""))
    for lab, e1 in keluar.items():
        e2 = masuk[lab]
        hasil.append((e1["from"], e2["to"], e1.get("guard") or "—", f"lewat konektor {lab}"))
    urut = {n["id"]: i for i, n in enumerate(d["NODES"])}
    hasil.sort(key=lambda r: (urut[r[0]], urut[r[1]]))
    return hasil


def posisi(n, lebar_default=0.86):
    xo = n.get("xo", 0.0)
    if abs(xo) < 0.01:
        tempat = "tengah"
    else:
        tempat = f"{'kiri' if xo < 0 else 'kanan'} {abs(xo):.2f}"
    if n["type"] in ("aksi", "aksi panggil"):
        tempat += f", lebar {n.get('w', lebar_default):.2f}"
    if n["type"] in ("fork", "join"):
        (l1, x1), (l2, x2) = n["span"]
        tempat = f"batang dari {l1} {x1:+.2f} sampai {l2} {x2:+.2f}"
    return tempat


def xs(spec):
    if spec[0] == "lane":
        return f"tengah lajur {spec[1]}" if abs(spec[2]) < 0.01 else f"lajur {spec[1]} {spec[2]:+.2f}"
    return f"tepi {'kiri' if spec[2] == 'L' else 'kanan'} lajur {spec[1]} (±{spec[3]} mm)"


def main():
    d = runpy.run_path(sys.argv[1])
    mode = sys.argv[2]
    nodes = [n for n in d["NODES"] if n["type"] != "konektor"]
    if mode == "node":
        print("| ID | Partisi | Jenis | Label | Sumber |")
        print("|---|---|---|---|---|")
        for n in nodes:
            print(f"| {n['id']} | {n['lane']} | {n['type']} | {n['label']} | {n['src']} |")
    elif mode == "alur":
        print("| # | Dari | Ke | Guard |")
        print("|---|---|---|---|")
        for i, (a, b, g, cat) in enumerate(logis(d), 1):
            print(f"| {i} | {a} | {b} | {g} |")
    elif mode == "letak":
        print("| ID | Kolom | Baris | Lajur | Posisi dalam lajur |")
        print("|---|---|---|---|---|")
        for n in d["NODES"]:
            kol = "kiri" if n["col"] == 0 else "kanan"
            print(f"| {n['id']} | {kol} | {n['row']} | {n['lane']} | {posisi(n)} |")
    elif mode == "balik":
        print("| Alur | Guard | Jalur garis |")
        print("|---|---|---|")
        for e in d["EDGES"]:
            r = e.get("route")
            if not r:
                continue
            langkah, masuk = [], "atas"
            for st in r:
                if st[0] == "exit":
                    langkah.append(f"keluar dari sisi {SISI[st[1]]}")
                elif st[0] == "x":
                    langkah.append(f"mendatar ke {xs(st[1])}")
                elif st[0] == "y":
                    langkah.append(f"tegak ke baris {st[1]}")
                elif st[0] == "entry":
                    masuk = SISI[st[1]]
            langkah.append(f"masuk dari sisi {masuk}")
            print(f"| {e['from']} → {e['to']} | {e.get('guard') or '—'} | {'; '.join(langkah)} |")
    elif mode == "hitung":
        c = Counter(n["type"] for n in nodes)
        print(", ".join(f"{k} {v}" for k, v in sorted(c.items())) + f", alur {len(logis(d))}")
        per = Counter(n["lane"] for n in nodes if n["type"] in ("aksi", "aksi panggil"))
        print("aksi per lajur: " + ", ".join(f"{k} {v}" for k, v in per.items()))
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
