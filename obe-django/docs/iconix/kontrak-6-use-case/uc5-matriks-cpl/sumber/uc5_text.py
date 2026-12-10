"""Satu sumber kalimat teks use case UC5 (teks-use-case.md, margin sequence KV-7, tabel jejak)."""

PRASYARAT = [
    ('P1', 'Aktor sudah login sebagai Kaprodi, Dosen Pengampu, atau Dosen Wali.', '[B] [P AR-09, AR-47]'),
    ('P2', 'Ada capaian hasil perhitungan resmi (UC3) atau data workbook historis (ImportedDataset).', '[B] [I workbook]'),
]

UTAMA = [
    ('1', 'Aktor membuka Matriks CPL.', [
        ('1.1', 'Aktor menekan Matriks CPL di Menu Navigasi.', '[B] [P AR-47]'),
        ('1.2', 'Sistem menentukan ClassSection dalam cakupan aktor: kelas Program yang dikelola Kaprodi, kelas yang '
                'diampu, dan kelas yang diikuti mahasiswa bimbingan aktif (aturan sama dengan UC4 langkah 1.2).',
         '[B] [P AR-18, AR-50]'),
        ('1.3', 'Sistem menyusun pilihan sumber data: "CPMK terverifikasi" untuk setiap Curriculum kelas itu, ditambah '
                'setiap ImportedDataset yang memuat kelas itu (alternatif 2b).', '[I]'),
        ('1.4', 'Sistem menampilkan Halaman Matriks CPL dengan Form Filter Matriks: Angkatan (Cohort) wajib dipilih '
                'lebih dulu, filter lain terkunci, dan angkatan tanpa data pada sumber terpilih ditandai "kosong".',
         '[B] [P AR-47] [I]'),
    ]),
    ('2', 'Aktor memilih angkatan dan sistem menyusun matriks.', [
        ('2.1', 'Aktor memilih Angkatan pada Form Filter Matriks; formulir langsung dikirim.', '[B] [P AR-47]'),
        ('2.2', 'Sistem memilih Period terbaru yang sudah punya CalculationRun Completed untuk angkatan itu (mode '
                'Per periode).', '[I]'),
        ('2.3', 'Sistem mengambil Achievement dari CalculationRun Completed terbaru setiap kelas angkatan dan Period '
                'itu, hanya yang boleh dilihat aktor.', '[B] [I]'),
        ('2.4', 'Sistem menyusun kolom: setiap Cpl beserta Course yang dinilai pada Cpl itu; PAKET = faktor bobot '
                'CourseCplMap × 100 dan MINIMAL = 60% × PAKET.', '[B] [P AR-23] [I ambang 60]'),
        ('2.5', 'Sistem menyusun baris setiap Student: sel = nilai Achievement × faktor bobot mata kuliah, POIN = '
                'jumlah sel, dan MINIMAL baris = jumlah MINIMAL mata kuliah yang diambil.', '[I]'),
    ]),
    ('3', 'Sistem menampilkan matriks.', [
        ('3.1', 'Sistem menampilkan tabel Matriks CPL: baris mahasiswa (NIM, nama, POIN), kolom Cpl › mata kuliah, '
                'baris acuan PAKET dan MINIMAL; sel dan POIN di bawah MINIMAL tampil merah.',
         '[B] [P AR-23, AR-47] [I]'),
    ]),
]

ALTERNATIF = [
    ('2a', 'Angkatan tanpa data di sumber aktif', [
        ('2a.1', 'Bila tidak ada Achievement untuk angkatan dan filter itu, sistem tidak menampilkan tabel kosong, '
                 'tetapi menjelaskan cakupan sumber: Period tempat angkatan punya kelas, Curriculum lain yang memuat '
                 'angkatan itu, atau "kelasnya ada, tetapi belum dihitung".', '[B] [I]'),
    ]),
    ('2b', 'Sumber data workbook historis', [
        ('2b.1', 'Aktor memilih dataset workbook pada pilihan Dataset, atau ImportedDataset berstatus Active menjadi '
                 'pilihan awal; filter direset dan aktor memilih angkatan lagi.', '[I]'),
        ('2b.2', 'Selain Kaprodi program dataset itu, aktor hanya melihat Student dalam cakupannya (aturan UC4 '
                 'langkah 1.2).', '[P AR-18, AR-50] [I]'),
        ('2b.3', 'Sel = nilai akhir mata kuliah (ImportedCourseResult) ÷ 100 × bobot mentah (ImportedCourseCplMap); '
                 'PAKET DIAMBIL dan MINIMAL dihitung per mahasiswa dari mata kuliah yang diambil, dengan ambang '
                 'dataset.', '[I]'),
        ('2b.4', 'Sistem menampilkan Matriks CPL dengan kolom tambahan PAKET DIAMBIL, MINIMAL, NILAI /100, dan status '
                 'LULUS / TIDAK LULUS.', '[I]'),
    ]),
    ('3a', 'Aktor menyaring tampilan', [
        ('3a.1', 'Aktor mengubah rentang waktu (Per periode / Kumulatif), Period, kurikulum, semester dan akumulasi, '
                 'atau mata kuliah, lalu menekan Terapkan; sistem mengulang langkah 2.3–3.1.', '[P AR-47] [I]'),
        ('3a.2', 'Aktor mencari NIM atau nama, memilih Lulus / Tidak lulus, atau menekan judul kolom; sistem '
                 'menyaring dan mengurutkan baris yang sudah dihitung, lalu menampilkan ulang tabel.', '[P AR-47] [I]'),
    ]),
]

ALL = {sid: text for _, _, items in UTAMA + ALTERNATIF for sid, text, _ in items}
ALL.update({sid: text for sid, text, _ in PRASYARAT})
LABEL = {sid: lab for _, _, items in UTAMA + ALTERNATIF for sid, _, lab in items}
LABEL.update({sid: lab for sid, _, lab in PRASYARAT})
