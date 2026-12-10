"""Satu sumber kalimat teks use case UC1 (dipakai teks-use-case.md, margin sequence KV-7, dan tabel jejak)."""

# (id, kalimat, label sumber)
PRASYARAT = [
    ('P1', 'Kaprodi sudah login dan memegang peran Kaprodi pada Program yang akan diisi.', '[B] [P AR-09]'),
    ('P2', 'Program sudah terdaftar.', '[B]'),
    ('P3', 'Period dan FormulaPolicy program studi sudah tersedia, karena sheet Target merujuk keduanya.', '[I]'),
]

UTAMA = [
    ('1', 'Kaprodi membuka menu Kurikulum.', [
        ('1.1', 'Kaprodi menekan tombol Kurikulum di Halaman Beranda.', '[B] [P AR-16, AR-17, AR-48]'),
        ('1.2', 'Sistem menampilkan Halaman Daftar Kurikulum: setiap Curriculum milik Program yang dikelola Kaprodi '
                'beserta jumlah mata kuliah, CPL, dan bobotnya, serta Form Unggah Kurikulum.', '[B] [I jumlah]'),
    ]),
    ('2', 'Kaprodi mengunduh template.', [
        ('2.1', 'Kaprodi menekan Unduh template di Halaman Daftar Kurikulum.', '[B]'),
        ('2.2', 'Sistem menyediakan Berkas Template Kurikulum berisi sheet Petunjuk, Kurikulum, MataKuliah, CPL, '
                'Pemetaan_CPL, Target, dan Daftar_Periode.', '[B] [P AR-20, AR-24]'),
        ('2.3', 'Sistem mengisi sheet Daftar_Periode dari Period, memberi contoh Target pada Period yang sedang '
                'berjalan, lalu memasang daftar pilihan (dropdown) dan batas angka.', '[P AR-19, AR-30] [I]'),
    ]),
    ('3', 'Kaprodi mengisi template dan menekan Periksa.', [
        ('3.1', 'Kaprodi mengisi Berkas Template Kurikulum di luar sistem, termasuk kolom angkatan bila angkatan '
                'pemakai kurikulum sudah diketahui.', '[B] [P AR-10, AR-15, AR-27]'),
        ('3.2', 'Kaprodi memilih Program dan berkas pada Form Unggah Kurikulum, lalu menekan Periksa.', '[B]'),
    ]),
    ('4', 'Sistem memeriksa berkas dan menampilkan ringkasan tanpa menyimpan.', [
        ('4.1', 'Sistem membaca berkas: harus .xlsx, paling besar 5 MB, dan setiap sheet wajib memiliki judul '
                'kolom sesuai template.', '[B] [P AR-35] [I 5 MB]'),
        ('4.2', 'Sistem memeriksa kerangka: Curriculum tepat satu baris, versi bilangan bulat ≥ 1, anggaran poin '
                '> 0 (kosong = 144), dan angkatan (boleh kosong) berupa tahun; Course berkode unik, SKS > 0, '
                'semester 1–8; Cpl berkode unik dan berpernyataan; CourseCplMap merujuk kode di sheet MataKuliah '
                'dan CPL, kontribusi > 0 dan ≤ 1, alasan wajib, setiap pasangan hanya sekali.',
         '[B] [P AR-19, AR-21, AR-22, AR-27]'),
        ('4.3', 'Sistem mencocokkan setiap kode mata kuliah dengan Course yang sudah terdaftar di Program; Course '
                'lama dipakai ulang bila nama dan SKS-nya sama.', '[B]'),
        ('4.4', 'Sistem memeriksa sheet Target: kode_cpl ada di sheet CPL, periode dikenal sebagai Period, ambang '
                'dan target 0–100, satu Cpl per Period hanya sekali, dan ada FormulaPolicy yang berlaku pada awal '
                'Period itu; baris tanpa periode dilewati.', '[B] [P AR-23, AR-24] [D] [I FormulaPolicy]'),
        ('4.5', 'Sistem menyimpan Curriculum berstatus Approved, Course baru, CurriculumCourse, Cpl berstatus '
                'Active, CourseCplMap berstatus Approved, dan OutcomeTarget.', '[B]'),
        ('4.6', 'Sistem menautkan setiap tahun di kolom angkatan ke Curriculum ini sebagai Cohort, dengan aturan '
                'yang sama seperti alternatif 6b.', '[P AR-27]'),
        ('4.7', 'Karena Kaprodi menekan Periksa, sistem membatalkan seluruh penyimpanan dan penautan sehingga '
                'tidak ada data yang tersimpan.', '[B] [I]'),
        ('4.8', 'Sistem menampilkan Pesan Hasil Periksa/Impor berisi ringkasan jumlah (mata kuliah baru dan '
                'dipakai ulang, CPL, bobot, target, angkatan) di Halaman Daftar Kurikulum.', '[B]'),
    ]),
    ('5', 'Kaprodi menekan Impor dan sistem menyimpan.', [
        ('5.1', 'Kaprodi memilih berkas yang sama lagi pada Form Unggah Kurikulum, lalu menekan Impor.', '[B] [I]'),
        ('5.2', 'Sistem menjalankan langkah 4.1–4.6 sekali lagi tanpa membatalkan penyimpanan, lalu menampilkan '
                'Pesan Hasil Periksa/Impor "Impor berhasil".', '[B]'),
    ]),
    ('6', 'Sistem menampilkan detail kurikulum.', [
        ('6.1', 'Sistem menampilkan Halaman Detail Kurikulum berisi Curriculum, CurriculumCourse beserta Course, '
                'Cpl, matriks CourseCplMap beserta alasannya, Cohort yang tertaut, dan OutcomeTarget.', '[B]'),
    ]),
]

