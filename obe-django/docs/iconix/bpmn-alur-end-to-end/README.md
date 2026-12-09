# Brief BPMN: alur end-to-end pengukuran CPL (Kaprodi, Dosen Pengampu, Dosen Wali)

> **Ingin membaca diagramnya?** Buka [PANDUAN-MEMBACA.md](PANDUAN-MEMBACA.md). Berkas ini adalah brief untuk penggambar. Anotasi A02 dan A03 di bawah sudah usang per 10 Desember 2026; lihat panduan bagian 10.

Representasi BPMN 2.0 dari `../alur-end-to-end-3-aktor.md`. Brief ini untuk agen ilustrator atau untuk digambar di alat BPMN (Camunda Modeler, bpmn.io, draw.io, Visual Paradigm).

**Aturan untuk ilustrator:**
- Gambar persis sesuai tabel elemen (bagian 4) dan tabel alur (bagian 5).
- Jangan menambah, menghapus, atau mengganti nama elemen.
- Bila ada yang tidak jelas, kembalikan ke agen analisis.

---

## 1. Identitas

| Butir | Isi |
|---|---|
| Notasi | BPMN 2.0, satu **pool** "Sistem Pengukuran CPL" dengan **6 lane** |
| Proses | Usulan (*to-be*), sesuai aplikasi saat ini |
| Sumber | `alur-end-to-end-3-aktor.md` bagian 3 dan 3.1 |
| Hasil | `bpmn-alur-end-to-end.png` dan berkas sumbernya (`.bpmn` atau `.drawio`), disimpan di folder ini |
| Kertas | A3 lanskap (420 × 297 mm); alur dibaca kiri ke kanan |

## 2. Lane (atas ke bawah)

| Lane | Isi | Jenis |
|---|---|---|
| L1 Kaprodi | K-01 sampai K-06 | Aktor utama |
| L2 Bagian Akademik / data dasar | Kelas, dosen, peserta, perwalian | Pendukung; usulan dipegang Kaprodi (K-16) |
| L3 Dosen Pengampu | K-07 sampai K-13 | Aktor utama |
| L4 GPM | Verifikasi RPS | Pendukung |
| L5 Sistem | Pemeriksaan, perubahan status, perhitungan | Pendukung |
| L6 Dosen Wali | K-14, K-15, saran | Aktor utama |

## 3. Notasi yang dipakai

| Elemen BPMN | Bentuk | Dipakai untuk |
|---|---|---|
| Start event | Lingkaran garis tipis | Awal proses |
| End event | Lingkaran garis tebal | Akhir proses |
| User task | Kotak sudut bulat + ikon orang | Aksi aktor lewat aplikasi |
| Service task | Kotak sudut bulat + ikon roda gigi | Aksi otomatis sistem |
| Manual task | Kotak sudut bulat + ikon tangan | Aksi di luar sistem |
| Exclusive gateway | Belah ketupat dengan tanda X | Keputusan ya/tidak |
| Parallel gateway | Belah ketupat dengan tanda + | Aksi yang boleh berjalan bersamaan |
| Data object | Lembar kertas dengan sudut terlipat | Berkas Excel yang diunggah |
| Data store | Silinder | Basis data |
| Sequence flow | Panah garis utuh | Urutan |
| Association | Garis putus-putus | Menghubungkan data object ke task |
| Text annotation | Kurung siku terbuka | Catatan |

Gaya: hitam putih, Arial 9–10 pt, label task maksimal dua baris.

## 4. Daftar Elemen

