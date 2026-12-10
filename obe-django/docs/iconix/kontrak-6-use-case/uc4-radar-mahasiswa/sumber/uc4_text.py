"""Satu sumber kalimat teks use case UC4 (teks-use-case.md, margin sequence KV-7, tabel jejak)."""

PRASYARAT = [
    ('P1', 'Aktor sudah login; akunnya tertaut ke AppUser yang memegang peran (UserRole) Kaprodi, Dosen Pengampu, '
           'Dosen Wali, atau Mahasiswa.', '[B] [P AR-09]'),
    ('P2', 'Ada capaian: Achievement hasil perhitungan resmi (UC3) atau data workbook historis (ImportedDataset).',
     '[B] [I workbook]'),
]

UTAMA = [
    ('1', 'Aktor membuka menu Radar Mahasiswa.', [
        ('1.1', 'Aktor menekan Radar Mahasiswa di Menu Navigasi; menu disusun menurut peran aktor (UserRole), dan bagi '
                'Kaprodi, Dosen Pengampu, serta Dosen Wali menu ini menuju Halaman Daftar Mahasiswa.',
         '[B] [P AR-45, AR-46]'),
        ('1.2', 'Sistem menentukan cakupan mahasiswa aktor: Kaprodi → semua Student pada Program yang dikelolanya; '
                'Dosen Pengampu → Student peserta (Enrollment) kelas yang diampunya (TeachingAssignment); Dosen Wali → '
                'Student bimbingan dengan StudentAdvisor yang aktif hari ini; Mahasiswa → dirinya sendiri. Aktor '
                'dengan beberapa peran mendapat gabungannya.', '[B] [P AR-18, AR-50, AR-54] [I gabungan]'),
        ('1.3', 'Sistem menampilkan Halaman Daftar Mahasiswa: Student dalam cakupan (urut NIM, 20 per halaman) dengan '
                'angkatan, kurikulum, status CPL ("Belum ada capaian", "Perlu perhatian: …", atau "Semua CPL ≥ '
                'ambang") dan CPL terendah; status dihitung dengan cara langkah 2.4–2.5.', '[B] [P AR-23] [I 20]'),
    ]),
    ('2', 'Aktor memilih satu mahasiswa dan sistem menampilkan radarnya.', [
        ('2.1', 'Aktor menekan Lihat radar pada satu baris Halaman Daftar Mahasiswa.', '[B]'),
        ('2.2', 'Sistem mencari Student dengan NIM itu di dalam cakupan aktor (aturan langkah 1.2).',
         '[B] [P AR-18, AR-50, AR-54]'),
        ('2.3', 'Sistem mencari semester (relatif terhadap tahun masuk Cohort) yang sudah punya CalculationRun '
                'Completed untuk kelas yang diikuti Student, sebagai pilihan filter "Capaian sampai".',
         '[P AR-52, AR-55] [I]'),
        ('2.4', 'Sistem menyusun profil CPL jalur resmi: CalculationRun Completed terbaru setiap mata kuliah yang '
                'diikuti (mata kuliah ulang dihitung sekali), Achievement dan AchievementSource milik Student dirinci '
                'per CPMK, lalu digabung per Cpl lewat CpmkCplMap, bobot CourseCplMap, dan anggaran poin Curriculum.',
         '[B] [D] [I metode poin]'),
        ('2.5', 'Sistem menandai setiap Cpl yang nilainya di bawah ambang; ambang diambil dari Achievement CPL terbaru, '
                'atau OutcomeTarget terbaru bila belum ada; CPL tanpa ambang tidak ditandai.',
         '[B] [P AR-23] [I]'),
        ('2.6', 'Sistem menampilkan Halaman Radar Mahasiswa: identitas Student, grafik radar nilai setiap Cpl '
                '(0–100), ringkasan "Perlu perhatian" untuk CPL di bawah ambang, dan rincian nilai per Cpl per mata '
                'kuliah.', '[B] [P AR-07, AR-23, AR-46]'),
    ]),
    ('3', 'Aktor menelusuri asal nilai (include UC6).', [
        ('3.1', 'Aktor membuka rincian hitungan satu mata kuliah pada satu Cpl, lalu menekan Jejak snapshot CPL.',
         '[B] [P AR-08, AR-42, AR-53]'),
        ('3.2', 'Sistem menjalankan UC6 Melihat Jejak Capaian untuk Achievement itu («include»).', '[B] [P AR-08]'),
    ]),
]

