# Radar CPL MVP

## Tujuan

Memberi Kaprodi/GPM/Dosen satu layar untuk memilih kurikulum, periode, dan angkatan; membaca capaian CPL skala 0–100; lalu menelusuri angka sampai sumber penilaiannya.

## Rantai data yang dipakai

```text
Score Released
→ Assessment + bobot mata kuliah
→ AssessmentCpmkMap
→ RpsCpmk (RC)
→ CpmkCplMap
→ CourseCplMap
→ Achievement Student/Class pada CalculationRun
→ radar + tabel traceability
```

Dashboard tidak menghitung ulang skor mentah. Ia membaca `CalculationRun` berstatus `Completed` terbaru untuk setiap kelas sehingga hasil yang tampil merupakan snapshot yang dapat diaudit.

Halaman detail mahasiswa (`/students/<nim>/cpl/`) memakai nilai RC/CPMK pada snapshot tersebut, kemudian membentuk nilai lintas-MK dengan rumus yang dapat dibuka langsung dari setiap baris tabel:

```text
kontribusi RC       = nilai RC × bobot RC→CPL
nilai CPL dari MK   = SUM(kontribusi RC)
faktor MK           = bobot raw MK ÷ SUM(bobot raw seluruh MK menuju CPL)
nilai CPL mahasiswa = SUM(nilai CPL dari MK × faktor MK)
```

Tidak ada pembagian dengan jumlah RC atau jumlah MK setelah kontribusi berbobot terbentuk. Contoh catatan `140 → 50%` berarti bobot raw dua MK masing-masing 70 dinormalisasi menjadi `70 ÷ 140 = 50%`, lalu kedua kontribusi MK tetap dijumlahkan.

Skenario ini tersedia langsung melalui `python manage.py seed_radar --reset`.
Pada kurikulum sintetis KUR-2026, CPL-01 diukur oleh IF211 dan IF213 dengan
bobot mentah masing-masing 70%. CPL lainnya memakai kombinasi dua sampai empat
MK agar agregasi lintas-MK dan beberapa RC dalam satu MK dapat diuji dari UI.

## Arti angka MVP

- `Achievement` Student: skor CPL mahasiswa dalam satu kelas/MK, skala 0–100. Status ditentukan oleh threshold individu.
- `Achievement` Class: persentase mahasiswa valid pada kelas tersebut yang mencapai threshold individu. Status ditentukan oleh target cohort.
- Jika beberapa kelas masuk filter, radar level Kaprodi/GPM/Dosen memakai:

```text
100 × jumlah seluruh attained_count / jumlah seluruh valid_count
```

Penggabungan ini mempertimbangkan ukuran kelas. Nilainya adalah persentase **observasi mahasiswa–kelas yang valid**, bukan rata-rata skor.

## Yang sudah diimplementasikan

- Tampilan dashboard mengikuti pola visual OBELIKS: sidebar hijau, header ringan, card radar, panel detail, dan tabel traceability.
- Filter kurikulum, periode, dan angkatan.
- Periode terbaru dipilih otomatis agar dua semester tidak tercampur dalam satu polygon.
- Radar membandingkan capaian dengan target dan menandai CPL yang perlu perhatian.
- CPL tanpa snapshot ditampilkan sebagai keadaan kosong, bukan nilai nol palsu.
- Layout desktop dan mobile, termasuk navigasi mobile.
- Daftar dan detail mahasiswa dengan radar serta rincian MK/RC per CPL.
- Pengulangan MK tidak dihitung dua kali; snapshot `Completed` terbaru untuk MK yang sama dipakai.

## Batas dan fase berikutnya

Halaman mahasiswa sudah menghitung satu nilai CPL unik dari beberapa MK secara read-only. Agar hasil yang sama menjadi snapshot resmi untuk agregasi cohort, fase berikutnya adalah:

1. Kelompokkan Student Achievement berdasarkan mahasiswa + CPL + kurikulum/periode analisis.
2. Simpan hasil SUM berbobot lintas-MK beserta versi `CourseCplMap` yang dipakai.
3. Tetapkan aturan nilai hilang dan kelengkapan bukti sebelum memasukkan mahasiswa ke penyebut.
4. Hitung persentase mahasiswa unik yang nilai CPL gabungannya mencapai threshold.
5. Simpan hasil dan provenance sebagai snapshot baru; jangan menghitungnya hanya di frontend.
