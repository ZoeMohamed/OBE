# Dokumentasi ICONIX — Sistem Pengukuran CPL

## Mengapa ICONIX

Metode ini dipilih karena jalurnya pendek dan tiap langkah menghasilkan artefak yang
dapat diperiksa terhadap kode: **use case → robustness → sequence → domain model**.
Robustness diagram khususnya berguna di sini, karena ia memaksa pertanyaan "apakah
kode kita benar-benar seperti ini?" sebelum diagram berikutnya dibuat.

## Lingkup

Dokumentasi ini sengaja **tidak** mencakup seluruh sistem. Yang didokumentasikan hanya
rantai minimum yang membuat CPL dapat diukur:

> Kaprodi menyiapkan kerangka kurikulum → Dosen Pengampu melaksanakan penilaian →
> sistem menghitung → hasilnya dibaca.

Modul lain (GPM, Dosen Wali, Mahasiswa, CQI, impor workbook historis, rekomendasi AI,
ekspor laporan) dicatat sebagai di luar lingkup pada bagian akhir
`02-spesifikasi-use-case.md`, supaya jelas ditunda dengan sadar, bukan terlewat.

## Isi

| Berkas | Langkah ICONIX | Keterangan |
|---|---|---|
| `01-use-case.puml` | 1 | Diagram use case, sumber teks |
| `01-use-case.png` | 1 | Hasil render, jangan disunting langsung |
| `02-spesifikasi-use-case.md` | 1 | Deskripsi 11 use case beserta keterlacakan ke kode |

Langkah 2 sampai 4 (robustness, sequence, domain model) menyusul setelah daftar use
case di atas disepakati.

## Cara render

Diagram ditulis sebagai teks, bukan digambar manual, supaya dapat diubah dan
dibangkitkan ulang tanpa menggambar dari nol.

```sh
# sekali saja
brew install plantuml graphviz

# tiap kali .puml berubah
plantuml -tpng docs/iconix/*.puml
```

Tanpa Graphviz, PlantUML tetap bisa merender memakai mesin tata letak bawaannya.
Berkas `.puml` di sini sudah memuat `!pragma layout smetana`, jadi perintah di bawah
berjalan hanya dengan Java:

```sh
java -jar plantuml.jar -tpng docs/iconix/01-use-case.puml
```

## Aturan penulisan

1. **Satu sumber kebenaran.** Yang disunting hanya `.puml`; `.png` adalah hasil.
2. **Tiap klaim menunjuk kode.** Setiap use case mencantumkan berkas dan baris, supaya
   isi dokumen dapat diperiksa ulang, bukan dipercaya begitu saja.
3. **Keadaan sekarang ditulis apa adanya.** Use case bertanda (A) saat ini hanya dapat
   dijalankan lewat Django Admin yang dibatasi superuser; batasan itu dicatat, bukan
   disamarkan.
4. **Nomor use case tidak didaur ulang.** Bila sebuah use case dibatalkan, nomornya
   dipensiunkan agar rujukan di dokumen lain tidak berubah makna.