| ID | Lane | Jenis | Label | Jejak |
|---|---|---|---|---|
| SE1 | L1 | Start event | Kurikulum baru disiapkan | — |
| T01 | L1 | User task | Mengimpor kerangka kurikulum | K-01..K-05 |
| D01 | L1 | Data object | Excel kerangka kurikulum | — |
| T02 | L5 | Service task | Memeriksa isi kerangka | aturan R-02..R-13 |
| G01 | L5 | Exclusive gateway | Kerangka valid? | — |
| T03 | L5 | Service task | Menyimpan kurikulum, mata kuliah, CPL, dan bobot (Approved) | K-01..K-05 |
| G02 | L5 | Exclusive gateway | Setiap CPL punya mata kuliah pengukur? | §3.1 |
| A01 | L5 | Annotation | Peringatan saja; perbaikan lewat versi kurikulum baru | — |
| T04 | L1 | User task | Mengimpor target CPL periode | K-06 |
| D02 | L1 | Data object | Excel target CPL | — |
| T05 | L5 | Service task | Menyimpan ambang dan target | K-06 |
| T06 | L2 | User task | Menyiapkan kelas, dosen, peserta, dan perwalian | data dasar (usulan K-16) |
| A02 | L2 | Annotation | Saat ini hanya lewat Django Admin (G-05) | — |
| T07 | L3 | User task | Mengunggah RPS kelas | K-07..K-10 |
| D03 | L3 | Data object | Excel RPS kelas | — |
| T08 | L3 | User task | Mengajukan RPS | K-11 |
| T09 | L5 | Service task | Memeriksa kelengkapan RPS | K-11 |
| G03 | L5 | Exclusive gateway | RPS lengkap? | §3.1 |
| T10 | L4 | User task | Memeriksa dan memverifikasi RPS | verifikasi GPM |
| G04 | L4 | Exclusive gateway | RPS layak? | §3.1 |
| A03 | L4 | Annotation | Jalur "dikembalikan" belum ada di aplikasi (G-07) | — |
| T11 | L3 | User task | Mengunggah nilai kelas | K-12 |
| D04 | L3 | Data object | Excel nilai kelas | — |
| G05 | L5 | Exclusive gateway | Nilai valid? | §3.1 |
| T12 | L3 | User task | Merilis semua nilai | K-13 |
| T13 | L5 | Service task | Menghitung capaian CPL dan menyimpan jejaknya | tahap E |
| A04 | L5 | Annotation | Dipicu tombol Hitung capaian; pemicu resmi belum diputuskan | — |
| G06 | L5 | Exclusive gateway | Capaian kelas mencapai target? | §3.1 |
| T14 | L5 | Service task | Membuka CQI | ranah GPM |
| PG1 | L5 | Parallel gateway (gabung) | — | — |
| T15 | L6 | User task | Melihat daftar mahasiswa bimbingan | K-14 |
| T16 | L6 | User task | Melihat capaian CPL mahasiswa bimbingan | K-15 |
| G07 | L6 | Exclusive gateway | Ada CPL di bawah ambang? | §3.1 |
| T17 | L6 | Manual task | Memberi saran akademik | di luar sistem |
| EE1 | L6 | End event | Capaian terbaca | — |
| DS1 | L5 | Data store | Basis data OBELIKS | — |

## 5. Daftar Alur

| # | Dari | Ke | Label |
|---|---|---|---|
| 1 | SE1 | T01 | — |
| 2 | T01 | T02 | — |
| 3 | T02 | G01 | — |
| 4 | G01 | T03 | ya |
| 5 | G01 | T01 | tidak: perbaiki berkas |
| 6 | T03 | G02 | — |
| 7 | G02 | T04 | ya |
| 8 | G02 | T04 | tidak (peringatan) |
| 9 | T04 | T05 | — |
| 10 | T05 | T06 | — |
| 11 | T06 | T07 | — |
| 12 | T07 | T08 | — |
| 13 | T08 | T09 | — |
| 14 | T09 | G03 | — |
| 15 | G03 | T10 | ya |
| 16 | G03 | T07 | tidak: perbaiki dan unggah ulang |
| 17 | T10 | G04 | — |
| 18 | G04 | T11 | ya |
| 19 | G04 | T07 | tidak: revisi (belum ada, A03) |
| 20 | T11 | G05 | — |
| 21 | G05 | T12 | ya |
| 22 | G05 | T11 | tidak: perbaiki berkas |
| 23 | T12 | T13 | — |
| 24 | T13 | G06 | — |
| 25 | G06 | PG1 | ya |
| 26 | G06 | T14 | tidak |
| 27 | T14 | PG1 | — |
| 28 | PG1 | T15 | — |
| 29 | T15 | T16 | — |
| 30 | T16 | G07 | — |
| 31 | G07 | T17 | ya |
| 32 | G07 | EE1 | tidak |
| 33 | T17 | EE1 | — |

