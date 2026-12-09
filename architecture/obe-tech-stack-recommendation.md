# Rekomendasi Tech Stack Unified OBE Platform

Dokumen ini melanjutkan `obe-mvp-current-target-flow.drawio` dan memakai konteks hasil audit source GIBS/OBELIKS, repo RPS OBE Studio, serta rancangan lifecycle RPS yang diberikan.

## Keputusan ringkas

Rekomendasi untuk MVP adalah **reuse-first modular monolith**, bukan rewrite total dan bukan microservices.

```text
Vue 3 + Vite (GIBS existing)
        ↓ HTTPS / REST
Express 5 API modular (GIBS existing + modul OBE baru)
        ↓
PostgreSQL 17
├── public      : tabel existing GIBS
├── obe         : RPS, workflow, review, versioning
├── analytics   : adapter, view, snapshot agregasi
└── audit       : jejak perubahan penting
```

Perubahan teknologi hanya dilakukan jika menyelesaikan kebutuhan bisnis yang nyata. Stack greenfield yang disampaikan pembuat RPS OBE Studio—React, Fastify, Drizzle, Redis/BullMQ, Better Auth dan AI SDK—secara teknis masuk akal, tetapi tidak semuanya perlu dipasang pada MVP integrasi.

## 1. Perbandingan stack existing

| Lapisan | GIBS/OBELIKS existing | RPS OBE Studio existing | Implikasi integrasi |
|---|---|---|---|
| Frontend | Vue 3, JavaScript, Vite, Pinia, Vue Router, Axios, Bootstrap, Chart.js | React, TypeScript, Vite, Zustand, Zod, Tailwind, Base UI/shadcn | Dua framework tidak dapat mengimpor komponen UI satu sama lain secara langsung. Domain model dan algoritma TypeScript RPS masih dapat dipindahkan/dikemas ulang. |
| Backend | Node.js, Express 5, CommonJS | Tidak ada backend multi-user | Backend RPS, workflow dan dashboard perlu ditambahkan. |
| Database | PostgreSQL 17; akses utama memakai raw SQL melalui `pg` | IndexedDB lokal browser | IndexedDB tidak boleh menjadi sumber data institusi. RPS resmi harus masuk PostgreSQL. |
| ORM | Prisma ada secara parsial, tetapi jalur aplikasi memakai raw SQL | Tidak ada | Jangan menganggap GIBS sudah berbasis Prisma. ORM baru harus diadopsi bertahap. |
| Auth | JWT Bearer; token frontend disimpan di `localStorage`; role Admin/Dosen/Mahasiswa | Tidak ada akun/role | Pertahankan identitas existing untuk transisi, tambah GPM/Kaprodi dan hardening sesi. Jangan membuat login kedua. |
| AI | Belum menjadi core GIBS | Browser langsung ke OpenRouter | Pindahkan panggilan AI ke backend agar key, policy, audit dan pembatasan data dapat dikendalikan. |
| Deployment | Node/PM2 dan PostgreSQL; local tersedia lewat Docker Compose | Static single-file/GitHub Pages | Target kampus: container, reverse proxy, TLS, backup, health check dan log terpusat. |

## 2. Stack yang direkomendasikan sekarang

### 2.1 Gaya arsitektur: modular monolith

Gunakan satu API deployment dengan modul yang terpisah secara kode:

```text
apps/api
├── legacy-gibs
├── academic-context
├── rps
├── workflow
├── outcome-adapter
├── analytics
├── follow-up-action
├── export
└── ai-assistant
```

Alasannya:

- Satu tim dapat melakukan deployment dan debugging tanpa orkestrasi service yang kompleks.
- Transaksi `submit → verify → approve` tetap mudah dijaga secara atomik.
- GIBS dan modul baru memakai data relasional yang sama.
- Batas modul masih memungkinkan ekstraksi menjadi service terpisah jika volume atau organisasi tim benar-benar membutuhkannya.

