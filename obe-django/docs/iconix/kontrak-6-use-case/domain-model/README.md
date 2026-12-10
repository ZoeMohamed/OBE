# Domain Model OBELIKS (kontrak 6 use case)

Domain model adalah artefak **Requirements Review** ICONIX: kelas domain, atribut penting, relasi, dan multiplisitas. **Belum ada operasi**; operasi baru muncul di class diagram (room 4) dari hasil sequence diagram.

| Berkas | Isi |
|---|---|
| [domain-model.png](domain-model.png) | Gambar domain model (hitam putih) |
| [domain-model.puml](domain-model.puml) | Sumber PlantUML dengan isi yang sama |
| `sumber/spec_domain.py` | Spesifikasi Python yang menghasilkan `.puml` dan `.png` sekaligus |

## 1. Dari mana isinya

- Sumber satu-satunya: `obe-django/obe/models.py` per 10 Des 2026 (tidak berubah oleh pembaruan kode malam itu).
- Nama kelas dan atribut **sama persis** dengan kode (KV-2, K14/AR-19). Kolom `id` tidak ditulis.
- Setiap garis adalah foreign key (FK) yang benar-benar ada. Ujung **1** ada di kelas yang dirujuk, ujung **\*** di kelas yang memegang FK, **0..1** berarti FK boleh kosong (`null=True`).
- Sudah dicek otomatis: 33 kelas, semua atribut, semua garis, dan semua multiplisitas cocok dengan `models.py`. Satu-satunya FK yang tidak digambar adalah `FormulaPolicy.parameters → JsonDocument`, karena `JsonDocument` sengaja tidak dimasukkan (lihat bagian 3).

## 2. Kelas yang dimasukkan (33)

| Paket | Kelas | Dipakai oleh |
|---|---|---|
| Kurikulum (UC1) | Program, Curriculum, Course, CurriculumCourse, Cpl, CourseCplMap, OutcomeTarget, Period, FormulaPolicy, Cohort | UC1 (ditulis), UC2–UC6 (dibaca) |
| Kelas dan RPS (UC2) | ClassSection, TeachingAssignment, Student, StudentAdvisor, Enrollment, Rps, RpsMeeting, Cpmk, RpsCpmk, CpmkCplMap, Assessment, AssessmentCpmkMap | UC2 (ditulis), UC3–UC6; data kelas/mahasiswa dari impor Data Akademik (asumsi A-4) |
| Nilai dan capaian (UC3) | Score, CalculationRun, Achievement, AchievementSource | UC3 (ditulis), UC4–UC6 (dibaca) |
| Pengguna | AppUser, Role, UserRole | Semua UC (siapa melihat apa) |
| **[I]** Data workbook historis | ImportedDataset, ImportedCourseCplMap, ImportedCourseResult, ImportedCplMeasurement | Dibaca UC4/UC5 (radar dan matriks dari workbook asesmen lama). Label [I] karena hanya ada di kode/data, bukan di dokumen kebutuhan |

**Dua cara menulis relasi** (keduanya UML yang sah):
- **Garis** untuk relasi struktur.
- **Atribut bertipe** (`owner : AppUser`) untuk FK "pelaku" ke AppUser (`owner`, `set_by`, `author`, `verified_by`, `graded_by`) dan untuk FK dari paket [I] ke paket lain. Alasannya supaya gambar tidak penuh garis ke AppUser dan paket [I] tetap terpisah.

**Nama FK yang berbeda dari nama kelasnya:** `class_ref` → ClassSection, `target_ref` → OutcomeTarget, `advisor` → AppUser, `assessment_map` → AssessmentCpmkMap.

## 3. Kelas yang tidak dimasukkan (28) dan alasannya

| Kelas di `models.py` | Alasan tidak dimasukkan |
|---|---|
| Cqi, CqiAction, CqiVerification, Evidence | CQI disembunyikan sementara (K5, AR-44, asumsi A-5). Evidence hanya dipakai untuk bukti CQI/RPS |
| AiPrompt, AiSuggestion, AiContextRef, AiUsage | Rekomendasi AI di luar lingkup (A-5) |
| Approval | Catatan verifikasi RPS oleh GPM. GPM bukan aktor (K4, AR-33); dibuat otomatis oleh `services.py` saat RPS diverifikasi |
| Rubric, RubricItem, RubricLevel, RubricScore | Rubrik tidak diisi aktor: dibuat otomatis satu butir "Skor total" saat impor RPS (`dosen_import.py:546–547`) dan saat impor nilai (`dosen_import.py:845`) |
| JsonDocument | Penyimpan JSON teknis (snapshot audit, parameter formula), bukan konsep domain |
| AuditLog | Jejak audit teknis. Di sequence hanya ditulis sebagai catatan "audit() [I]" |
| Session, LoginProfile | Urusan login; login bukan use case (K2, AR-09). LoginProfile menghubungkan akun Django ke AppUser |
| GraduateProfile, CplProfileMap, KnowledgeArea, CourseKnowledgeMap, SubCpmk, MeetingSubCpmk, LearningMaterial, MeetingAssessment, JobRun | Ada di skema, tetapi tidak dibaca atau ditulis oleh alur 6 use case |
| AchievementMember | **Temuan:** dipakai `calculate_class` (`services.py:222`) dan halaman jejak untuk capaian kelas (`views.py:1235`). Tidak ada di daftar tugas. Usul: tambahkan bila sequence UC3/UC6 memerlukannya |
| ImportedCplSource | **Temuan:** dipakai radar/matriks data workbook (`services.py:786`). Tidak ada di daftar tugas. Usul: tambahkan ke paket [I] bila sequence UC5 memerlukannya |

## 4. Aturan data yang terlihat dari model (untuk class diagram nanti)

| Aturan | Di kode | Label |
|---|---|---|
| Kombinasi program + kode + versi kurikulum unik | `Curriculum.unique_together` | [I], sejalan AR-28 |
| Satu target untuk CPL **atau** CPMK, tidak keduanya | `outcome_target_check_0` | [I] |
| Kontribusi pemetaan MK–CPL > 0 | `course_cpl_map_check_0`; batas ≤ 1 dicek saat impor (AR-21) | [I] + [P AR-21] |
| Bobot asesmen di MK 0–1, skor maksimal > 0 | `assessment_check_0`, `assessment_check_1` | [I] |
| Nilai `Released` wajib punya waktu rilis | `score_check_1` | [I] |
| Capaian `Student` punya mahasiswa, capaian `Class` tidak | `achievement_check_1` | [I] |
| RPS `Verified` tidak boleh diverifikasi pembuatnya sendiri | `rps_check_0` | [I], lihat AR-33 |

## 5. Cara membuat ulang gambar

PlantUML dan Graphviz **tidak terpasang** di komputer ini, dan isi diagram tidak boleh dikirim ke server PlantUML online. Karena itu satu spesifikasi Python menghasilkan dua keluaran yang isinya sama: `.puml` (sumber resmi) dan `.png` (digambar sendiri lewat SVG → Chrome headless).

```sh
cd /Users/zoemohamed/project/research-system/obe-django
.venv/bin/python docs/iconix/kontrak-6-use-case/domain-model/sumber/spec_domain.py
```

Bila kelak PlantUML tersedia, `domain-model.puml` bisa dirender langsung. Tata letaknya akan berbeda dari PNG (PlantUML mengatur posisi sendiri), tetapi isi kelas, atribut, dan relasinya sama.
