# Data activity diagram end-to-end proses bisnis pengukuran CPL (usulan).
# Satu sumber untuk gambar acuan (gambar_activity.py) dan tabel di README.
# Ukuran dalam mm. Baris (row) dihitung per kolom halaman; xo = geser dalam
# lajur (pecahan lebar lajur, 0 = tengah); w = lebar kotak (pecahan lajur).

K, G, S, DP, M, W = "Kaprodi", "GPM", "Sistem", "Dosen Pengampu", "Mahasiswa", "Dosen Wali"

TITLE = "Activity diagram proses bisnis pengukuran CPL (usulan) — end-to-end, semua aktor"
SUBTITLE = ("Kolom kiri: tahap 1–3. Kolom kanan: tahap 4–7. "
            "Konektor A: lanjut ke kolom kanan. Konektor B: kembali ke awal periode berikutnya.")

PAGE = dict(w=841, h=594, margin=10, title_h=8, head_h=9, phase_w=10, gap=10, font=2.9, small=2.5)
LANES = [K, G, S, DP, M, W]

COLUMNS = [
    dict(rows=33, phases=[(0, 11, "1 · Penyiapan kurikulum"),
                          (12, 16, "2 · Penyiapan periode"),
                          (17, 32, "3 · Penyusunan dan verifikasi RPS")]),
    dict(rows=41, phases=[(0, 14, "4 · Pembelajaran dan penilaian"),
                          (15, 20, "5 · Pengukuran capaian"),
                          (21, 25, "6 · Pembacaan capaian"),
                          (26, 40, "7 · Evaluasi dan CQI")]),
]

NODES = []


def n(id, col, lane, row, type, label="—", src="—", **kw):
    NODES.append(dict(id=id, col=col, lane=lane, row=row, type=type, label=label, src=src, **kw))


def a(id, col, lane, row, label, src, **kw):
    n(id, col, lane, row, "aksi", label, src, **kw)