Jangan memulai dari microservices. Belum ada bukti beban atau pemisahan tim yang membenarkan network hop, distributed tracing, service discovery dan konsistensi lintas service.

### 2.2 Runtime: Node.js LTS

- Target deployment baru: **Node.js 24 LTS**, setelah build dan integration test kedua aplikasi lulus.
- Pin versi dengan image Docker dan `.nvmrc`/Volta agar dev, CI dan production sama.
- Jangan memakai versi `Current` untuk production.
- Upgrade runtime dipisahkan dari migrasi data agar rollback lebih sederhana.

Node dipertahankan karena kedua codebase sudah berada dalam ekosistem JavaScript/TypeScript dan kebutuhan AI SDK/worker juga tersedia di ekosistem yang sama.

### 2.3 Frontend: Vue 3 + Vite sebagai shell utama MVP

Pilihan utama:

- Vue 3 + Vite existing.
- TypeScript wajib untuk modul baru.
- Vue Router untuk route per role.
- Pinia hanya untuk auth, context aktif dan state UI lintas halaman.
- Axios/API client terpusat untuk komunikasi server.
- Zod untuk model/form RPS dan validasi payload bersama.
- Chart.js existing untuk line/bar/radar capaian; heatmap dapat dibuat sebagai tabel berwarna terlebih dahulu.
- Bootstrap existing boleh dipertahankan selama MVP; jangan mencampur Bootstrap dan Tailwind pada screen yang sama.

Alasan memilih Vue untuk platform utama:

- Seluruh screen administrasi GIBS sudah Vue.
- Tujuan proyek adalah menambah RPS dan dashboard, bukan membangun ulang semua master data.
- React RPS OBE Studio dapat menjadi referensi UX dan sumber domain logic, tetapi komponen React tidak langsung reusable di Vue.

Strategi reuse RPS OBE Studio:

1. Pisahkan schema, validation rules, tipe RPS dan calculation helper yang tidak bergantung pada React.
2. Jadikan sebagai package TypeScript `packages/obe-domain`.
3. Tulis UI Vue yang memakai domain package tersebut.
4. Gunakan snapshot/golden test dari RPS Studio agar hasil validator lama dan baru sama.

Jika deadline pilot sangat pendek, React editor dapat dipasang sementara pada route terpisah di domain yang sama. Itu harus diberi status **transisi**, bukan arsitektur final, karena dua framework menambah bundle, design system, testing dan knowledge burden.

### 2.4 Backend: pertahankan Express 5 untuk MVP

Pilihan utama:

- Express 5 existing.
- Struktur controller → service → repository/model yang sudah digunakan.
- OpenAPI sebagai kontrak API.
- Validasi request/response memakai Zod atau JSON Schema pada modul baru.
- TypeScript diperkenalkan secara bertahap, tidak dengan satu migrasi besar CommonJS → ESM.
- Endpoint baru menggunakan prefix `/api/v1`.

Fastify adalah pilihan yang baik untuk greenfield TypeScript karena schema-based validation, serialization dan plugin encapsulation. Namun migrasi Express → Fastify tidak langsung menghasilkan fitur RPS atau dashboard. Pertimbangkan Fastify setelah MVP hanya jika:

- tim sepakat menjadikannya standar backend;
- route dan test existing sudah punya coverage memadai;
- migrasi dapat dilakukan feature-by-feature; dan
- tidak ada dua API permanen yang menggandakan auth dan business rules.

### 2.5 Database: PostgreSQL 17 tetap menjadi pusat data

Pertahankan PostgreSQL 17 yang sudah digunakan. Jangan upgrade major version bersamaan dengan implementasi RPS.

Pisahkan namespace tanpa memindahkan tabel existing terlebih dahulu:

