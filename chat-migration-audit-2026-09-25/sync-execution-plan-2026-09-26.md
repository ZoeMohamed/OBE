# Synchronization execution plan — 26 September 2026

This is the execution checklist for reconciling the current Flutter client, backend branches, forum origin, and deployed VPS. The user authorized implementation, testing, and deployment in the latest instruction. Work happens in fresh isolated worktrees; the original dirty worktrees are preserved. No push or deploy occurs until the candidate passes the relevant tests and a final diff review.

## Baseline (complete)

- [x] Record VPS active release, service health, route hashes, container mounts, and branch tips.
- [x] Confirm the live Node release is exact commit `47df527` (HYROX) and the live Rails tracked source is `04fd823`.
- [x] Confirm `backend_dev/main` and `api/main` at the baseline resolved to `be3bdc3`.
- [x] Confirm `sports_migration/main` at the baseline local and remote both resolved to `69f3e6b`.
- [x] Preserve dirty worktrees and the unfinished `/project/api-release-20260925` merge.

## Small implementation tasks

### T1 — Backend reconciliation worktree

- [x] Resolve authentication/profile conflicts while retaining OTP/email-change hardening, Google sign-in, onboarding, password reset, lockout, founding claim, and member-number behavior.
- [x] Resolve chat/notification conflicts while retaining direct/group chat, request acceptance, per-viewer read/unread state, tournament-card data, push delivery fencing, and the client start-chat response contract.
- [x] Resolve bootstrap/routes/discovery/leaderboard/tournament conflicts. Keep HYROX routes and the main-only deploy helper; do not silently drop swipe history, rating-scale filtering, or health/CORS/proxy safeguards.
- [x] Add focused tests for each resolved contract using synthetic fixtures; persistence test suites target disposable local MongoDB only.

### T2 — Backend candidate verification

- [x] Run Node 24 syntax checks over the complete candidate.
- [x] Run the full non-integration unit suite with network/database access blocked.
- [x] Run isolated disposable Mongo integration tests only if a local loopback disposable replica set is explicitly available; never use the VPS database.
- [x] Review changed routes, package lock, environment names, indexes, and deploy script for unresolved conflict markers, duplicate declarations, and accidental secret files.

### T3 — Frontend origin/build alignment

- [x] Set the forum origin to the reachable proxy origin while retaining compile-time override support.
- [x] Ensure the release build passes both primary and forum origins explicitly and validates internal HTTP versus approved HTTPS.
- [x] Run Dart format/analyze/tests and build the `.riverpod` simulator artifact from the candidate SHA.
- [x] Install and launch the candidate on iPhone 16e simulator, preserving its existing session; verify Home, profile, chat inbox and Forum without submitting messages or profile edits.

### T4 — Candidate contract verification

- [x] Compare all client method/path pairs to the candidate route declarations.
- [x] Verify response shapes for login, profile, discovery, leaderboard, direct chat, group chat, and forum using fixtures/local test servers.
- [x] Verify chat existing-thread start returns the canonical chat plus message and does not double-send.

### T5 — Release review and controlled deployment

- [x] Produce a known-SHA candidate and release manifest.
- [x] Complete a separate review of the conflict resolution and release diff.
- [x] Push only the reviewed candidate to the intended backend branch.
- [x] Run `sudo koplay-deploy --dry-run` on the VPS and capture the result.
- [x] Deploy the reviewed commit with `sudo koplay-deploy` only after dry-run, health, and rollback checks pass.
- [x] Recheck active release SHA, health, source hashes, frontend origins, live authenticated read-only screens, and local disposable authenticated write journeys.

## Stop conditions

Stop before push/deploy if any source conflict remains, if a test fails, if an existing worktree would be overwritten, if the candidate drops a live route/contract, or if only a mocked test supports a claim about real persistence. A healthy `/health/db` is necessary but not sufficient for release approval.

## T6 — Additional live Forum dependency repair (complete)

- [x] Reproduce authenticated Forum loading failure and trace Rails Mongo timeout.
- [x] Confirm old Mongo credentials no longer authenticate; current Node database
      credentials and private network route pass a read-only ping.
- [x] Back up configuration and preserve old Rails container for recovery.
- [x] Rehearse with the exact existing Ruby image and volumes: Mongo ping passes,
      PostgreSQL connection verifies, no pending migrations.
- [x] Pin Mongo's existing private IP in its Quadlet without restarting Mongo.
- [x] Replace Rails container configuration; retain source `04fd823`, use current
      Mongo URI and private hostname mapping, skip migration execution.
- [x] Verify authenticated app GET `/forums` 200 and rendered feed, then independently
      confirm repeated successful responses and no new Mongo connection errors.

## Final status

- T1: complete. Backend merge `d46d774` joins main `be3bdc3` and HYROX `47df527`;
  no unmerged index entries or source conflict markers remain.
- T2: complete. 135 runtime syntax checks, 596/596 unit tests, six disposable
  Mongo integration tests, deployment rehearsal and rollback-control tests pass.
- T3: complete. Frontend code `f691268`, followed by documentation-only `15ee756`;
  analyzer clean, 844/844 Flutter tests pass, simulator build/install/launch pass.
- T4: complete for the defined automated contracts and live read-only screens.
  101 client method/path declarations are accounted for across both services.
- T5: complete. Backup, dry-run, pinned deployment, 138-file source comparison,
  healthy runtime, and GitHub/main equality verified.
- T6: complete. Forum authenticated reads now succeed through the port-80 proxy.

Physical-device/TestFlight two-account message delivery and push receipt are not
claimed. Existing dirty backend and HYROX working files were preserved. Detailed
results and limitations: [final deployment report](sync-deployment-result-2026-09-26.md).
