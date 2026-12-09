# VPS and installed-app verification — 25 September 2026

Observation window: approximately 20:32–20:36 WIB. This report supersedes earlier claims about which backend is currently active; it does not rewrite historical findings against the earlier release.

## Active server

- Active release: `api-20260925-0828-35ada5c`.
- Source mirror: `koplaysport/backend_dev`, `main`, commit `35ada5cb2eae52f61d9653d2603c37beffacdaa3`.
- `api-koplay` service: active/running, zero automatic restarts at inspection.
- `/health/db`: HTTP 200, database connection ready.
- `/login` with an empty body: HTTP 400, expected missing-field validation. This is not a successful-login test.
- Aggregate database counts remained 63 chats and 93 chat messages at the read-only snapshot.
- A newer HYROX release directory appeared during inspection but was not marked live at the final check. Directory presence is not activation evidence.

## Installed applications observed

| Simulator | Opened bundle | Version | Observations |
|---|---|---|---|
| iPhone 16e | `michelletian.sport-app.json` | 1.0.0 (1) | Existing authenticated session opened Home; discovery cards and leaderboard displayed. Profile transitioned from loading to populated fields. Chat displayed only a centered `Chat` placeholder. |
| iPhone Air | `com.example.sportsMigration` | 1.0.0 (1) | Home displayed discovery cards. Chat displayed the same placeholder. |

The current local project uses bundle `michelletian.sport-app.riverpod`, which was not installed on either inspected simulator. Local AppShell already composes the implemented ChatScreen. Therefore the observed placeholder must not be attributed to the current local ChatScreen implementation or to an empty server inbox. Installed build identity differs from the current project configuration.

No reinstall, rebuild, logout, successful fresh login, chat send, request acceptance, profile edit, or deployment was performed. Displayed Home/Profile data is UI smoke evidence using the saved session; packet-level request tracing was not performed. The installed-app check does not establish current-source or TestFlight parity.

## Exact old-release route comparison

Compared route files directly on VPS between `api-20260924-auth-0c8f6c5` and `api-20260925-0828-35ada5c`.

Removed relevant routes:

- `POST /auth/email/send-otp`
- `POST /auth/email/verify-otp`
- `POST /profile/email/change-request`
- `GET /auth/email/confirm-change`
- `POST /chats/start-join`
- `POST /discovery/sponsored/seen`

Added relevant route: `POST /discovery/swipes`.

Current local migration source does not reference those removed paths. Basic Home/Login/Profile/Chat paths remain present, so their removal is not by itself proof those basic screens broke. Other clients using the removed routes require compatibility review.

## Behavior and integration differences

- Discovery rating-window/filtering and leaderboard 0–5 rating eligibility changed; deck/rank contents need not match the old backend.
- New chat inbox may include non-direct rows; current migration filters those and loads groups separately.
- Existing-chat `/chats/start` still returns only `{message}` while the migration draft flow requires `{chat,message}`. This pre-existing contract gap remains.
- Forgot-password UI in current local source remains a placeholder snackbar.
- No founding-claim API flow is wired in current local source.
- Discovery seen history is local storage; it does not call the new server swipe-history route.
- Assessment screens already exist in current local source; the earlier screenshot describing them as unimplemented is not current evidence for this checkout.

## Offline verification

99 targeted backend tests passed against the current downloaded source, spanning auth, Google verification, profile, onboarding, leaderboard, discovery, and chat/read/unread behavior. These tests use mocked persistence/external services and do not replace authenticated device or database-backed end-to-end verification.

## Verdict

The replacement backend is running. Existing installed apps still display basic Home/Profile surfaces, but both inspected migration builds have placeholder Chat and are not the current project build. All four pages cannot yet be certified as working end to end. Next verification needs the intended current Flutter build, an authorized QA login, and controlled direct/group messaging journeys against the named backend release.