```text
public.*
  master dan nilai existing GIBS

obe.*
  rps_master
  rps_version
  rps_cpmk
  rps_sub_cpmk
  rps_meeting
  assessment_plan
  assessment_rubric
  class_rps_link
  review_comment
  workflow_event

analytics.*
  legacy_outcome_normalized
  outcome_snapshot
  cpl_aggregate
  data_quality_summary

audit.*
  audit_event
```

Nama tabel final mengikuti hasil domain modeling; daftar di atas menjelaskan boundary, bukan migration script final.

Aturan penting:

- `public` existing tidak diubah otomatis oleh ORM baru.
- Foreign key dan mapping ID harus eksplisit; jangan melakukan join berdasarkan nama/kode bebas jika ID tersedia.
- Semua hasil agregasi menyimpan `source_system`, `formula_version`, `calculated_at`, `coverage` dan `quality_status`.
- RPS approved memakai immutable version/snapshot; edit berikutnya membuat versi baru.
- Perubahan status dilakukan dalam transaction dan dicatat ke audit log.

### 2.6 Akses database: raw `pg` untuk legacy, Drizzle untuk domain baru

Gunakan dua pola secara sadar:

```text
Legacy GIBS repository  → raw SQL `pg` existing
New OBE repository      → Drizzle + migration versioned
Analytics query         → SQL/view/materialized view yang direview
```

Drizzle cocok untuk modul baru karena tetap dekat dengan SQL, type-safe dan mendukung pendekatan database-first maupun codebase-first. Jangan menjalankan `push` otomatis terhadap database production. Migration SQL harus direview dan dijalankan melalui pipeline/deployment procedure.

Prisma tidak direkomendasikan hanya karena sudah tercantum di `package.json`; source menunjukkan jalur aplikasi utama masih menggunakan `pg` raw SQL. Pilih satu ORM aktif untuk domain baru agar tidak ada tiga gaya persistence yang sama-sama berkembang.

### 2.7 Analytics dan Calculation Engine

Untuk MVP, Calculation Engine bukan service terpisah.

```text
nilai existing GIBS
    → Legacy Outcome Adapter
    → normalisasi + metadata kualitas
    → SQL view/materialized view
    → endpoint dashboard
```

Gunakan PostgreSQL view untuk query sederhana. Gunakan materialized view/snapshot bila query agregat mulai mahal atau dashboard harus menampilkan hasil yang konsisten pada satu waktu. Refresh dapat dijalankan manual/terjadwal setelah import nilai; belum perlu streaming pipeline.

`OutcomeCalculator` tetap dibuat sebagai library/module dengan interface stabil:

```text
LegacyOutcomeCalculator
DirectAssessmentOutcomeCalculator   // Phase 2
```

Dengan interface ini, dashboard tidak perlu dirombak ketika Phase 2 berpindah ke:

```text
AssessmentScore → Sub-CPMK → CPMK → CPL
```

Formula harus versioned dan diuji menggunakan dataset contoh yang hasilnya telah disetujui pihak akademik. Sistem tidak boleh menyebut nilai sebagai “CPL resmi” jika formula dan sumbernya belum disahkan.

### 2.8 Authentication dan authorization

MVP tidak perlu Better Auth jika GIBS tetap menjadi sumber user.

Tahapan yang disarankan:

1. Reuse user dan credential GIBS agar tidak ada login kedua.
2. Tambahkan role/permission `DOSEN`, `GPM`, `KAPRODI`, `ADMIN`, dan hak baca yang diperlukan mahasiswa.
3. Pindahkan bearer token dari `localStorage` menuju secure, `HttpOnly`, `SameSite` cookie ketika frontend dan API sudah berada pada domain yang sama.
4. Terapkan authorization server-side pada setiap command workflow, bukan hanya menyembunyikan tombol.
5. Integrasikan SSO UNDIP melalui protokol resmi OIDC/SAML setelah metadata, claim dan sandbox dari UNDIP tersedia.

