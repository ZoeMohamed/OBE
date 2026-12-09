# Hasil sinkronisasi dan deployment — 26 September 2026

Backend utama di VPS sekarang sama dengan `backend_dev/main`: **`d46d774`**.
Penggabungan main dan HYROX selesai, lulus pengujian, dipush, lalu dideploy.
Forum juga diperbaiki setelah pemeriksaan aplikasi menemukan konfigurasi Mongo
Rails yang sudah kedaluwarsa. Home, profil, daftar chat, dan forum berhasil
dibuka memakai sesi simulator yang sudah ada.

Ini menggantikan kesimpulan laporan sebelum perbaikan. Hasil ini membuktikan
sinkronisasi release dan pemeriksaan yang disebutkan di bawah, bukan seluruh
fitur produk atau distribusi TestFlight baru.

## Repo, branch, URL, dan arti “live”

`backend_dev` adalah **nama repository Node backend**. `main` adalah **branch
di dalam repository tersebut**. Keduanya bukan dua URL API yang bersaing.

| Komponen | Identitas setelah pekerjaan | Peran |
|---|---|---|
| Backend Node | `backend_dev/main` = `d46d77445e00d923c5d2806639ea599d1939c433` | Login, profil, home, chat, tournament |
| Release Node aktif | `/app/releases/api-20260926-093440-d46d774` | Source yang benar-benar dijalankan VPS |
| Client Flutter | `sports_migration/main` = `15ee756fefcd99a29fce179a909a892b1cf01184` | Aplikasi Riverpod |
| Kode build simulator | `f691268ce208c0bb7704430818c2bec927b9a00a` | Commit berikutnya `15ee756` hanya dokumentasi; kode aplikasi sama |
| Forum Rails | `04fd8234d127e984fa10eaac22b77266377fc85c` | Source tetap, konfigurasi koneksi runtime diperbaiki |
| API utama | `http://103.210.69.43:8080` | Node |
| API forum | `http://103.210.69.43` | Caddy port 80 → Rails |

“Live” berarti versi tertentu sudah dijalankan server. Halaman bisa sudah ada
sejak lama, tetapi versi source yang melayani halaman itu bisa berubah.
Deploy backend tidak otomatis memperbarui aplikasi yang sudah terpasang di
telepon. Build aplikasi harus dibuat dan didistribusikan sendiri.

```mermaid
flowchart LR
    A[Perubahan backend] --> B[GitHub backend_dev / main]
    B --> C[sudo koplay-deploy]
    C --> D[Node VPS :8080]
    E[sports_migration / main] --> F[Build aplikasi Riverpod]
    F --> D
    F --> G[Caddy :80 → Rails Forum]
```

`sports-app/Json` tetap referensi legacy. `fullstack_koplay` adalah bahan
prototype/referensi yang diaudit sebelumnya; keduanya bukan sumber deployment
Node yang baru ini.

## Pekerjaan kecil yang selesai

1. **Gabungkan backend.** Satukan main `be3bdc3` dan HYROX `47df527` dalam clone
   terpisah. Pertahankan API dari kedua sisi. Tidak ada index merge yang belum
   selesai atau conflict marker pada source runtime.
2. **Benahi konflik perilaku.** Pertahankan onboarding, Google login, OTP,
   password reset, email change, founding claim, discovery, leaderboard, chat,
   notifikasi, dan HYROX. Start chat yang memakai percakapan lama mengembalikan
   `{chat, message}` dan menyimpan tepat satu pesan.
3. **Amankan rehearsal deployment.** Container dry-run tidak menjalankan worker
   ganda atau membuat index otomatis. Kegagalan aktivasi/health masuk jalur
   rollback; timeout health memiliki batas waktu.
4. **Selaraskan client.** Ubah default forum dari port 3000 ke proxy port 80.
   Script build memvalidasi dan memasukkan kedua URL secara eksplisit.
5. **Test, backup, deploy, cocokkan source.** Kandidat dipush ke main, dry-run
   lulus, deploy commit tetap lulus, lalu source runtime dibandingkan dengan Git.