PG1 hanya menggabungkan dua cabang dari G06. Gambar sebagai **exclusive gateway penggabung** (belah ketupat X) bila alat menolak parallel gateway dengan satu cabang aktif.

Association (garis putus-putus):
- D01 → T01
- D02 → T04
- D03 → T07
- D04 → T11
- T03, T05, T13 → DS1
- Annotation A01 → G02, A02 → T06, A03 → alur #19, A04 → T13

## 6. Tata Letak

- Lebar lane sama. Label lane ditulis tegak di sisi kiri.
- Urutan kolom kiri ke kanan mengikuti tahap: A (T01–T05), B (T06), C (T07–G04), D (T11–T12), E (T13–T14), F (T15–T17).
- Alur balik (#5, #16, #19, #22) digambar di atas atau bawah task dengan garis siku, tanpa memotong task.
- Data object diletakkan tepat di atas task yang memakainya.

## 7. Pratinjau (Mermaid)

Pratinjau ini hanya untuk melihat urutan; acuan resmi tetap bagian 4 dan 5.

```mermaid
flowchart LR
  subgraph L1[Kaprodi]
    SE1((Mulai)) --> T01[Impor kerangka kurikulum] 
    T04[Impor target CPL]
  end
  subgraph L2[Bagian Akademik]
    T06[Siapkan kelas, dosen, peserta, perwalian]
  end
  subgraph L3[Dosen Pengampu]
    T07[Unggah RPS] --> T08[Ajukan RPS]
    T11[Unggah nilai]
    T12[Rilis semua nilai]
  end
  subgraph L4[GPM]
    T10[Verifikasi RPS] --> G04{RPS layak?}
  end
  subgraph L5[Sistem]
    T02[Periksa kerangka] --> G01{Valid?}
    T03[Simpan kerangka] --> G02{Setiap CPL terukur?}
    T05[Simpan target]
    T09[Periksa kelengkapan RPS] --> G03{Lengkap?}
    G05{Nilai valid?}
    T13[Hitung capaian] --> G06{Capai target?}
    T14[Buka CQI]
  end
  subgraph L6[Dosen Wali]
    T15[Lihat daftar bimbingan] --> T16[Lihat capaian CPL] --> G07{Di bawah ambang?}
    T17[/Beri saran akademik/] --> EE1((Selesai))
  end
  T01 --> T02
  G01 -- ya --> T03
  G01 -- tidak --> T01
  G02 -- ya / peringatan --> T04 --> T05 --> T06 --> T07
  T08 --> T09
  G03 -- ya --> T10
  G03 -- tidak --> T07
  G04 -- ya --> T11 --> G05
  G04 -. tidak, belum ada .-> T07
  G05 -- ya --> T12 --> T13
  G05 -- tidak --> T11
  G06 -- ya --> T15
  G06 -- tidak --> T14 --> T15
  G07 -- ya --> T17
  G07 -- tidak --> EE1
```

## 8. Cek Sebelum Menyerahkan

- [ ] 6 lane, 1 pool
- [ ] 17 task: 10 user task, 6 service task (T02, T03, T05, T09, T13, T14), 1 manual task (T17)
- [ ] 7 exclusive gateway, 1 gateway penggabung
- [ ] 4 data object, 1 data store, 4 annotation
- [ ] 33 alur, label "ya"/"tidak" di setiap keluaran gateway
- [ ] Setiap task K-xx bisa dicocokkan dengan `alur-end-to-end-3-aktor.md` bagian 3