Better Auth dapat dipertimbangkan jika proyek benar-benar menjadi greenfield tanpa auth institusi. Memasang Better Auth sekarang berisiko membuat tabel user/session dan lifecycle akun kedua.

Contoh permission, bukan hanya role:

```text
rps:create_draft       DOSEN pengampu
rps:submit             DOSEN pemilik draft
rps:request_revision   GPM/Kaprodi sesuai keputusan bisnis
rps:verify             GPM
rps:approve            KAPRODI
rps:view_approved      role terkait
dashboard:view_program KAPRODI/GPM
```

### 2.9 Redis dan BullMQ

Redis/BullMQ **tidak wajib pada MVP CRUD + workflow + dashboard**.

Tambahkan ketika ada pekerjaan asinkron yang nyata:

- generate DOCX/PDF besar;
- import nilai massal;
- refresh agregasi berat;
- AI batch review;
- retry panggilan provider eksternal; atau
- notifikasi email dalam jumlah besar.

Ketika digunakan:

```text
API → BullMQ queue → worker → PostgreSQL/object storage
                 ↘ Redis menyimpan state antrean, bukan data akademik canonical
```

Redis bukan sumber kebenaran nilai/RPS. Job harus idempotent, mempunyai retry terbatas, timeout, dead-letter handling, dan status yang dapat dilihat user.

### 2.10 AI integration

AI ditempatkan sebagai **assistant**, bukan decision maker.

```text
Frontend
  → POST /api/v1/ai/rps-suggestion
  → AI Gateway di backend
  → provider adapter / AI SDK
  → OpenRouter atau model institusi
  → structured draft
  → deterministic validation
  → preview diff
  → dosen memilih Apply atau Reject
```

AI SDK dapat digunakan sebagai abstraction layer agar provider bisa diganti tanpa mengubah use case. Namun provider, model dan kebijakan tetap ditentukan server.

AI boleh membantu:

- menyarankan redaksi CPMK/Sub-CPMK;
- memeriksa kata kerja Bloom;
- menyarankan alignment CPMK–CPL;
- membuat draft jadwal, assessment atau rubrik;
- merangkum komentar review; dan
- membantu menyusun draft rencana tindak lanjut.

AI tidak boleh:

- memilih CPL resmi di luar CPL yang dibebankan ke MK;
- mengubah RPS tanpa preview dan persetujuan dosen;
- menetapkan VERIFIED/APPROVED;
- menghitung atau mengubah nilai resmi secara generatif; atau
- mengirim data mahasiswa yang tidak diperlukan ke provider.

Setiap operasi AI menyimpan minimal:

```text
actor_id, rps_version_id, feature, provider, model,
prompt_template_version, timestamp, accepted/rejected
```

API key hanya berada di secret backend. Untuk data sensitif, kirim konteks minimum, lakukan redaction NIM/nama bila tidak diperlukan, definisikan retention, dan pastikan ada persetujuan kebijakan institusi.

### 2.11 Export dan file

- Sumber export adalah snapshot RPS version yang approved, bukan state form browser.
- `docx`/docx.js dapat tetap digunakan dalam Node untuk menghasilkan DOCX.
- PDF dapat dibuat dari HTML print template yang sama.
- Object storage S3-compatible/MinIO baru diperlukan jika file hasil dan lampiran harus disimpan; jika selalu dapat diregenerasi, PostgreSQL cukup menyimpan metadata dan version hash.

### 2.12 Deployment

Untuk VPS/komputer UNDIP, gunakan:

```text
Nginx
├── /              → static Vue build
├── /api            → Node/Express API
└── TLS + security headers

Docker Compose
├── web build/server
├── api
├── postgres 17
├── worker          // optional
└── redis           // optional, hanya jika worker dipakai
```

Production database sebaiknya memakai service database terkelola/kampus jika tersedia. Jika PostgreSQL ikut di Compose, wajib ada backup terenkripsi, restore drill, volume terpisah dan monitoring kapasitas.