6. **Perbaiki dependensi forum yang ditemukan saat pengujian aplikasi.** Rails
   lama memakai `host.containers.internal:44444` dan kredensial Mongo lama.
   Health `/up` tidak mendeteksi masalah ini; authenticated `/forums` semula
   gagal setelah menunggu Mongo. Konfigurasi Rails kini memakai URI database
   yang berlaku dan hostname Mongo pada jaringan privat.

Rails menggunakan image Ruby yang sama persis dan mount yang sama. Alamat
privat Mongo yang sedang digunakan dipertahankan dalam Quadlet; Mongo tidak
direstart. Tidak ada port database publik baru atau perubahan firewall.
Preflight membuktikan Mongo ping, koneksi PostgreSQL, dan tidak ada migrasi
tertunda. Start Rails baru tidak menjalankan `db:migrate`.

## Bukti pengujian

| Pemeriksaan | Hasil | Batas bukti |
|---|---|---|
| Syntax runtime backend | 135 file lulus | Node 24.14.0, sama dengan runtime server |
| Unit backend | **596/596 lulus** | Koneksi database/jaringan eksternal diblokir dalam suite |
| Integrasi Mongo disposable | **6/6 lulus** | Termasuk guard target dan kontrak HYROX, Padel Start, serta auth/chat HTTP |
| Auth/chat dengan Mongo nyata lokal | Lulus | Fresh register/login/profile; request/accept; reuse chat tepat satu pesan; unread/read; outsider ditolak; per-viewer deletion; group membership |
| Surface route | 360 method/path runtime unik | Union kedua parent dipertahankan; deklarasi 84 main + 17 forum dari client tercakup |
| Deployment plan, rehearsal, rollback-control | Lulus | Rollback kegagalan diuji dengan shell harness; rollback server hidup tidak dijalankan |
| Flutter analyzer | Lulus | Tidak ada issue |
| Flutter suite | **844/844 lulus** | Hasil proses dicatat oleh agent frontend; raw log suite lengkap tidak disimpan |
| Config/forum focused suite | 60 lulus | Bagian dari validasi frontend, jangan dihitung sebagai 60 tambahan ke 844 |
| Script build origin | 5 kasus lulus | Dua define, HTTP internal opt-in, stale port ditolak, HTTPS DNS dan IP handling |
| Build simulator | Lulus | Kedua URL eksplisit; Firebase plist lokal yang diabaikan Git tidak dicommit |
| Simulator iPhone 16e | Lulus | Bundle `michelletian.sport-app.riverpod` terpasang dan berjalan |
| Live app read-only | Lulus | Home, profil, inbox chat, dan forum tampil dengan sesi yang sudah tersimpan |
| Source live vs commit | **138 file, 0 perbedaan** | Runtime source, package manifest/lock, dan deploy helper |
| Live Node | Health dan DB 200 | Service active; restart count 0 pada pemeriksaan akhir |
| Live Forum sesudah perbaikan | Authenticated GET 200 | Feed tampil; pemeriksa terpisah melihat 21 GET/21 respons 200 tanpa error koneksi Mongo |

Aktivasi Node tercatat **26 September 2026 16:34:56 WIB**. Bukti Forum dari
aplikasi pada **16:56 WIB** menunjukkan respons 200 dalam 303 ms dan 121 ms;
pemeriksaan berikutnya tetap berhasil. Timestamp final ada di
[runtime-final.txt](evidence-sync-20260926/runtime-final.txt).

Tidak ada percakapan dibuka untuk mengubah status baca, pesan produksi dikirim,
profil diedit, atau akun test dibuat di VPS dalam pengujian ini. Test persistensi
memakai data sintetis dalam Mongo lokal disposable; container test sudah dihapus.

## Backup dan recovery

- Release Node sebelum perubahan tetap tersedia; helper mendukung
  `sudo koplay-deploy --rollback`.
- Backup server: `/app/backups/sync-20260926/`, termasuk konfigurasi service dan
  deploy helper sebelumnya.
