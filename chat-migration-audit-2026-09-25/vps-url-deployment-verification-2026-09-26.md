> Historical pre-fix snapshot. The current outcome is recorded in [the 26 September execution result](sync-deployment-result-2026-09-26.md). The main/live divergence and Forum failures described below have since been repaired.

# VPS, URL, repository, and deployment verification — 26 September 2026

Observed approximately 00:43–00:50 WIB. Read-only infrastructure/source review and HTTP probes; no deployment, app installation, message sends, or user-source changes. This supersedes the active-release conclusions in the 25 September report.

## Conclusion

The primary API is reachable and its database connection is ready. The environment is not fully reconciled: the live release differs from GitHub main, the frontend's default forum port times out externally, installed simulator bundles differ from current source, and source-level chat incompatibilities remain. Successful fresh login and authenticated end-to-end chat have not been demonstrated in this check.

## What each name means

| Name/address | Meaning |
| --- | --- |
| `koplaysport/backend_dev` | GitHub repository configured as the deployment script's source |
| `main` | A branch inside that repository; it is not a server or API URL |
| `http://103.210.69.43:8080` | Main Node API: login, profile, home/discovery, chat, tournaments |
| `http://103.210.69.43:3000` | Flutter's default Rails forum API origin; externally timed out in this check |
| `http://103.210.69.43` | Port 80 Caddy proxy to the same Rails service; reachable |
| `http://127.0.0.1:18080` on VPS | Temporary private deployment rehearsal port, not an application endpoint |

Normal intended flow: backend source changes → push/merge to backend repository main → a human runs `sudo koplay-deploy` → VPS release changes. The documented process is not automatic deployment on push. This flow must first account for the current branch divergence described below.

## Current live release and divergence

- `sudo koplay-deploy --list` marks `api-20260925-hyrox-47df527` live.
- Running container bind mount independently points to that same release.
- 125 tracked runtime source/package files were hashed against commit `47df527fd561de4120428e3a997b06f2a5d87790`; all matched. This verifies more than the release directory's name.
- `api-koplay` was active/running, zero systemd automatic restarts; started at 25 September 20:40:55 WIB.
- `/app/releases/DEPLOYS.log` records the manual switch at **25 September 20:43:06 WIB**, from `api-20260925-0828-35ada5c` to the HYROX release.
- Earlier main releases were deployed at 14:42 and 15:28 WIB. Therefore the PO's earlier main-deployment message describes a real earlier state, superseded by the later manual switch.
- GitHub `backend_dev/main` now points to `be3bdc34e72b6e0a83026798da2c280b53a7f283`.
- The server's cached Git mirror main still points to `35ada5c`; fresh `ls-remote` was used to avoid treating that cache as current GitHub state.
- Isolated local fetch confirms live HYROX and current main have diverged: 44 commits on HYROX absent main, 10 on main absent HYROX, common ancestor `240bc813`. Neither tip contains the other; 190 files differ.
- Current main versus the previously deployed `35ada5c` changes only deployment script/docs, not application behavior.
- Static route comparison: HYROX has 32 routes absent main, including workouts, tournament start/live, chat start-join, email OTP/change, and sponsorship routes. Main has `/discovery/swipes`, absent HYROX.

**Deployment implication:** Running plain `sudo koplay-deploy` now would fetch current main and attempt to replace the running HYROX release. A green database readiness check would not prove those features were preserved. Reconcile the intended feature changes before treating this as a routine update. No deployment command was run during verification.

## HTTP observations