PM2 boleh dipertahankan bila deployment existing belum containerized, tetapi jangan menjalankan PM2 di dalam container hanya untuk menggandakan process manager tanpa kebutuhan cluster yang jelas.

### 2.13 Observability dan operasi

Minimum production:

- structured JSON logs dengan request/correlation ID;
- health dan readiness endpoint;
- error tracking;
- audit log workflow terpisah dari application log;
- metric latency, error rate, koneksi database dan durasi query dashboard;
- backup harian dan uji restore berkala;
- alert untuk disk, backup gagal dan API error rate;
- timestamp disimpan sebagai UTC, ditampilkan dalam Asia/Jakarta.

### 2.14 Testing dan quality gate

| Jenis | Tool/pola | Yang diuji |
|---|---|---|
| Unit domain | Vitest atau Jest | validator RPS, state transition, formula agregasi |
| API integration | Jest + Supertest existing | auth, permission, transaction workflow, query database test |
| Frontend component | Vue Test Utils | form, error validation, role-specific action |
| End-to-end | Playwright | Dosen submit → GPM verify/revise → Kaprodi approve → dashboard |
| Contract | OpenAPI validation | request/response antara frontend dan backend |
| Calculation golden test | fixture akademik terverifikasi | hasil mahasiswa → CPMK/CPL/agregat tidak berubah tanpa formula version baru |
| Security | dependency scan + authorization negative tests | role tidak boleh mengeksekusi command milik role lain |

CI/CD minimal:

```text
lint → typecheck → unit test → integration test → frontend build
     → migration check → container build → deploy staging → smoke test
```

Migration production dan perubahan formula membutuhkan approval manual.

## 3. Endpoint boundary yang disarankan

```text
GET  /api/v1/academic/contexts
GET  /api/v1/teaching-assignments/me

POST /api/v1/rps
GET  /api/v1/rps/:id
POST /api/v1/rps/:id/submit
POST /api/v1/rps/:id/request-revision
POST /api/v1/rps/:id/verify
POST /api/v1/rps/:id/approve
GET  /api/v1/rps/:id/history

GET  /api/v1/analytics/cpl
GET  /api/v1/analytics/cpl/:cplId/students
GET  /api/v1/analytics/data-quality
POST /api/v1/follow-up-actions

POST /api/v1/ai/rps-suggestions
POST /api/v1/exports/rps/:id
```

Command workflow menggunakan endpoint eksplisit, bukan `PATCH status` bebas. Server memvalidasi actor, current state, kelengkapan RPS dan optimistic version sebelum transisi.

## 4. Keputusan teknologi: sekarang, nanti, atau tidak

| Teknologi | Keputusan | Alasan |
|---|---|---|
| Vue 3 + Vite | **Pakai sekarang** | Mempertahankan semua UI GIBS dan tidak memaksa rewrite. |
| React + Vite | **Referensi/reuse logic; hybrid hanya sementara** | Editor existing bernilai, tetapi React tidak langsung menyatu dengan screen Vue. |
| Next.js | **Tidak perlu** | Sistem adalah authenticated SPA; SEO/SSR bukan kebutuhan inti. |
| Express 5 | **Pakai sekarang** | Backend GIBS sudah berjalan; fitur bisnis lebih prioritas daripada replatform. |
| Fastify | **Evaluasi setelah MVP** | Baik untuk greenfield TS, tetapi migrasi sekarang menambah risiko tanpa menambah fitur. |
| PostgreSQL 17 | **Pakai sekarang** | Sudah menjadi system of record dan cocok untuk transaksi serta agregasi awal. |
| Raw `pg` | **Pertahankan untuk legacy** | Menghindari rewrite query existing. |
| Drizzle | **Pakai untuk schema OBE baru** | Type-safe, dekat dengan SQL dan mendukung existing PostgreSQL. |
| Prisma | **Jangan tambah pemakaian baru** | Ada di repo, tetapi bukan persistence path utama; hindari tiga pendekatan database. |
| Redis + BullMQ | **Deferred/optional** | Baru bernilai ketika ada long-running/retryable jobs. |
| Better Auth | **Tidak untuk MVP** | Reuse user GIBS dan prioritaskan SSO UNDIP; hindari identitas kedua. |
| AI SDK | **Pakai ketika AI dipindah ke backend** | Abstraksi provider, streaming dan structured generation. |
| Docker Compose | **Pakai** | Cocok untuk deployment VPS sederhana dan environment reproducible. |
| Kubernetes | **Tidak perlu sekarang** | Operasionalnya tidak sebanding dengan scope/beban yang diketahui. |

