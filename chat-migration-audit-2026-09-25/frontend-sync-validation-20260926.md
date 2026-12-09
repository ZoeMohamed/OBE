# Frontend sync validation — 2026-09-26

Validation was run from the frontend sync worktree at
`/Users/zoemohamed/project/koplay-sync-20260926-frontend`.

## Changes validated

- The Forum default origin is `http://103.210.69.43` (the port-80 proxy).
- The stale direct `:3000` default is removed.
- The iOS release script validates and embeds both `KOPLAY_API_BASE_URL` and
  `KOPLAY_FORUM_API_BASE_URL`.

## Automated evidence

- `bash -n tool/build_ios_testflight.sh`: PASS.
- `flutter analyze`: PASS, no issues.
- `flutter test --concurrency=1`: PASS, **844 tests passed**.
- Focused API/config and Forum tests: PASS, **60 tests passed**.
- `git diff --check`: PASS.

## Simulator build

The simulator build was invoked with:

```text
flutter build ios --simulator \
  --dart-define=KOPLAY_API_BASE_URL=http://103.210.69.43:8080 \
  --dart-define=KOPLAY_FORUM_API_BASE_URL=http://103.210.69.43
```

The first isolated-worktree attempt failed because the ignored
`ios/Runner/GoogleService-Info.plist` was absent. The original repository copy
was then supplied to the isolated worktree without committing it, and the
same build completed successfully. The build output is recorded in the
`evidence-sync-20260926/koplay-sync-frontend-build.log` (copied from the
ephemeral build log).

The resulting `michelletian.sport-app.riverpod` app was installed and launched
successfully on iPhone 16e simulator
`9B183015-9BE4-4C08-9CF5-5B4650089C0B` (process 18051). Launch reused an existing authenticated simulator session. Home, profile and
chat inbox rendered. No conversation was opened and no message or profile edit
was submitted. The Forum initially exposed a stale Rails database connection;
after configuration repair, live GET `/forums` returned 200 and the feed loaded.

## Deployment context

The backend was reported healthy on deployed `main` at commit `d46d774` during
the validation run. The isolated frontend worktree head was
`f691268ce208c0bb7704430818c2bec927b9a00a`. This document records build and live read-only screen verification. Fresh-login
and two-account persistence tests passed against disposable local MongoDB;
physical-device message delivery and push receipt remain unverified.