# ---------------- Kolom kiri: tahap 1–3 ----------------
n("S", 0, K, 0, "awal")
a("A01", 0, K, 1, "Membuat kurikulum berversi", "K-01; UC-01 langkah 1; R-01 [B]")
a("A02", 0, S, 1, "Menyimpan kurikulum berstatus belum aktif", "UC-01 langkah 2 [B]")
n("F1", 0, K, 2, "fork", src="UC-01 mendahului UC-02 dan UC-03 [B]", span=((K, -0.44), (K, 0.44)))
a("A03", 0, K, 3, "Mendaftarkan mata kuliah beserta SKS", "K-02; UC-02 langkah 1; R-05, R-07 [B]", xo=-0.23, w=0.46)
a("A05", 0, K, 3, "Merumuskan CPL kurikulum", "K-04; UC-03; R-09 [B]", xo=0.25, w=0.44)
a("A04", 0, K, 4, "Menempatkan mata kuliah pada kurikulum dan semester", "K-03; UC-02 langkah 2; R-08 [B]", xo=-0.23, w=0.46)
n("J1", 0, K, 5, "join", src="UC-02 dan UC-03 mendahului UC-04 [B]", span=((K, -0.44), (K, 0.44)))
n("M01", 0, K, 6, "merge")
a("A06", 0, K, 7, "Mengusulkan bobot kontribusi mata kuliah terhadap CPL", "K-05; UC-04 langkah 1–2; R-11 [B]")
a("A07", 0, S, 7, "Menyimpan pemetaan berstatus usulan", "UC-04 langkah 3; R-14 [B]")
a("A08", 0, G, 8, "Memeriksa kecukupan mata kuliah pengukur tiap CPL", "SRS 5.1 langkah 6 [B]; urutan A-02", xo=0.2, w=0.56)
n("D01", 0, G, 9, "keputusan", "Setiap CPL cukup terukur?", "SRS 5.1 langkah 6 [B]", xo=0.2, qpos="right")
a("A09", 0, G, 9, "Menyampaikan CPL yang belum cukup terukur", "SRS 5.1 langkah 6 [B]; A-02", xo=-0.27, w=0.42)
a("A10", 0, K, 10, "Menyetujui bobot kontribusi", "K-05; UC-04 langkah 4; R-14 [B]")
a("A11", 0, S, 10, "Mengubah status pemetaan menjadi Approved", "UC-04 langkah 4 [B]")
a("A12", 0, K, 11, "Mengaktifkan kurikulum", "K-01; UC-01 langkah 3; SRS 5.1 langkah 7 [B]; A-03")
a("A13", 0, S, 11, "Mengubah status kurikulum menjadi aktif", "UC-01 langkah 3; R-03 [B]")
n("M02", 0, K, 12, "merge", src="awal tiap periode akademik")
n("CBi", 0, K, 12, "konektor", "B", xo=-0.36, dir="masuk")
a("A14", 0, K, 13, "Menetapkan ambang dan target CPL periode", "K-06, draf UC-12; R-16, R-17 [B]; A-04")
a("A15", 0, K, 14, "Membuka kelas untuk angkatan dan periode", "00-penurunan kebutuhan 5 [B]; aktor A-01")
a("A16", 0, K, 15, "Menugaskan dosen pengampu ke kelas", "00-penurunan bagian 6; SRS 5.2 langkah 1 [B]; aktor A-01")
a("A17", 0, K, 16, "Mendaftarkan mahasiswa ke kelas", "00-penurunan kebutuhan 6 [B]; aktor A-01")
a("A18", 0, DP, 17, "Membuka kelas yang ditugaskan", "SRS 5.2 langkah 1 [B]")
a("A19", 0, DP, 18, "Menyusun RPS dan rencana pertemuan", "UC-05 langkah 1; SRS 5.2 langkah 6 [B]; A-11")
a("A20", 0, DP, 19, "Merumuskan CPMK beserta level Bloom", "UC-05 langkah 2; SRS 5.2 langkah 3 [B]")
a("A21", 0, DP, 20, "Memetakan CPMK ke CPL yang disetujui beserta bobotnya", "UC-05 langkah 3; SRS 5.2 langkah 2 dan 4 [B]")
a("A22", 0, DP, 21, "Menyusun asesmen dan bobotnya terhadap CPMK", "UC-06 langkah 1–2; SRS 5.2 langkah 7 [B]; A-12", xo=-0.15, w=0.64)
n("D02", 0, DP, 22, "keputusan", "Asesmen memerlukan rubrik?", "UC-06 langkah 3; SRS 9 butir 8 [B]", xo=-0.15, qw=15)
a("A23", 0, DP, 22, "Menyusun rubrik asesmen", "UC-06 langkah 3 [B]; A-10", xo=0.27, w=0.42)
n("M03", 0, DP, 23, "merge", xo=-0.15)
n("M04", 0, DP, 24, "merge", src="titik pengajuan ulang", xo=-0.15)
a("A24", 0, DP, 25, "Mengajukan RPS", "SRS 5.2 langkah 9 [B]", xo=-0.15, w=0.6)
a("A25", 0, S, 25, "Memeriksa kelengkapan RPS", "SRS 5.2 langkah 8, bagian 9 [B]; A-06")
n("D03", 0, S, 26, "keputusan", "RPS lengkap?", "SRS 5.2 langkah 8 [B]")
a("A26", 0, S, 27, "Mengubah status RPS menjadi Submitted", "SRS 5.2 langkah 9 [B]; nama status [I]")
a("A27", 0, G, 27, "Memeriksa konsistensi OBE pada RPS", "SRS 3, 5.2 langkah 9 [B]; A-07")
n("D04", 0, G, 28, "keputusan", "RPS layak?", "SRS 3 (keputusan GPM) [B]", qpos="above-left")
a("A31", 0, G, 29, "Memverifikasi RPS", "SRS 5.2 langkah 9 [B]", xo=-0.25, w=0.46)
a("A28", 0, G, 29, "Mengembalikan RPS dengan catatan revisi", "SRS 5.2 langkah 9 [B]", xo=0.25, w=0.46)
a("A29", 0, S, 30, "Mengembalikan status RPS menjadi Draft", "A-05 [I]")
n("M05", 0, DP, 30, "merge", xo=0.30)
a("A30", 0, DP, 31, "Merevisi RPS", "SRS 5.2 langkah 9 [B]", xo=0.30, w=0.30)
a("A32", 0, S, 31, "Mengubah status RPS menjadi Verified", "SRS 9 butir 10 [B]; pencatat verifikator [I]")
n("CAo", 0, S, 32, "konektor", "A", dir="keluar")