| Request | Observed result | What it establishes |
| --- | --- | --- |
| Main `/health` | 200, `status: ok` | Node responds |
| Main `/health/db` | 200, `status: ok`, `db: 1` | Mongoose connection ready |
| Main `/sports` | 200, array of 8 entries | Public catalog responds |
| Main `/profile`, `/chats`, `/group-chat`, `/discovery/users`, `/leaderboard/general` without token | 401 | Authentication gate responds; not successful authenticated behavior |
| Main `POST /login` with empty JSON, requested locally on VPS | 400 | Missing-field validation; not a successful login |
| Public port 3000 `/up` | Timeout twice, at 8 and 12 seconds | Default forum origin unreachable from this workstation during checks |
| VPS localhost port 3000 `/up` | 200 | Rails process responds locally |
| Public port 80 `/up` | 200 | Caddy-to-Rails proxy responds |
| Public port 80 `/forums` | 401 | Forum route reachable, requires authentication |
| Main port 8080 `/forums` | 404 | Forum is not served by the main Node API |
| Raw-IP HTTPS port 443 `/up` | Connection reset | This tested HTTPS URL is not usable; no conclusion about untested DNS hostnames |

Caddy's current configuration is `:80 { reverse_proxy rails_app:3000 }`. Ports 80/3000 target the same Rails service, not separate main/dev copies. Exact cause of external port-3000 timeout was not established; no firewall changes were made.

## Frontend configuration and installed builds

Current `sports_migration` is clean main `69f3e6be1bb62adf5795ad9c26802e3d63b468f1` at inspection.

- `lib/core/config/api_config.dart:4–12`: primary API default 8080, forum default 3000; compile-time overrides are `KOPLAY_API_BASE_URL` and `KOPLAY_FORUM_API_BASE_URL`.
- Chat uses the shared primary API client. Forum uses its separate client.
- Current generated iOS build configuration has no API URL override. This does not prove the URL embedded in every previously installed/TestFlight binary.
- `tool/build_ios_testflight.sh` requires `KOPLAY_RELEASE_API` and compiles it into the primary API override.
- Current source bundle is `michelletian.sport-app.riverpod`. Neither inspected simulator has that identifier installed.
- iPhone 16e has `michelletian.sport-app.json` v1.0.0 (1); iPhone Air has `com.example.sportsMigration` v1.0.0 (1), plus legacy apps.
- Previous UI inspection showed placeholder Chat in those migration-labelled builds. This check reconfirmed bundle inventory, not a new current-source UI test.

## Chat source compatibility: current frontend versus live 47df527

Confirmed remaining gaps, without sending messages:

1. Existing-conversation `POST /chats/start` delegates to `sendMessage`, returning only `{message}`. Current frontend `lib/features/chat/data/chat_repository.dart:170–177` requires a `chat`/`conversation` object. A draft targeting an existing thread can save a server message yet show an error in the client.
2. Live tournament-card messages use `type: tournament` and `tournamentCard`. Current `chat_models.dart:350` drops messages without text/image and does not model tournament cards. Empty-note cards can disappear; others show only their note.
3. Backend read-receipt fields are not presented by current frontend models. This is a presentation gap, not proof of unread persistence failure.

Compatible source contracts: basic chat routes, direct-only inbox, group inbox fields, scalar unread values, and both direct/group history GET marking messages read. `/chats/start-join` exists again in the live HYROX release; the earlier main-release removal statement is no longer current.

The previous 99 passing mocked tests belonged to a different release snapshot and are not reused as evidence for this live release.

## Repository naming caveat

Local `/project/api` still has origin `git@github.com:koplaysport/api.git`, while deployment names `backend_dev.git`. Fresh SSH reads from both repository URLs returned the identical main tip `be3bdc3`. This may reflect a rename/redirect or synchronized repositories; canonical repository identity could not be verified through unauthenticated metadata because the repositories are private. Do not infer two live servers from those Git URLs, or assume an old local checkout is current just because its branch is named main.

`sports_migration` has its own frontend repository and main branch. `fullstack_koplay` is a copied-source/documentation package whose frontend defaults to localhost8080/3000; older documentation naming `api` and a different deployment process predates the observed server switch.

## Remaining work before declaring everything correct

1. Reconcile intended HYROX and main changes into one reviewed backend release, preserving required routes and contracts.
2. Resolve the forum application's intended externally reachable origin and test it authenticated.
3. Resolve the confirmed chat response/card gaps.
4. Install the intended Flutter build and perform controlled fresh-login, home/profile, direct/group messaging, and read/unread verification against the identified release.

No source patches, pushes, release switches, database mutations, or outbound chat messages were performed during this verification.
