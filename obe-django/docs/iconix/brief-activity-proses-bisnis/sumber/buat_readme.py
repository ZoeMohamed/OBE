#!/usr/bin/env python3
"""Mengisi README.md dari README.template.md dan e2e_data.py.

Jalankan dari folder research-system/:
  python3 obe-django/docs/iconix/brief-activity-proses-bisnis/sumber/buat_readme.py
"""
import os
import subprocess
import sys
from collections import Counter
import runpy

HERE = os.path.dirname(os.path.abspath(__file__))
BRIEF = os.path.dirname(HERE)
ROOT = os.path.abspath(os.path.join(BRIEF, "..", "..", "..", ".."))
TABEL = os.path.join(ROOT, ".claude", "skills", "activity-diagram-proses-bisnis", "scripts", "tabel_dari_data.py")
DATA = os.path.join(HERE, "e2e_data.py")


def tabel(mode):
    return subprocess.run([sys.executable, TABEL, DATA, mode], check=True,
                          capture_output=True, text=True).stdout.rstrip("\n")


def hitung():
    d = runpy.run_path(DATA)
    nodes = [n for n in d["NODES"] if n["type"] != "konektor"]
    c = Counter(n["type"] for n in nodes)
    per = Counter(n["lane"] for n in nodes if n["type"] == "aksi")
    urut = d["LANES"]
    alur = len(tabel("alur").splitlines()) - 2
    kon = sum(1 for n in d["NODES"] if n["type"] == "konektor")
    baris = [
        ("Aksi", f"{c['aksi']} ({', '.join(f'{l} {per[l]}' for l in urut)})"),
        ("Keputusan", c["keputusan"]),
        ("Merge", c["merge"]),
        ("Fork / join", f"{c['fork']} / {c['join']}"),
        ("Awal / akhir / akhir alur", f"{c['awal']} / {c['akhir']} / {c['akhir alur']}"),
        ("Konektor", f"{kon} (A keluar, A masuk, B keluar, B masuk)"),
        ("Alur logis", alur),
        ("Catatan", len(d.get("NOTES", []))),
    ]
    return "\n".join(f"| {a} | {b} |" for a, b in baris)


def main():
    t = open(os.path.join(BRIEF, "README.template.md"), encoding="utf-8").read()
    for kunci, isi in {"{{NODE}}": tabel("node"), "{{ALUR}}": tabel("alur"),
                       "{{LETAK}}": tabel("letak"), "{{BALIK}}": tabel("balik"),
                       "{{HITUNG}}": hitung()}.items():
        assert kunci in t, kunci
        t = t.replace(kunci, isi)
    with open(os.path.join(BRIEF, "README.md"), "w", encoding="utf-8") as f:
        f.write(t)
    print("README.md ditulis")


if __name__ == "__main__":
    main()
