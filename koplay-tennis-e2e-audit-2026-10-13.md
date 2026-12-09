# KoPlay Tennis tournament end-to-end audit

Date: 2026-10-13 (Asia/Jakarta)

Scope: Flutter client, backend `origin/main`, deployed VPS runtime, production catalogue/data, and the Tennis tournament business flow. All VPS and database checks were read-only. No tournament was created and no production data, service, branch, or deployment was changed.

## Verdict

Tennis is **backend-capable but not end-to-end usable from the Flutter app**.

- The deployed backend contains a broad Tennis implementation: create, discovery, requests, invitation, match generation, point scoring, score correction, undo, force finish, leaderboard, finish, sharing, SSE, and WebSocket support.
- The Flutter app can load Tennis and its modes from the live catalogue. Public Tennis uses the shared public create/discover/join/lobby flow.
- The Flutter app has no Tennis runtime domain or screens. It cannot start a Tennis tournament, show generated matches, score a match, receive live score updates, show the Tennis leaderboard, finish the tournament, or reopen a live Tennis session.
- Private Tennis is deliberately blocked at onboarding: after selecting Private, the Next button is not rendered because only Padel, HYROX, and Running satisfy the private continuation predicate.
- The scoring rules, invitation consent, and API documentation need product and contract decisions before a safe client implementation.

This means the Tennis catalogue and backend primitives are live, but the complete user journey is not live.

## Exact source and deployment state

| Surface | Revision/state | Result |
|---|---|---|
| Flutter `sports_migration` local | `6df0b846bff1196fad104ea477479fbdf02e9fb4` | Equals `origin/main`; clean except pre-existing untracked `.vscode/` |
| Backend local checkout | `202f10d74fddea1ca768fe5e86c46df454216569` | Clean but 33 commits behind `origin/main`; unsafe as a deploy source until fast-forwarded |
| Backend `origin/main` | `03d25a3bce02e63d416a639af2c76601fad5a8db` | Approved repository baseline |
| VPS release | `/app/releases/api-20261010-070148-03d25a3` | Matches backend `origin/main` revision |
| VPS service | `api-koplay` | Active |
| VPS containers | `api-koplay`, `mongodb` | Up for two days during the audit |

SHA-256 checksums match between the deployed release and a clean archive of backend `origin/main` for:

- `src/controllers/tennisController.js`
- `src/services/tennisService.js`
- `src/services/tennisScoring.js`
- `src/routes/index.js`
- `src/models/Tournament.js`

The deployed backend is therefore the backend `main` implementation being audited. The stale local backend checkout does not affect the currently deployed service, but it can cause a future accidental rollback if somebody deploys from it.

## Live VPS and catalogue evidence

- `GET /health` returned HTTP 200 with `{"status":"ok"}`.
- `GET /health/db` returned HTTP 200 with `{"status":"ok"}`.
- `GET /sports` returned the non-placeholder Tennis sport ID `69b56dcc7b48c85d9f5e948b`.
- `GET /sports/69b56dcc7b48c85d9f5e948b/modes` returned:
  - Singles: 2 players per match; minimum 2 per court.
  - Doubles: 4 players per match; minimum 4 per court.
  - Mixed: 4 players per match; minimum 4 per court.
- Protected routes such as `/tennis/discovery` and `/tournaments/history` returned HTTP 401 without a token, confirming that authentication is enforced.
- A limited journal search since 2026-10-11 found no Tennis-specific error line. This is a smoke check, not full observability coverage.

Production data must not be treated as adoption evidence. There are 606 tournament documents referencing the Tennis sport ID, but the recent names are clearly automated/test-style records. The newest document is from 2026-08-03, and there are zero Tennis-ID tournaments created since 2026-09-01 or 2026-10-01. These records should be classified and cleaned through an approved migration before real reporting is enabled.

## Current Flutter flow

### Catalogue and onboarding

The app requests `/sports?includePlaceholders=true`, then `/sports/:sportId/modes`. Tennis therefore appears from server data rather than a local hard-coded list.

Current continuation rules are:

1. Any supported public sport goes to `PublicTournamentSetupScreen`.
2. Private HYROX goes to the HYROX session.
3. Private Running goes to the Running session.
4. Supported private Padel modes go to the Padel setup.
5. Private Tennis satisfies none of those branches, so the continuation button is hidden.

This explains the UI behavior: selecting Private Tennis does not navigate because private Tennis has no registered destination.

### Public Tennis path that is connected

The existing public flow is generic:

