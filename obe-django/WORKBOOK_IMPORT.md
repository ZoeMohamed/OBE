# Impor Asesmen CPL Historis

## Status dataset lokal

Dataset aktif berasal dari `Asesmen_CPL_Anonim.xlsx` dengan SHA-256:

`2210ccc92d0cf459ac40078cc3029cf12a332366a704e718f1f964c65b6a086e`

Hasil impor saat ini:

- 185 mahasiswa angkatan 2022;
- 32 sheet mata kuliah dan 4.985 nilai akhir MK;
- 3.453 hasil `mahasiswa × periode × CPL`;
- 5.748 baris sumber pembentuk hasil CPL;
- empat periode dari 2022/2023 GANJIL sampai 2023/2024 GENAP.

## Batas data sumber

Workbook menyimpan nilai akhir MK, kelas, semester, dan bobot MK→CPL. Workbook
tidak menyimpan CPMK/RC, assessment, rubrik, atau skor per komponen. Karena itu
data ditempatkan di tabel `Imported*` dan tidak disamarkan menjadi data
`Assessment`, `Score`, atau `Achievement`.

Setiap hasil tetap dapat ditelusuri:

`ImportedCplMeasurement → ImportedCplSource → ImportedCourseResult + ImportedCourseCplMap`

## Rumus

Untuk satu mahasiswa, periode, dan CPL:

```text
weighted_points = Σ(nilai_akhir_MK × bobot_MK_CPL / 100)
measured_weight = Σ(bobot_MK_CPL yang mempunyai nilai)
nilai_CPL       = weighted_points / measured_weight × 100
coverage        = measured_weight / expected_weight × 100
```

Radar cohort tidak merata-ratakan persentase kelas. Ia menghitung rasio jumlah:

```text
POIN_cohort      = Σ(weighted_points mahasiswa) / jumlah mahasiswa valid
PAKET_cohort     = Σ(measured_weight mahasiswa) / jumlah mahasiswa valid
nilai_CPL_cohort = Σ(weighted_points mahasiswa) / Σ(measured_weight mahasiswa) × 100
capaian_cohort   = mahasiswa dengan nilai_CPL ≥ 60 / mahasiswa valid × 100
```

MK yang tidak muncul pada transkrip sumber diperlakukan sebagai **tidak
diambil**, bukan nilai nol. Karena itu PAKET dan MINIMAL bersifat per mahasiswa.
`expected_weight` adalah jumlah semua MK terpetakan pada periode dan hanya
dipakai untuk menunjukkan cakupan pengambilan, bukan sebagai denominator lulus.
Sumber ini tidak menyediakan KRS, sehingga sistem belum dapat membedakan MK
yang sengaja tidak diambil dari nilai yang seharusnya ada tetapi hilang.

Angka 60 di workbook dipakai sebagai ambang nilai individu. Workbook tidak
menetapkan target persentase cohort, sehingga status tercapai/tidak tercapai
terhadap target cohort dibiarkan kosong sampai kebijakan prodi diberikan.

Mode kumulatif memakai hasil terbaru ketika mahasiswa mengulang MK yang sama,
sehingga satu MK tidak dihitung dua kali.

## Perintah operasional

Validasi tanpa mengubah database:

```bash
python manage.py import_cpl_workbook /path/Asesmen_CPL_Anonim.xlsx
```

Impor setelah validasi:

```bash
python manage.py import_cpl_workbook /path/Asesmen_CPL_Anonim.xlsx --apply
```

Verifikasi ulang seluruh hasil dari tabel sumber DB sekaligus mencocokkan file:

```bash
python manage.py verify_cpl_import --path /path/Asesmen_CPL_Anonim.xlsx
```

Jika kebijakan rumus berubah tanpa mengimpor ulang file, materialisasi lama
dapat dihitung ulang langsung dari tabel sumber:

```bash
python manage.py rebuild_cpl_import
```

Impor idempoten berdasarkan checksum. File yang sama tidak diduplikasi. File
baru membuat dataset baru sebagai `Active` dan dataset aktif sebelumnya menjadi
`Archived`; riwayat lama tidak ditimpa.

## Anomali sumber yang ditangani

`JK22 → CPL-07` memiliki bobot 3 di tabel mapping `Mhs-Smt2`, tetapi bobot 2 di
sheet detail `JK22`. Importer memakai tabel mapping sebagai master bobot dan
kolom G sheet detail sebagai nilai akhir. Peringatan tersebut disimpan pada
`ImportedDataset.notes` agar keputusan koreksi tetap dapat diaudit.

Beberapa formula `Akm-*` juga tidak menjumlahkan seluruh sel `PAKET` dalam
kelompok kolom merge. Sistem tidak mengimpor nilai agregat cache tersebut;
agregat selalu dihitung ulang dari nilai akhir dan mapping yang tersimpan di DB.
