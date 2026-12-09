#!/usr/bin/env python3
"""Pemeriksa struktur brief activity diagram.

Membaca README brief, mencari setiap bagian berjudul "### AD-xx", lalu
memeriksa tabel node (| ID | Partisi | Jenis | Label | Sumber |) dan tabel
alur (| # | Dari | Ke | Guard |) terhadap aturan UML dasar.

Pemakaian: python3 cek_brief.py path/ke/README.md
Keluar dengan kode 1 bila ada galat.
"""
import re
import sys
from collections import defaultdict

NODE_HEADER = ["ID", "Partisi", "Jenis", "Label", "Sumber"]
FLOW_HEADER = ["#", "Dari", "Ke", "Guard"]
JENIS = {"awal", "akhir", "akhir alur", "aksi", "aksi panggil",
         "keputusan", "merge", "fork", "join"}
KOSONG = {"", "—", "-", "–"}


def bersih(sel):
    return re.sub(r"[*`]", "", sel).strip()


def baris_tabel(baris):
    isi = baris.strip()
    if not (isi.startswith("|") and isi.endswith("|")):
        return None
    return [bersih(s) for s in isi[1:-1].split("|")]


def ambil_tabel(baris_baris, kepala):
    """Kembalikan daftar baris (list sel) untuk tabel dengan kepala tertentu."""
    hasil, aktif = [], False
    for b in baris_baris:
        sel = baris_tabel(b)
        if sel is None:
            if aktif:
                break
            continue
        if not aktif:
            if sel == kepala:
                aktif = True
            continue
        if all(re.fullmatch(r":?-+:?", s) for s in sel):
            continue
        hasil.append(sel)
    return hasil


def bagi_diagram(teks):
    bagian = {}
    nama, isi = None, []
    for b in teks.splitlines():
        m = re.match(r"^###\s+(AD-[A-Za-z0-9]+)\b", b)
        if m:
            if nama:
                bagian[nama] = isi
            nama, isi = m.group(1), []
        elif nama and re.match(r"^#{1,3}\s", b):
            bagian[nama] = isi
            nama, isi = None, []
        elif nama:
            isi.append(b)
    if nama:
        bagian[nama] = isi
    return bagian