# ---------------- Kolom kanan: tahap 4–7 ----------------
n("CAi", 1, DP, 0, "konektor", "A", dir="masuk")
n("F2", 1, DP, 1, "fork", src="SRS 3 (Mahasiswa mengikuti pembelajaran) [B]", span=((DP, -0.35), (M, 0.35)))
a("A33", 1, DP, 2, "Melaksanakan perkuliahan sesuai RPS", "SRS 5.3 langkah 1 [B]")
a("A34", 1, M, 2, "Mengikuti perkuliahan", "SRS 3 (Mahasiswa) [B]")
n("J2", 1, DP, 3, "join", span=((DP, -0.35), (M, 0.35)))
n("M06", 1, DP, 4, "merge", src="awal tiap asesmen")
a("A35", 1, DP, 5, "Memberikan asesmen", "SRS 5.3 langkah 1 [B]")
a("A36", 1, M, 5, "Mengerjakan asesmen", "SRS 3 (Mahasiswa) [B]")
n("M07", 1, DP, 6, "merge", src="kembali bila syarat rilis tidak terpenuhi")
n("M08", 1, DP, 7, "merge", src="kembali bila nilai perlu dikoreksi")
a("A37", 1, DP, 8, "Memasukkan skor mentah dan skor rubrik", "UC-07 langkah 1; SRS 5.3 langkah 2 [B]")
a("A38", 1, S, 8, "Menyimpan nilai berstatus Draft", "UC-07 langkah 2 [B]")
a("A39", 1, DP, 9, "Memeriksa nilai Draft", "SRS 5.3 langkah 4 [B]")
n("D05", 1, DP, 10, "keputusan", "Nilai sudah benar?", "SRS 5.3 langkah 4–5 [B]")
a("A40", 1, DP, 11, "Merilis nilai", "UC-08 langkah 1 [B]")
a("A41", 1, S, 11, "Memeriksa syarat rilis", "UC-08 langkah 2 [B]; syarat RPS Verified [I]")
n("D06", 1, S, 12, "keputusan", "Syarat rilis terpenuhi?", "UC-08 alur alternatif [B]", qpos="right")
a("A42", 1, S, 13, "Mengubah status nilai menjadi Released", "UC-08 langkah 3–4; PB-07 [B]")
n("D07", 1, DP, 14, "keputusan", "Masih ada asesmen?", "SRS 5.3 [B]")
a("A43", 1, S, 15, "Menghitung nilai CPMK dari nilai asesmen", "UC-09 langkah 2; SRS 6.1 [B]; pemicu A-08")
a("A44", 1, S, 16, "Menghitung nilai CPL tiap mata kuliah", "UC-09 langkah 3; SRS 6.2 [B]")
a("A45", 1, S, 17, "Menghitung nilai CPL mahasiswa dari poin dan paket", "SRS 6.3–6.4 [B]; anggaran 144 poin [P]")
a("A46", 1, S, 18, "Membandingkan nilai dengan ambang dan menghitung cakupan", "SRS 5.4 langkah 6–7, 6.6 [B]")
a("A47", 1, S, 19, "Menyimpan snapshot beserta jejak sumbernya", "UC-09 langkah 4–5; PB-08 [B]")
n("F3", 1, S, 20, "fork", span=((K, -0.2), (W, 0.2)))
a("A48", 1, K, 21, "Memilih angkatan dan konteks analisis", "UC-10 langkah 1–2 [B]")
a("A49", 1, K, 22, "Membaca nilai, cakupan, dan capaian kohort", "UC-10 langkah 3; SRS 8.1 [B]")
n("D08", 1, K, 23, "keputusan", "Perlu menelusuri asal nilai?", "UC-11 [B]")
a("A50", 1, K, 24, "Menelusuri asal nilai CPL", "UC-11 [B]")
n("M09", 1, K, 25, "merge")
a("A51", 1, W, 21, "Membaca capaian CPL mahasiswa bimbingan", "00-penurunan kebutuhan 12; SRS 3 [B]")
n("D09", 1, W, 22, "keputusan", "Ada CPL di bawah ambang?", "SRS 3 (keputusan Dosen Wali) [B]")
a("A52", 1, W, 23, "Memberi saran akademik", "SRS 3 [B]")
n("M10", 1, W, 24, "merge")
n("FF1", 1, W, 25, "akhir alur")
a("A53", 1, M, 21, "Melihat capaian CPL pribadi", "00-penurunan kebutuhan 12; SRS 3.1 [B]")
n("FF2", 1, M, 22, "akhir alur")
a("A54", 1, G, 26, "Menilai capaian CPL terhadap target", "SRS 3 (keputusan GPM), 5.6 langkah 1 [B]")
n("D10", 1, G, 27, "keputusan", "Ada CQI berstatus Open?", "SRS 5.6 langkah 6–7 [B]", qpos="right")
a("A55", 1, G, 28, "Menilai efektivitas tindakan CQI", "SRS 5.6 langkah 7; SRS 3.1 [B]")
n("D11", 1, G, 29, "keputusan", "Tindakan efektif dan bukti lengkap?", "SRS 5.6 langkah 8 [B]")
a("A56", 1, G, 30, "Menutup CQI", "SRS 5.6 langkah 8 [B]", xo=0.27, w=0.42)
a("A57", 1, S, 30, "Mengubah status CQI menjadi Closed", "[I]; jejak audit")
n("M11", 1, G, 31, "merge")
n("D12", 1, G, 32, "keputusan", "Ada CPL di bawah target?", "SRS 5.6 langkah 1 [B]", qpos="right")
a("A58", 1, G, 33, "Menelusuri penyebab gap", "SRS 5.6 langkah 2 [B]")
a("A59", 1, G, 34, "Mencatat temuan dan akar masalah", "SRS 5.6 langkah 3 [B]")
a("A60", 1, G, 35, "Menetapkan PIC, tindakan, bukti, dan tenggat", "SRS 5.6 langkah 4 [B]")
a("A61", 1, S, 35, "Mencatat CQI berstatus Open beserta tindakannya", "SRS 5.6 langkah 4 [B]; nama status [I]")
a("A62", 1, DP, 36, "Melaksanakan tindakan perbaikan", "SRS 5.6 langkah 5 [B]; PIC A-09")
a("A63", 1, DP, 37, "Mengunggah bukti pelaksanaan", "SRS 5.6 langkah 5 [B]")
a("A64", 1, S, 37, "Mengubah status tindakan menjadi Completed", "[I]")
n("M12", 1, G, 38, "merge")
n("D13", 1, K, 39, "keputusan", "Ada periode akademik berikutnya?", "SRS 5.6 langkah 6 [B]", qpos="right")
n("CBo", 1, K, 39, "konektor", "B", xo=-0.36, dir="keluar")
n("E", 1, K, 40, "akhir")

