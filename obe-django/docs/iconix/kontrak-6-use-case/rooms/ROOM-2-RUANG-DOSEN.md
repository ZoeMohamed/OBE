# Room 2 — RUANG DOSEN (UC2 Mengelola RPS + UC3 Mengelola Nilai)

**Peran:** membuat paket ICONIX lengkap untuk dua use case Dosen Pengampu, dengan meniru pola UC1.
**Mulai setelah:** room Pondasi menulis "POLA UC1 SIAP". Kalau belum, kerjakan dulu bagian 2 (storyboard dan teks), yang tidak bergantung pada pola robustness.
**Baca dulu:** [README.md](README.md) di folder ini, lalu [../uc1-mengelola-kurikulum/README.md](../uc1-mengelola-kurikulum/README.md) sebagai contoh jadi.
**Boleh menulis di:** `../uc2-mengelola-rps/` dan `../uc3-mengelola-nilai/` saja.

## 0. Sumber kebenaran

| Hal | UC2 Mengelola RPS | UC3 Mengelola Nilai |
|---|---|---|
| Spesifikasi | kontrak [§6 UC2](../README.md) | kontrak [§6 UC3](../README.md), rumus di §7 |
| Kebutuhan | K-07, K-08, K-09, K-10, K-11 | K-12, K-13, K-20* |
| Arahan dosen | AR-29, AR-30, AR-32, AR-33, AR-34, AR-35 | AR-35, AR-36, AR-37, AR-38, AR-43 |
| Tugas BPMN | Mengunggah Excel RPS → (Memeriksa berkas RPS) → Mengajukan RPS → Memeriksa kelengkapan → Menandai RPS terverifikasi | Mengunggah Excel nilai → Memeriksa berkas nilai → Menyimpan Draft → Merilis nilai → Menetapkan Released → Memicu perhitungan → Menghitung capaian |
| Layar | `/classes/` (Perkuliahan), `/classes/<id>/` (bagian **Aksi → RPS**), `/classes/<id>/template/rps/` | `/classes/<id>/` (bagian **Aksi → Nilai**, **Aksi → Capaian**, **Hasil perhitungan**), `/classes/<id>/template/nilai/` |
| Template | `templates/obe/classes.html`, `class_detail.html` | `class_detail.html` |
| Kode | `obe/dosen_import.py` (`build_rps_template`, `import_rps_workbook`), `obe/services.py` (`submit_and_verify_rps`, `submit_rps`), `obe/views.py` (`classes`, `class_detail`, `class_action`, `class_template`) | `obe/dosen_import.py` (`build_score_template`, `import_score_workbook`), `obe/services.py` (`release_class_scores`, `calculate_class`) |
| Entity (nama `models.py`) | ClassSection, TeachingAssignment, CourseCplMap (dibaca, untuk [Daftar_CPL]), Rps, RpsMeeting, Cpmk, RpsCpmk, CpmkCplMap, Assessment, AssessmentCpmkMap, AppUser (akun Aplikasi Verifikator), Approval | Enrollment, Assessment, Score, CalculationRun, Achievement, AchievementSource, OutcomeTarget, FormulaPolicy |
| Tes | `DosenFlowTests`, `TemplateExcelBaruTests.test_rps_satu_sheet_…`, `KeputusanArTests.test_ar33_…`, `KontrakEnamUseCaseTests.test_perkuliahan_disaring_…` | `DosenFlowTests`, `TemplateExcelBaruTests.test_nilai_satu_tab_…`, `ImporNilaiLuarTests`, `KontrakEnamUseCaseTests.test_hitung_capaian_hanya_dosen_pengampu`, `OBETests.test_release_creates_audit_and_cannot_repeat` |
| Berkas contoh | `uat/template-contoh/D-rps-kelas.xlsx`, `D-SALAH-rps-kelas.xlsx` | `E1-nilai-template.xlsx`, `E2-nilai-ekspor-siap.xlsx`, `E1-SALAH-nilai-template.xlsx` |

Pesan aplikasi per 11 Des (dari test client; **cek ulang** sebelum dipakai):
- Unggah RPS: "RPS versi 1 tersimpan sebagai Draft: 2 CPMK, 2 pemetaan CPMK–CPL, 2 asesmen, 16 pertemuan. Periksa isinya, lalu tekan tombol Ajukan."
- Ajukan: "RPS versi 1 diajukan dan langsung terverifikasi (asumsi: verifikasi oleh aplikasi verifikator). Dosen sekarang dapat mengunggah nilai."
- D-SALAH: "CPMK CPMK-1: level_bloom harus 1–6." · "Jumlah bobot asesmen harus 1; sekarang 0.9."
- Unggah nilai: "Nilai tersimpan sebagai Draft: 6 baru, 0 diperbarui. Periksa, lalu tekan tombol Rilis."
- E1-SALAH: "2028IF001 A1: skor harus 0–100; tertulis "120"."
- Rilis: "6 nilai dirilis dan sekarang terkunci."
- Hitung: "Capaian kelas dihitung. Hasilnya ada di bagian Hasil perhitungan." Hasilnya: CPL-01 100% Achieved, CPL-02 66,67% Not Achieved.

## 1. Keputusan pemodelan (sudah ditetapkan, ikuti)