## 5. Urutan implementasi

### Tahap A — fondasi tanpa mengubah hasil existing

- Bekukan dan dokumentasikan kontrak API GIBS yang dipakai.
- Definisikan permission GPM/Kaprodi.
- Tambahkan schema `obe`, `analytics`, dan `audit`.
- Buat academic-context adapter dan Legacy Outcome Adapter.
- Tambahkan metadata kualitas/sumber hasil.

### Tahap B — lifecycle RPS

- Backend RPS, versioning dan relasi kelas paralel.
- UI `Kelas Saya` dan editor RPS.
- Deterministic blocker validation.
- Workflow `DRAFT → SUBMITTED → NEEDS_REVISION/VERIFIED → APPROVED`.
- Audit trail dan export dari approved snapshot.

### Tahap C — dashboard agregat

- Query/view agregasi.
- Filter kurikulum, periode, angkatan, MK dan kelas.
- Drill-down CPL → MK/kelas → mahasiswa.
- Data quality panel dan rencana tindak lanjut.

### Tahap D — AI terkontrol

- Backend AI gateway + secret management.
- Structured suggestion + diff preview + accept/reject.
- Redaction, rate limit, cost budget dan audit.
- Tambahkan BullMQ/Redis hanya jika latency/job volume memerlukannya.

### Tahap E — direct assessment, hanya setelah keputusan akademik

- Enrollment dan AssessmentScore canonical.
- Calculation Engine versioned.
- Reconciliation legacy vs direct OBE.
- Alihkan dashboard ke sumber baru tanpa mengubah kontrak tampilan.

## 6. Risiko terbesar dan mitigasi

| Risiko | Dampak | Mitigasi |
|---|---|---|
| Dua CPMK canonical | Mapping dan dashboard tidak konsisten | Putuskan migrasi/prefill/reference; satu pemilik canonical. |
| Formula CPL existing tidak tersedia | Angka dashboard tidak dapat dipertanggungjawabkan | Validasi formula dengan akademik; tampilkan source/formula/coverage. |
| Rewrite stack sekaligus | Scope membesar dan fitur inti terlambat | Pertahankan Vue/Express; modernisasi per boundary. |
| React + Vue permanen | Beban maintenance ganda | Hybrid hanya pilot dengan exit plan. |
| Auth baru di samping GIBS | User/session ganda | Reuse auth existing, lalu integrasi SSO resmi. |
| AI mengubah data tanpa kontrol | Risiko akademik dan privasi | Backend proxy, structured output, deterministic validation, human approval. |
| Cache menjadi sumber kebenaran | Data capaian berbeda dengan database | PostgreSQL canonical; Redis hanya queue/cache yang dapat dibangun ulang. |

## 7. Referensi teknis resmi

- Node.js release lifecycle: https://nodejs.org/en/about/previous-releases
- Fastify reference dan TypeScript: https://fastify.dev/docs/latest/Reference/
- Drizzle migrations: https://orm.drizzle.team/docs/migrations
- BullMQ queues: https://docs.bullmq.io/guide/queues/
- AI SDK providers: https://ai-sdk.dev/docs/foundations/providers-and-models
- Better Auth: https://better-auth.com/docs/introduction