# ---------------- Alur (gambar) ----------------
# route: daftar langkah ("exit", sisi) ("x", xspec) ("y", baris) ("entry", sisi)
#   xspec: ("lane", lajur, xo) atau ("edge", lajur, "L"/"R", mm dari tepi)
EDGES = []


def e(f, t, guard=None, route=None):
    EDGES.append(dict({"from": f, "to": t}, guard=guard, route=route))


# Tahap 1
e("S", "A01"); e("A01", "A02"); e("A02", "F1"); e("F1", "A03"); e("F1", "A05")
e("A03", "A04"); e("A04", "J1"); e("A05", "J1"); e("J1", "M01"); e("M01", "A06")
e("A06", "A07"); e("A07", "A08"); e("A08", "D01")
e("D01", "A09", "[belum]", [("exit", "left"), ("entry", "right")])
e("A09", "M01", None, [("exit", "left"), ("x", ("edge", K, "L", 2.5)), ("y", 6), ("entry", "left")])
e("D01", "A10", "[cukup]")
e("A10", "A11"); e("A11", "A12"); e("A12", "A13"); e("A13", "M02")
# Tahap 2
e("CBi", "M02"); e("M02", "A14"); e("A14", "A15"); e("A15", "A16"); e("A16", "A17")
# Tahap 3
e("A17", "A18"); e("A18", "A19"); e("A19", "A20"); e("A20", "A21"); e("A21", "A22"); e("A22", "D02")
e("D02", "A23", "[perlu]", [("exit", "right"), ("entry", "left")])
e("D02", "M03", "[tidak perlu]")
e("A23", "M03", None, [("exit", "bottom"), ("y", 23), ("entry", "right")])
e("M03", "M04"); e("M04", "A24"); e("A24", "A25"); e("A25", "D03")
e("D03", "A26", "[lengkap]")
e("D03", "M05", "[belum lengkap]", [("exit", "right"), ("x", ("lane", DP, 0.30)), ("entry", "top")])
e("A26", "A27"); e("A27", "D04")
e("D04", "A31", "[layak]", [("exit", "left"), ("x", ("lane", G, -0.25)), ("entry", "top")])
e("D04", "A28", "[perlu revisi]", [("exit", "right"), ("x", ("lane", G, 0.25)), ("entry", "top")])
e("A28", "A29", None, [("exit", "bottom"), ("y", 29.5), ("x", ("lane", S, 0)), ("entry", "top")])
e("A31", "A32", None, [("exit", "bottom"), ("y", 30.55), ("x", ("lane", S, 0)), ("entry", "top")])
e("A29", "M05"); e("M05", "A30")
e("A30", "M04", None, [("exit", "right"), ("x", ("edge", DP, "R", 1.6)), ("y", 24), ("entry", "right")])
e("A32", "CAo")
# Tahap 4
e("CAi", "F2"); e("F2", "A33"); e("F2", "A34"); e("A33", "J2"); e("A34", "J2"); e("J2", "M06")
e("M06", "A35"); e("A35", "A36")
e("A36", "M07", None, [("exit", "bottom"), ("y", 5.55), ("x", ("lane", DP, 0)), ("entry", "top")])
e("M07", "M08"); e("M08", "A37"); e("A37", "A38"); e("A38", "A39"); e("A39", "D05")
e("D05", "A40", "[sudah benar]")
e("D05", "M08", "[perlu koreksi]", [("exit", "right"), ("x", ("edge", DP, "R", 3.5)), ("y", 7), ("entry", "right")])
e("A40", "A41"); e("A41", "D06")
e("D06", "A42", "[terpenuhi]")
e("D06", "M07", "[tidak terpenuhi]", [("exit", "left"), ("x", ("edge", S, "L", 2.5)), ("y", 6), ("entry", "left")])
e("A42", "D07", None, [("exit", "right"), ("x", ("lane", DP, 0)), ("entry", "top")])
e("D07", "A43", "[tidak]", [("exit", "bottom"), ("y", 14.5), ("x", ("lane", S, 0)), ("entry", "top")])
e("D07", "M06", "[ya]", [("exit", "right"), ("x", ("edge", M, "R", 2.5)), ("y", 4), ("entry", "right")])
# Tahap 5
e("A43", "A44"); e("A44", "A45"); e("A45", "A46"); e("A46", "A47"); e("A47", "F3")
# Tahap 6
e("F3", "A48"); e("F3", "A51"); e("F3", "A53")
e("A48", "A49"); e("A49", "D08")
e("D08", "A50", "[ya]")
e("D08", "M09", "[tidak]", [("exit", "right"), ("x", ("edge", K, "R", 3)), ("y", 25), ("entry", "right")])
e("A50", "M09")
e("A51", "D09")
e("D09", "A52", "[ada]")
e("D09", "M10", "[tidak ada]", [("exit", "right"), ("x", ("edge", W, "R", 3)), ("y", 24), ("entry", "right")])
e("A52", "M10"); e("M10", "FF1")
e("A53", "FF2")
# Tahap 7
e("M09", "A54"); e("A54", "D10")
e("D10", "A55", "[ada]")
e("D10", "M11", "[tidak ada]", [("exit", "left"), ("x", ("edge", G, "L", 2.5)), ("y", 31), ("entry", "left")])
e("A55", "D11")
e("D11", "A56", "[ya]", [("exit", "right"), ("x", ("lane", G, 0.27)), ("entry", "top")])
e("D11", "M11", "[belum]")
e("A56", "A57")
e("A57", "M11", None, [("exit", "bottom"), ("y", 31), ("entry", "right")])
e("M11", "D12")
e("D12", "A58", "[ada]")
e("D12", "M12", "[tidak ada]", [("exit", "left"), ("x", ("edge", G, "L", 2.5)), ("y", 38), ("entry", "left")])
e("A58", "A59"); e("A59", "A60"); e("A60", "A61"); e("A61", "A62"); e("A62", "A63"); e("A63", "A64")
e("A64", "M12", None, [("exit", "bottom"), ("y", 38), ("entry", "right")])
e("M12", "D13")
e("D13", "E", "[tidak]")
e("D13", "CBo", "[ya]", [("exit", "left"), ("entry", "right")])

# ---------------- Catatan ----------------
NOTES = [
    dict(to="A18", lane=M, row=17, text="Digambar untuk satu kelas; berlaku untuk setiap kelas."),
    dict(to="A27", lane=K, row=27, text="Pemeriksa bukan penyusun RPS."),
    dict(to="A42", lane=G, row=13, text="Waktu rilis, penilai, dan jejak audit dicatat."),
    dict(to="A47", lane=G, row=19, text="Status perhitungan Completed."),
    dict(to="A49", lane=G, row=22, text="Nilai dan cakupan ditampilkan terpisah."),
    dict(to="A53", lane=DP, row=21, text="Hanya data diri sendiri."),
    dict(to="A52", lane=M, row=23, text="Dilakukan di luar sistem."),
    dict(to="A55", lane=K, row=28, text="Penilai bukan PIC; memakai hasil pengukuran periode ini."),
]
