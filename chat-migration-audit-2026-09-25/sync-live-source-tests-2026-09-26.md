# Current live release: isolated offline validation

Verified 26 September 2026 (Asia/Jakarta). This validates the HYROX release identified by the parent audit as the current live API, **47df527fd561de4120428e3a997b06f2a5d87790**. It supersedes the earlier 99-test result for a different deployed release when discussing the current server.

## Results

| Check | Result |
| --- | --- |
| JavaScript syntax, all `src/**/*.js` plus `app.js` | **123 passed, 0 failed** |
| Selected unit tests, 15 files | **106 passed, 0 failed, 0 skipped** |
| Test runtime | **Node v24.14.0**, matching the reported VPS runtime |
| Dependencies | Fresh isolated `npm ci --ignore-scripts --no-audit --no-fund`, using this commit's package lock |

The selected files were:

- `test/authConfigSecurity.test.js`
- `test/authMiddleware.test.js`
- `test/authRegister.test.js`
- `test/authRouteProtection.test.js`
- `test/profileOnboarding.test.js`
- `test/profileSummary.test.js`
- `test/publicProfile.test.js`
- `test/chatRequestPush.test.js`
- `test/discoveryService.test.js`
- `test/leaderboardService.test.js`
- `test/hyroxResult.test.js`
- `test/workoutController.test.js`
- `test/workoutSessionContract.test.js`
- `test/workoutSessionTimer.test.js`
- `test/playingTodayLimit.test.js`

## Isolation and interpretation

Source came from `git archive hyrox` in the independently fetched bare repository `/var/folders/8_/h07qrr4n4sz36c4tvvdtj2lh0000gn/T/koplay-remote-verify-20260926-m3_mui4w`. Only `src`, `test`, `package.json`, `package-lock.json`, and `app.js` were extracted. No environment file, upload, repository-bundled dependency tree, or production credential was copied.

The tests ran with a minimal environment, `NODE_ENV=test`, and an offline preload that blocks socket connections, HTTP requests, fetch, and Mongoose connection creation. Mongoose command buffering was disabled. The tests use fake or stubbed persistence and external providers. Production services, seeders, `app.js`, and `test/integration/*.mongo.test.js` were not executed. `app.js` was only syntax checked.

These results prove the selected source-level checks pass for the currently identified release. They do **not** prove a new login succeeds against the live API, frontend/backend compatibility in every flow, real persistence behavior, HYROX transaction/concurrency behavior in MongoDB, push delivery to phones, or a complete chat send/receive/read flow. The chat test file covers chat-request push enqueue payloads; it is not a comprehensive direct/group chat suite.

No application source, live data, deployment, or Git branch was changed.

## Evidence files

Isolated snapshot: `/var/folders/8_/h07qrr4n4sz36c4tvvdtj2lh0000gn/T/koplay-hyrox-static-tests-20260926-ib4azlk7`.

- `syntax-result.json`: runtime, syntax file count, failures (empty).
- `scoped-unit-results.tap`: complete test runner output, 106 passing tests.
- `offline-guard.cjs`: test isolation preload, outside the archived application source.

The host's default Node is v25.2.1; it was not used for the reported checks. Node24.14.0 was installed in the npm execution cache and invoked directly for all reported checks.

Permanent sanitized copies of these three evidence files are stored at `evidence/live-release-47df527-offline-tests/` next to this report.