ALTERNATIF = [
    ('4a', 'Ada isian yang salah', [
        ('4a.1', 'Pada langkah 4.1–4.6 sistem menemukan satu atau lebih kesalahan, misalnya kolom hilang, isian '
                 'wajib kosong, angka di luar batas, kode rujukan tidak ada, Course lama dengan nama atau SKS '
                 'berbeda, atau angkatan yang sudah memakai kurikulum lain dan punya riwayat akademik (README kontrak '
                 'menyebut galat angkatan ini 4d).',
         '[B] [P AR-35]'),
        ('4a.2', 'Sistem menolak seluruh berkas, tidak menyimpan apa pun, dan menampilkan ulang Halaman Daftar '
                 'Kurikulum dengan Pesan Hasil Periksa/Impor berisi galat per sheet dan baris (paling banyak 30).',
         '[B] [I 30 pesan]'),
        ('4a.3', 'Kaprodi memperbaiki berkas lalu kembali ke langkah 3.2.', '[B]'),
    ]),
    ('4b', 'Kode dan versi kurikulum sudah ada', [
        ('4b.1', 'Saat memeriksa kerangka, sistem menemukan Curriculum dengan Program, kode, dan versi yang sama.',
         '[B] [P AR-28]'),
        ('4b.2', 'Sistem menolak berkas dengan pesan galat bahwa versi sudah dipakai dan perubahan dilakukan dengan '
                 'versi baru.', '[B] [P AR-28]'),
        ('4b.3', 'Kaprodi menaikkan versi di sheet Kurikulum lalu kembali ke langkah 3.2.', '[B]'),
    ]),
    ('4c', 'Ada CPL tanpa pemetaan', [
        ('4c.1', 'Sistem menemukan Cpl yang tidak punya satu pun CourseCplMap.', '[B]'),
        ('4c.2', 'Sistem tetap meloloskan Periksa dan Impor, tetapi menambahkan peringatan bahwa Cpl itu "belum '
                 'diukur mata kuliah mana pun" pada Pesan Hasil Periksa/Impor.', '[B]'),
    ]),
    ('6a', 'Kaprodi mengubah ambang atau target di web', [
        ('6a.1', 'Kaprodi menekan Edit target di Halaman Detail Kurikulum.', '[B] [P AR-24]'),
        ('6a.2', 'Sistem menampilkan Form Edit Target berisi setiap OutcomeTarget kurikulum ini (Period, Cpl, '
                 'ambang, target).', '[B]'),
        ('6a.3', 'Kaprodi mengubah ambang atau target, mengisi alasan, lalu menekan Simpan perubahan.', '[B] [I alasan]'),
        ('6a.4', 'Sistem memeriksa bahwa alasan terisi, ambang dan target berupa angka 0–100, dan sedikitnya satu '
                 'nilai berubah.', '[D] [I]'),
        ('6a.5', 'Sistem menyimpan OutcomeTarget yang berubah beserta penetap dan waktunya; nilai lama dicatat di '
                 'log audit, dan hasil perhitungan yang sudah ada tidak ikut berubah.', '[I]'),
        ('6a.6', 'Sistem menampilkan Halaman Detail Kurikulum dengan pesan "n target CPL diperbarui".', '[I]'),
        ('6a.7', 'Bila pemeriksaan 6a.4 gagal, sistem menampilkan ulang Form Edit Target dengan pesan galat dan '
                 'isian terakhir.', '[I]'),
    ]),
    ('6b', 'Kaprodi menambah angkatan setelah impor', [
        ('6b.1', 'Kaprodi mengisi tahun masuk pada Form Tautkan Angkatan di Halaman Detail Kurikulum, lalu menekan '
                 'Tautkan angkatan.', '[B] [P AR-27]'),
        ('6b.2', 'Sistem memastikan Curriculum sudah sah (Approved) dan tahun masuk 1900–9999.', '[I]'),
        ('6b.3', 'Sistem mencari Cohort pada Program dengan tahun masuk itu; bila belum ada, sistem membuat Cohort '
                 'baru berstatus Active.', '[I]'),
        ('6b.4', 'Sistem menautkan Cohort ke Curriculum ini, kecuali Cohort sudah memakai kurikulum lain dan punya '
                 'riwayat akademik (mahasiswa, kelas, atau data impor).', '[I] [P AR-27]'),
        ('6b.5', 'Sistem menampilkan ulang Halaman Detail Kurikulum dengan pesan berhasil, "sudah tertaut", atau '
                 'pesan galat.', '[I]'),
    ]),
]

ALL = {sid: text for _, _, items in UTAMA + ALTERNATIF for sid, text, _ in items}
ALL.update({sid: text for sid, text, _ in PRASYARAT})
LABEL = {sid: lab for _, _, items in UTAMA + ALTERNATIF for sid, _, lab in items}
LABEL.update({sid: lab for sid, _, lab in PRASYARAT})