def periksa(nama, baris_baris, semua_diagram):
    galat, peringatan = [], []
    node_rows = ambil_tabel(baris_baris, NODE_HEADER)
    flow_rows = ambil_tabel(baris_baris, FLOW_HEADER)
    if not node_rows:
        return [f"{nama}: tabel node tidak ditemukan"], [], {}
    if not flow_rows:
        return [f"{nama}: tabel alur tidak ditemukan"], [], {}

    node = {}
    for r in node_rows:
        if len(r) != 5:
            galat.append(f"{nama}: baris node rusak {r}")
            continue
        nid, lajur, jenis, label, sumber = r
        if nid in node:
            galat.append(f"{nama}: ID node ganda {nid}")
        if jenis not in JENIS:
            galat.append(f"{nama}: {nid} jenis tidak dikenal '{jenis}'")
        if jenis in {"aksi", "aksi panggil"}:
            if label in KOSONG:
                galat.append(f"{nama}: {nid} aksi tanpa label")
            if sumber in KOSONG:
                galat.append(f"{nama}: {nid} aksi tanpa sumber")
            elif not re.search(r"\[(B|P|D|I)\]", sumber):
                peringatan.append(f"{nama}: {nid} sumber tanpa label [B]/[P]/[D]/[I]")
        if jenis == "keputusan" and label in KOSONG:
            galat.append(f"{nama}: {nid} keputusan tanpa pertanyaan")
        if jenis == "aksi panggil":
            ref = re.findall(r"AD-[A-Za-z0-9]+", label + " " + sumber)
            if not ref:
                galat.append(f"{nama}: {nid} aksi panggil tanpa rujukan AD-xx")
            for x in ref:
                if x not in semua_diagram:
                    galat.append(f"{nama}: {nid} merujuk {x} yang tidak ada")
        node[nid] = {"jenis": jenis, "label": label}

    masuk, keluar = defaultdict(list), defaultdict(list)
    for r in flow_rows:
        if len(r) != 4:
            galat.append(f"{nama}: baris alur rusak {r}")
            continue
        _, dari, ke, guard = r
        for x in (dari, ke):
            if x not in node:
                galat.append(f"{nama}: alur menyebut node tak dikenal {x}")
        if dari in node and ke in node:
            keluar[dari].append((ke, guard))
            masuk[ke].append((dari, guard))
            if guard not in KOSONG and node[dari]["jenis"] != "keputusan":
                peringatan.append(f"{nama}: guard '{guard}' pada alur dari {dari} yang bukan keputusan")

    awal = [n for n, d in node.items() if d["jenis"] == "awal"]
    if len(awal) != 1:
        galat.append(f"{nama}: harus ada tepat satu node awal, ada {len(awal)}")
    if not any(d["jenis"] == "akhir" for d in node.values()):
        galat.append(f"{nama}: tidak ada node akhir aktivitas")

    for n, d in node.items():
        j, i, o = d["jenis"], len(masuk[n]), len(keluar[n])
        aturan = {
            "awal": (i == 0 and o == 1, "0 masuk, 1 keluar"),
            "akhir": (i >= 1 and o == 0, ">=1 masuk, 0 keluar"),
            "akhir alur": (i == 1 and o == 0, "1 masuk, 0 keluar"),
            "aksi": (i == 1 and o == 1, "1 masuk, 1 keluar"),
            "aksi panggil": (i == 1 and o == 1, "1 masuk, 1 keluar"),
            "keputusan": (i == 1 and o >= 2, "1 masuk, >=2 keluar"),
            "merge": (i >= 2 and o == 1, ">=2 masuk, 1 keluar"),
            "fork": (i == 1 and o >= 2, "1 masuk, >=2 keluar"),
            "join": (i >= 2 and o == 1, ">=2 masuk, 1 keluar"),
        }.get(j)
        if aturan and not aturan[0]:
            galat.append(f"{nama}: {n} ({j}) punya {i} masuk/{o} keluar; seharusnya {aturan[1]}")
        if j == "keputusan":
            guards = [g for _, g in keluar[n]]
            if any(g in KOSONG for g in guards):
                galat.append(f"{nama}: {n} ada alur keluar tanpa guard")
            if len(set(guards)) != len(guards):
                galat.append(f"{nama}: {n} guard kembar {guards}")

    if len(awal) == 1:
        dilihat, tumpuk = set(), [awal[0]]
        while tumpuk:
            x = tumpuk.pop()
            if x in dilihat:
                continue
            dilihat.add(x)
            tumpuk.extend(k for k, _ in keluar[x])
        for n in node:
            if n not in dilihat:
                galat.append(f"{nama}: {n} tidak terjangkau dari node awal")

    label_aksi = [d["label"] for d in node.values() if d["jenis"] in {"aksi", "aksi panggil"}]
    for lb in {x for x in label_aksi if label_aksi.count(x) > 1}:
        peringatan.append(f"{nama}: label aksi kembar '{lb}'")

    hitung = defaultdict(int)
    for d in node.values():
        hitung[d["jenis"]] += 1
    return galat, peringatan, dict(hitung, alur=len(flow_rows))


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(2)
    teks = open(sys.argv[1], encoding="utf-8").read()
    diagram = bagi_diagram(teks)
    if not diagram:
        print("Tidak ada bagian '### AD-xx' di berkas ini.")
        sys.exit(1)
    total_galat = 0
    for nama, isi in diagram.items():
        galat, peringatan, hitung = periksa(nama, isi, diagram)
        ringkas = ", ".join(f"{k} {v}" for k, v in sorted(hitung.items()))
        status = "LOLOS" if not galat else "GAGAL"
        print(f"{nama}: {status} ({ringkas})")
        for g in galat:
            print(f"  GALAT  {g}")
        for p in peringatan:
            print(f"  CATAT  {p}")
        total_galat += len(galat)
    sys.exit(1 if total_galat else 0)


if __name__ == "__main__":
    main()
