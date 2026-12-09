# Relasi inti

## Struktur dan RPS

```mermaid
erDiagram
  curriculum ||--o{ cpl : defines
  curriculum ||--o{ curriculum_course : includes
  course ||--o{ curriculum_course : offered
  curriculum_course ||--o{ class_section : opens
  class_section ||--o{ rps : versions
  rps ||--o{ rps_cpmk : selects
  cpmk ||--o{ rps_cpmk : reused
  rps_cpmk ||--o{ cpmk_cpl_map : maps
  course_cpl_map ||--o{ cpmk_cpl_map : contributes
  cpl ||--o{ course_cpl_map : measured
```

## Pengukuran dan tindak lanjut

```mermaid
erDiagram
  enrollment ||--o{ score : receives
  assessment ||--o{ score : measures
  score ||--o{ achievement_source : evidence
  achievement ||--o{ achievement_source : traces
  achievement ||--o{ achievement_member : aggregates
  achievement ||--o{ cqi : finds
  cqi ||--o{ cqi_action : acts
  cqi_action ||--o{ evidence : proves
  cqi ||--o{ cqi_verification : verifies
  achievement ||--o{ cqi_verification : follows_up
```

Daftar FK lengkap dan sifat nullable terdapat pada relationships.csv. Relasi achievement_member memiliki dua FK ke achievement: parent kelas dan member individu.