- Backup Mongo yang berhasil adalah **`mongodb-authenticated-before.gz`**,
  2.492.353 byte; pemeriksaan gzip lulus. Percobaan backup awal tanpa autentikasi
  gagal dan **bukan** backup yang dinyatakan valid. Restore rehearsal tidak
  dijalankan pada server.
- Container Rails lama dipertahankan sebagai
  `rails_app_before_sync_20260926`, berhenti dengan restart policy `no`.
  Konfigurasi sebelum perubahan dan env pengganti disimpan privat di VPS pada
  `/home/koplayns/.local/state/koplay-sync-20260926/`; isinya tidak dicopy ke repo.
- Konfigurasi Mongo Quadlet sebelum pin IP disimpan dalam direktori backup.

## Keadaan folder lokal

| Folder | Keadaan |
|---|---|
| `/Users/zoemohamed/project/koplay-sync-20260926-backend` | Clone integrasi yang source-nya sama dengan main dan live `d46d774`; install dependency lokal mengubah vendor tracked, tidak ikut commit |
| `/Users/zoemohamed/project/koplay-sync-20260926-frontend` | Clone bersih pada frontend main `15ee756` |
| `/Users/zoemohamed/project/sports_migration` | HEAD sudah fast-forward ke `15ee756`; pekerjaan HYROX/navigation yang belum dicommit tetap dipertahankan |
| `/Users/zoemohamed/project/api` | HEAD lama `094bc46` dipertahankan karena 51 perubahan/untracked source; `origin/main` sudah difetch ke `d46d774` |
| `/Users/zoemohamed/project/api-release-20260925` | Working tree merge lama dipertahankan; tidak dipakai sebagai source deployment baru |

Jadi **main GitHub dan release VPS sudah sinkron**, sedangkan pekerjaan lokal
yang belum dicommit tidak dipaksa masuk release dan tidak dihapus. Untuk backend
baru, clone integrasi di atas adalah dasar yang sudah sesuai server. Jangan
menganggap HEAD lama di folder `api` sebagai versi server saat ini.

## Alur deployment berikutnya

Perubahan backend harus dicommit dan masuk ke **`backend_dev/main`** terlebih
dahulu. Sesudah itu, di VPS jalankan `sudo koplay-deploy`. Script mengambil
source GitHub main, memverifikasi kandidat, lalu mengaktifkan release.
Copy folder lokal langsung ke release aktif bukan alur deployment ini.

Perubahan `sports_migration` membutuhkan build/install atau distribusi aplikasi
baru. `sudo koplay-deploy` hanya memperbarui Node backend; tidak membangun
Flutter atau otomatis mengganti source/config Rails.

## Yang belum dibuktikan

- Fresh login dari telepon fisik setelah deployment; yang terbukti adalah fresh
  login pada integrasi lokal dan sesi live yang sudah tersimpan di simulator.
- Pengiriman pesan dua perangkat, penerimaan push APNs/FCM, serta tap routing
  pada build TestFlight baru.
- Semua fitur bisnis di seluruh domain, restore backup nyata, dan failover
  produksi penuh. Pengujian ini tidak menyatakan jaminan nol bug.
- Perubahan lokal HYROX/navigation yang masih dikerjakan pihak lain belum
  menjadi bagian dari commit/build yang dipublikasikan dalam pekerjaan ini.

## Referensi bukti

- [Checklist pekerjaan](sync-execution-plan-2026-09-26.md)
- [Review akhir independen](sync-independent-final-review-2026-09-26.md)
- [Validasi frontend](frontend-sync-validation-20260926.md)
- [Unit backend](evidence-sync-20260926/koplay-sync-full-pass.tap)
- [Integrasi auth/chat](evidence-sync-20260926/koplay-sync-authchat-final.tap)
- [Integrasi HYROX](evidence-sync-20260926/koplay-sync-hyrox-integration.tap)
- [Integrasi Padel](evidence-sync-20260926/koplay-sync-padel-integration.tap)
- [Log build iOS](evidence-sync-20260926/koplay-sync-frontend-build.log)
- Spec Kit bug record dan pasangan domain/testing forum serta release sudah
  dipush ke `sports_migration/main` dalam commit dokumentasi `15ee756`.
