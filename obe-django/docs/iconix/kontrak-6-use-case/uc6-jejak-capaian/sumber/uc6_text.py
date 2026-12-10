"""Satu sumber kalimat teks use case UC6 (teks-use-case.md, margin sequence KV-7, tabel jejak)."""

PRASYARAT = [
    ('P1', 'UC6 hanya dijalankan dari UC4 langkah 3 («include»): aktornya sama dengan UC4 (Kaprodi, Dosen Pengampu, '
           'Dosen Wali, Mahasiswa) dan Halaman Radar Mahasiswa sedang terbuka.', '[B] [P AR-08]'),
    ('P2', 'Capaian yang dipilih adalah Achievement individu (scope Student) dari perhitungan resmi UC3.', '[B]'),
]

UTAMA = [
    ('1', 'Aktor memilih satu capaian dari radar mahasiswa.', [
        ('1.1', 'Aktor menekan Jejak snapshot CPL pada rincian satu mata kuliah di Halaman Radar Mahasiswa (UC4 '
                'langkah 3.1).', '[B] [P AR-08, AR-56]'),
        ('1.2', 'Sistem mencari Achievement itu di antara capaian yang boleh dilihat aktor: capaian kelas '
                '(ClassSection) Program Kaprodi atau kelas yang diampu, atau capaian individu milik Student aktor '
                'sendiri atau mahasiswa bimbingan aktifnya.', '[B] [P AR-42, AR-53, AR-54]'),
    ]),
    ('2', 'Sistem menampilkan tabel jejak.', [
        ('2.1', 'Sistem mengambil AchievementSource milik Achievement itu; setiap baris menghubungkan Score, '
                'Assessment, AssessmentCpmkMap, RpsCpmk, dan Cpmk, beserta koefisiennya.', '[B]'),
        ('2.2', 'Sistem mengambil ambang dari OutcomeTarget milik Achievement itu; tanpa OutcomeTarget dipakai 60.',
         '[P AR-23, AR-49] [I 60]'),
        ('2.3', 'Sistem menandai skor yang persentasenya terhadap skor maksimal Assessment di bawah ambang, dan hasil '
                'individu (nilai Achievement) yang di bawah ambang.', '[B] [P AR-49]'),
        ('2.4', 'Sistem menampilkan Halaman Jejak Capaian: nilai, status, dan ambang capaian, lalu tabel Mahasiswa, '
                'CPMK, Asesmen, Skor, Koefisien, Hasil individu (50 baris per halaman); angka di bawah ambang merah.',
         '[B] [P AR-49, AR-56] [I 50]'),
    ]),
]

ALTERNATIF = [
    ('1a', 'Capaian di luar cakupan', [
        ('1a.1', 'Aktor membuka alamat Achievement yang tidak boleh dilihatnya (mis. capaian mahasiswa lain).', '[B]'),
        ('1a.2', 'Sistem menampilkan Halaman Tidak Ditemukan (404).', '[B] [I]'),
    ]),
    ('1b', 'Capaian dari workbook historis', [
        ('1b.1', 'Bila profil di Halaman Radar Mahasiswa berasal dari workbook historis (UC4 alternatif 2c), tombol '
                 'Jejak snapshot CPL tidak ada, karena sumber itu tidak memuat CPMK, asesmen, dan skor; UC6 tidak '
                 'dapat dimulai.', '[B] [I]'),
        ('1b.2', 'Aktor tetap membaca rincian MK → CPL (nilai akhir mata kuliah × bobot mentah) di Halaman Radar '
                 'Mahasiswa.', '[I]'),
    ]),
]

ALL = {sid: text for _, _, items in UTAMA + ALTERNATIF for sid, text, _ in items}
ALL.update({sid: text for sid, text, _ in PRASYARAT})
LABEL = {sid: lab for _, _, items in UTAMA + ALTERNATIF for sid, _, lab in items}
LABEL.update({sid: lab for sid, _, lab in PRASYARAT})