```text
Create Community
  -> select Tennis + mode + Public
  -> public setup
  -> POST /tournaments/create
  -> GET /tournaments/:id
  -> public pre-game lobby
  -> host reviews join requests
```

Discover and join are also generic:

```text
GET /discovery?date=...&sport=Tennis
POST /tournaments/:id/request-join
```

The create request includes sport ID, mode ID, public visibility, one court, player limit, rating range, rating-impact preference, notes, location, schedule, and an idempotent client draft ID.

### Where the public path stops

The public pre-game screen only exposes refresh, join-request decisions, delete draft, and a HYROX-only “Open session” action. There is no Tennis Start/Open action.

The tournament details tabs do not provide runtime functions:

- Players: placeholder text.
- Match: placeholder text saying the schedule will appear after start.
- Chat: placeholder text rather than an embedded tournament room.

There is no Flutter Tennis repository, controller, state model, score screen, live-score subscriber, leaderboard screen, finish action, or result confirmation flow.

## Deployed Tennis backend capability

The dedicated Tennis API currently exposes:

### Lifecycle and participation

- `POST /tennis/create`
- `GET /tennis/discovery`
- `POST /tennis/request-join`
- `GET /tennis/:id/join-requests`
- `POST /tennis/respond-join`
- `POST /tennis/generate`
- `POST /tennis/finish`
- `GET /tennis/:id/leaderboard`
- `GET /tennis/:id/share`

### Invitations and roster

- Player search and nearby-player search.
- Invite by ID or username.
- Cancel and respond to invitations.
- Assign another player permission to invite.
- Remove a player.

### Scoring

- Point entry.
- Pick the current game winner.
- Undo.
- Force-finish a match.
- Edit completed set score.
- Edit completed set points.
- Edit current game points.
- Unified score edit.

The generic tournament API also exposes create, start, generate, finish, summary, leaderboard, and older `/tournaments/tennis/point` and `/tournaments/tennis/undo` routes. This leaves two overlapping contract surfaces. A new client must pick one canonical lifecycle instead of mixing equivalent old and new operations unpredictably.

Recommended canonical split:

- Shared tournament lifecycle: `/tournaments/create`, `/tournaments/:id`, roster/readiness, `/tournaments/:id/start`, history, discovery, and chat.
- Tennis runtime: dedicated `/tennis/point`, `/tennis/game/pick-winner`, `/tennis/point/undo`, edit, leaderboard, and finish operations.
- Deprecate or adapt duplicate older routes after client migration and contract tests.

## Business-rule gaps that must be decided

### 1. The deployed rules are KoPlay house rules

They are not official Tennis scoring:

- Points are 0, 15, 30, 40.
- One game is treated as one set.
- Best of 1/3/5 means that many one-game “sets”.
- At 40-40 the counter is capped; someone selects the game winner.
- There are no six-game sets, normal advantage progression, or tiebreak at 6-6.

This can be a valid fast social format, but the UI must label it clearly, for example “KoPlay Quick Tennis.” If the product promises normal Tennis, the engine and data model must change before the mobile runtime is built.

### 2. Documentation contradicts code

The current integration guide starts with house rules, then later still describes impossible states such as `currentSet = 5-4`, `adv1`/`adv2`, and a Deuce → Advantage flow. The implementation returns `gameState = "advantage"` only for legacy/edited data and refuses point entry beyond 40-40. The guide also tells the client to use Force Finish to select the game winner, while the backend now has a separate `/tennis/game/pick-winner` endpoint. It also refers to singular `/tournament/:id` although the route is `/tournaments/:id`.

The client should not be written from this document until the contract examples are generated from passing API tests or corrected manually.

### 3. Private invitation consent is unsafe

`POST /tennis/invite` immediately inserts the target user into the private tournament and records the invitation as accepted. `POST /tennis/generate` also auto-accepts pending Tennis invitations before generating matches.

The recommended rule is explicit consent:

```text
invited -> pending -> user accepts -> roster member
```

Match generation should reject unresolved invitations, not accept them for the user. This also aligns private Tennis with user expectations and avoids silently placing someone in an event.

### 4. Score permission is broader than the documentation says

The backend permits the host, co-host, or any player anywhere in the tournament to edit any match score. It does not restrict ordinary score entry to the players in that specific match. Force finish is manager-only.

Recommended rule:

- Match participants can enter their own match result.
- Host/co-host can correct or force-finish any match.
- Other tournament participants are read-only for that match.

### 5. Rating V1 is disabled in production

`RATING_V1_WRITE_ENABLED`, `RATING_V1_READ_ENABLED`, and `RATING_V1_SHADOW_ENABLED` are unset, so the new rating pipeline is off. The Tennis UI must not promise a verified rating impact until the production flags, reconciliation, and rollback plan are approved.