1. **"Aplikasi Verifikator" bukan aktor.** Ini akun sistem (A-3, AR-33). Di robustness, gambar sebagai control *Tandai RPS terverifikasi* yang menulis ke entity `Rps` (status) dan `Approval`. Alur GPM lama (`OBE_AUTO_VERIFY_RPS=0`) **tidak digambar**; cukup disebut di teks sebagai catatan pengembangan berikutnya.
2. **Hitung capaian adalah langkah UC3**, bukan use case sendiri. Robustness cukup memuat satu control *Hitung capaian*. Rinciannya muncul di sequence sebagai pesan ke `CalculationRun`, `Achievement`, dan `AchievementSource`, mengikuti kontrak §7 dan isi `calculate_class`.
3. **Alternatif yang digambar** adalah yang ada di kontrak §6 dan **mengubah alur**:
   - UC2: 4a (berkas salah). Kalau P1 BPMN dari Pondasi sudah ada, tambahkan juga pemeriksaan kelengkapan saat Ajukan.
   - UC3: 2a (ekspor SIAP/workbook dikenali), 2b (nilai Released tidak berubah), 4a (mahasiswa tidak lengkap dilewati).
4. **Fitur di luar diagram** (AR-14, sama dengan preseden UC1 "Fitur di layar yang sama tetapi di luar teks"): *Susun di browser* (`/classes/<id>/rps/edit/`, alternatif 4b kontrak) dan *Isi per mahasiswa* (`/classes/<id>/nilai/edit/`). Tulis di bagian "di luar teks" dengan rujukan kode, **jangan digambar**.
5. 4b UC3 (Kaprodi tidak punya tombol Hitung) adalah aturan hak akses. Tulis sebagai catatan prasyarat, bukan alur alternatif yang digambar.
6. **Satu robustness dan satu sequence per UC.** Sequence boleh dipecah menjadi beberapa halaman (SD-2 (1/2)) kalau terlalu panjang.

## 2. Tugas per UC (lakukan untuk UC2, lalu UC3)

| No | Hasil | Catatan |
|---|---|---|
| 1 | `storyboard.md` + `storyboard-*.png` | Tangkapan layar aplikasi asli dari **basis data cerita** (README §4): kelas **2028-UAT201-A**, akun `dosen`. Skrip lama `sumber/capture_uc2.py` dan `capture_uc3.py` masih memakai kelas K66 dan `/tmp/room2`; **sesuaikan ke cerita 2028-UAT201-A**. Template RPS dan nilai sudah berubah 11 Des (pita petunjuk, kolom `kontribusi_mk`), jadi render ulang dari aplikasi, jangan memakai gambar lama |
| 2 | `teks-use-case.md` | Format Rosenberg seperti UC1: kalimat bernomor, label sumber [B]/[P AR-xx]/[D]/[I], glosarium nama diagram, prasyarat, alur utama, alternatif, "di luar teks" |
| 3 | `robustness-ucN.png` + `.puml` + `sumber/spec_robustness_ucN.py` | Satu gambar per UC. Lolos KV-7. Pakai `sumber/iconix_draw.py` (salinan dari UC1) |
| 4 | `sequence-ucN.png` + `.puml` + `sumber/spec_sequence_ucN.py` | Lifeline dari robustness; setiap control muncul sebagai operasi; teks UC di margin kiri |
| 5 | `jejak-ucN.md` | Kalimat → layar → B/C/E → pesan → kode (file:baris, diambil otomatis dengan `codeloc.py`) → tes |
| 6 | `coba-di-aplikasi.md` | Format README §5, termasuk baris berkas SALAH |
| 7 | `README.md` | Daftar berkas + cara membuat ulang (contoh: README UC1) |

**Tidak dikerjakan di room ini:** domain model per UC dan class diagram. Keduanya dikerjakan Ruang Rakit dari operasi di sequence Anda, jadi pastikan nama operasi rapi dan konsisten (KV-3).

## 3. Checklist

```
UC2 Mengelola RPS
[ ] storyboard (cerita 2028-UAT201-A, template RPS terbaru)
[ ] teks-use-case.md
[ ] robustness-uc2 (R-2), lolos KV-7
[ ] sequence-uc2 (SD-2)
[ ] jejak-uc2.md
[ ] coba-di-aplikasi.md (termasuk D-SALAH)
[ ] README.md
UC3 Mengelola Nilai
[ ] storyboard (E1, E2 SIAP, E1-SALAH, Rilis, Hitung, Hasil perhitungan)
[ ] teks-use-case.md
[ ] robustness-uc3 (R-3)
[ ] sequence-uc3 (SD-3), termasuk rincian Hitung capaian sesuai kontrak §7
[ ] jejak-uc3.md
[ ] coba-di-aplikasi.md
[ ] README.md
```

## 4. Prompt pembuka (salin ke chat baru)

```
Kamu room RUANG DOSEN untuk skripsi OBELIKS (ICONIX). Baca dan kerjakan:
/Users/zoemohamed/project/research-system/obe-django/docs/iconix/kontrak-6-use-case/rooms/ROOM-2-RUANG-DOSEN.md
(baca juga README.md di folder yang sama, dan contoh jadi di uc1-mengelola-kurikulum/).
Kerjakan UC2 dulu, lalu UC3. Jangan pakai subagent. Lapor di bagian Laporan berkas itu.
```

## 5. Laporan

*(diisi room Ruang Dosen)*