ALTERNATIF = [
    ('1a', 'Aktor menyaring mahasiswa yang perlu perhatian', [
        ('1a.1', 'Aktor mencentang "Hanya mahasiswa dengan CPL di bawah ambang" (boleh juga mengisi nama atau NIM) di '
                 'Halaman Daftar Mahasiswa, lalu menekan Cari mahasiswa.', '[B] [P AR-23]'),
        ('1a.2', 'Sistem menghitung status CPL (langkah 2.4–2.5) setiap Student dalam cakupan dan hanya menyisakan '
                 'Student yang punya sedikitnya satu Cpl di bawah ambang.', '[B] [I]'),
        ('1a.3', 'Sistem menampilkan ulang Halaman Daftar Mahasiswa dengan hasil saringan.', '[B]'),
    ]),
    ('1b', 'Aktor adalah Mahasiswa', [
        ('1b.1', 'Menu Navigasi Mahasiswa tidak berisi daftar: Radar Mahasiswa langsung menuju Halaman Radar Mahasiswa '
                 'milik Student yang tertaut ke akunnya.', '[B] [P AR-54]'),
        ('1b.2', 'Alur berlanjut ke langkah 2.2.', '[B]'),
    ]),
    ('2a', 'Mahasiswa di luar cakupan', [
        ('2a.1', 'Aktor membuka alamat radar Student yang tidak ada di cakupannya (mis. mengetik NIM di alamat).', '[B]'),
        ('2a.2', 'Sistem menampilkan Halaman Tidak Ditemukan (404) tanpa memberi tahu apakah mahasiswa itu ada.',
         '[B] [I]'),
    ]),
    ('2b', 'Capaian sampai semester N', [
        ('2b.1', 'Aktor memilih "Capaian sampai Semester N" di Halaman Radar Mahasiswa.', '[P AR-52, AR-55]'),
        ('2b.2', 'Sistem memeriksa bahwa N termasuk pilihan langkah 2.3; bila tidak, filter diabaikan (semua '
                 'semester).', '[I]'),
        ('2b.3', 'Sistem mengulang langkah 2.4–2.6 hanya dengan kelas yang semesternya ≤ N, dihitung dari Period '
                 'kelas relatif terhadap tahun masuk (Agustus–Januari = ganjil).', '[P AR-52, AR-55] [I]'),
    ]),
    ('2c', 'Ada data workbook historis', [
        ('2c.1', 'Sebelum langkah 2.4, sistem mencari ImportedDataset berstatus Active pada Cohort mahasiswa yang '
                 'memuat nilai Student itu; pilihan semester (2.3) juga dihitung dari ImportedCourseResult.', '[I]'),
        ('2c.2', 'Bila ada, profil disusun dari ImportedCplMeasurement: nilai akhir mata kuliah (ImportedCourseResult) '
                 '× bobot mentah (ImportedCourseCplMap), dan ambang memakai ambang dataset.', '[I]'),
        ('2c.3', 'Halaman Radar Mahasiswa tampil dengan peringatan bahwa sumber historis tidak memuat rincian CPMK '
                 'dan asesmen, sehingga tombol Jejak snapshot CPL (langkah 3) tidak muncul.', '[B] [I]'),
    ]),
    ('2d', 'Belum ada capaian', [
        ('2d.1', 'Bila Student belum punya capaian di kedua sumber, Halaman Radar Mahasiswa menampilkan "Belum ada '
                 'capaian mahasiswa" tanpa grafik.', '[I]'),
    ]),
]

ALL = {sid: text for _, _, items in UTAMA + ALTERNATIF for sid, text, _ in items}
ALL.update({sid: text for sid, text, _ in PRASYARAT})
LABEL = {sid: lab for _, _, items in UTAMA + ALTERNATIF for sid, _, lab in items}
LABEL.update({sid: lab for sid, _, lab in PRASYARAT})