### 6. Realtime transport exists only on the backend

WebSocket is enabled by default because `LIVE_WS_ENABLED` is unset. SSE is also available. `REDIS_URL` is unset, which is acceptable for the current single API instance but will not fan out events across multiple instances. The Flutter Tennis flow subscribes to neither transport today.

## Recommended end-to-end product flow

Support both private and public Tennis through the same runtime, with different admission rules.

```text
Choose Tennis
  -> Singles / Doubles / Mixed
  -> Public or Private
  -> setup: name, time, venue, courts, format, scoring method
  -> lobby: roster, invitations/requests, readiness
  -> Start
  -> generated matches
  -> choose result mode per match
       Quick Result: enter final result, opponent/host confirms
       Live Score: optional point-by-point counter
  -> leaderboard / bracket
  -> finish tournament
  -> history, rating result, share, rematch
```

Quick Result should be the default because requiring every casual player to enter every rally creates friction. Live Score remains useful for hosts, leagues, streamed matches, and spectators. Both paths should converge on one server result model and one confirmation/audit trail.

## Execution plan in small deliverables

### Phase 0 — lock the contract

1. Choose “KoPlay Quick Tennis” or official Tennis rules.
2. Make invitation consent explicit and remove auto-join/auto-accept behavior.
3. Restrict score writes to match participants plus managers.
4. Select the canonical shared-lifecycle plus dedicated-runtime endpoints.
5. Correct the API guide and add contract fixtures for every response used by Flutter.

Acceptance: backend contract tests express the exact product rules, and documentation contains no states the server cannot produce.

### Phase 1 — private and public setup/lobby

1. Register private Tennis in the Create Community continuation predicate.
2. Build a Tennis setup state and request mapper for Singles, Doubles, and Mixed.
3. Reuse the shared roster/lobby where possible.
4. Add pending invitation acceptance and public join-request handling.
5. Add readiness validation for court count, player count, pair composition, and mixed-gender rules.

Acceptance: host can create private or public Tennis, assemble a valid roster with consent, leave, reopen from history, and start exactly once.

### Phase 2 — match runtime

1. Map tournament rounds and matches into typed Flutter Tennis models.
2. Add match list/bracket and role-based actions.
3. Add Quick Result with confirmation and conflict handling.
4. Add optional Live Score, undo, winner selection at 40-40, and manager force finish.
5. Subscribe to SSE or WebSocket and fall back to refresh/polling.

Acceptance: two devices see the same score, duplicate taps are idempotent, conflicts refresh current server state, and unauthorized users cannot write.

### Phase 3 — completion and recovery

1. Add leaderboard and final standings.
2. Allow finish only when all matches are resolved.
3. Reopen in-progress and completed Tennis from history.
4. Add offline/retry behavior and command IDs for scoring mutations.
5. Enable rating UI only after the production rating rollout is verified.

Acceptance: a tournament survives app restart and network interruption, finishes once, appears correctly in history, and produces the expected rating behavior.

### Phase 4 — release proof

1. Backend unit and contract tests.
2. Flutter controller/widget tests for all role and lifecycle branches.
3. Two-account integration test on a staging database.
4. Emulator/device smoke test for private and public flows.
5. VPS deploy through the main-branch release command, health checks, authenticated smoke test, logs, and rollback proof.

Acceptance: the recorded run proves create → consent → start → result/live score → finish → history on the deployed build without manual database changes.

## Verification performed

- Backend scoped Tennis/scoring suite: 115 passed.
- Backend full suite: 1,260 passed.
- Flutter scoped tournament suite: 51 passed.
- `flutter analyze`: no issues.
- Flutter full suite: 980 tests executed with one Forum golden failure during the combined run. The exact golden passed when rerun alone, so it is a non-Tennis suite flake. Generated failure images were removed; no source or golden file was changed.
- Simulator: app launched on the configured iPhone 16e, authenticated home and Create Community were reachable, and the server-backed sport catalogue loaded. A production tournament was intentionally not created during the audit.

## Release decision

Current Tennis status is **no-go for end-to-end user release**. The backend release is healthy and synchronized with backend `main`, but the Flutter runtime is absent and several business contracts remain unsafe or contradictory. Public Tennis creation can reach a generic lobby; that is the end of the functional client flow today.

The first implementation work should be Phase 0, followed by the shared setup/lobby and a Quick Result path. Live point-by-point scoring should be added after the complete create/start/finish recovery path works.
